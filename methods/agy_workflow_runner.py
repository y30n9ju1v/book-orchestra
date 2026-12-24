# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Antigravity Native `run_workflow` Script for BookOrchestra.

Orchestrates the entire multi-agent IT & Engineering Book publishing pipeline
using Antigravity's built-in `phase`, `agent`, `parallel`, and `pipeline` primitives
with zero external model-provider API keys required.

Usage inside Antigravity:
  run_workflow(
      ScriptPath="workflows/book_orchestra_workflow.py",
      Args={
          "raw_materials_dir": "/path/to/raw_materials",
          "output_dir": "./book_output_agy",
          "use_plotting": True,
          "visual_density": "high",
      },
      Description="Author and review an IT/Engineering book with BookOrchestra"
  )
"""

import asyncio
import base64
import datetime
import json
import os
import re
import shutil
import sys
import tempfile

# Ensure repository root is importable even when run_workflow executes in a separate process
_WORK_ROOT = (
    WORKSPACES[0]  # type: ignore[name-defined]
    if "WORKSPACES" in globals() and WORKSPACES  # type: ignore[name-defined]
    else os.getcwd()
)
if _WORK_ROOT not in sys.path:
    sys.path.insert(0, _WORK_ROOT)

from methods.prompts.outline_agent import outline_agent_system_prompt
from methods.prompts.section_writing_agent import section_writing_agent_adoc_prompt
from methods.prompts.content_refinement_agent import content_refinement_agent_adoc_system_prompt
from methods.prompts.format_agent import format_agent_adoc_system_prompt
from autoraters.agent_review import (
    REVIEW_BOARD_PERSONAS,
    AGENTREVIEW_INSTRUCTIONS,
    get_agentreview_system_prompt,
    meta_reviewer_system_prompt,
    _populate_score_aliases,
)
from utils.agent_runtime_utils import parse_agent_json_response
from utils.diagram_plot_utils import (
    DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT,
    PLOT_PLANNER_AGENT_SYSTEM_PROMPT,
    PLOT_VISUALIZER_AGENT_SYSTEM_PROMPT,
    execute_plot_code_worker,
    _find_matplotlib_python,
)
from utils.path_security import (
    detect_media_format,
    extract_safe_generated_image_bytes,
    prepare_safe_output_workspace,
    resolve_safe_child_path,
    safe_prepare_managed_subdir,
    sanitize_slug,
    validate_codebase_output_workspace,
    validate_paper_output_workspace,
    validate_slide_output_workspace,
)
from utils.reference_verifier import (
    is_reference_before_cutoff,
    has_verifiable_identifier_or_grounding,
    format_bibtex_entry,
)
from utils.asciidoc_utils import (
    audit_and_clean_adoc_citations,
    export_modular_adoc_chapters,
    inspect_asciidoc_layout_issues,
    parse_agent_asciidoc_response,
    validate_asciidoc_syntax,
)


DEFAULT_EDITORIAL_GUIDELINES = """BookOrchestra manuscript contract:
- Follow the proposal's structure, audience, terminology, and authorial voice.
- Use standard, portable AsciiDoc book syntax without renderer-specific styling.
- Ground code, measurements, and operational claims in the supplied source materials.
- Prefer clear chapters, stable anchors, native admonitions, tables, source blocks, and figures.
- Leave page design, typography, fonts, spacing, and PDF layout to asciidoc-typst.
"""

PAPER_BACKGROUND_BOOK_GUIDELINES = """Target-paper background-book contract:
- The target paper is the capstone, not a substitute for the book and not a source to transcribe.
- Build and expose a prerequisite graph from foundations through prior work, method,
  implementation, experiments, and guided rereading of the target paper.
- Preserve page/section/equation locators whenever explaining paper-specific claims.
- Separate author claims, independently verified facts, and pedagogical interpretation.
- Re-derive key equations with symbol, shape, unit, and assumption tables before using them.
- Include claim-to-evidence checks for datasets, metrics, baselines, ablations, and limitations.
- Do not reuse source figures unless the manifest states that a human verified the license;
  prefer original teaching diagrams that clearly identify themselves as reconstructions.
- End each chapter with retrieval, derivation or calculation, failure diagnosis, and a
  transfer/implementation exercise; keep answers in a separate appendix.
"""

PAPER_REPRODUCIBILITY_REVIEWER = (
    "research_reproducibility_reviewer",
    "Persona 4 — Research Reproducibility & Paper-Reading Reviewer: Audit whether the "
    "prerequisite graph is necessary and sufficient, paper-specific claims retain accurate "
    "page/section/equation locators, derivations expose assumptions and tensor shapes, "
    "implementations state invariants, and experiment chapters distinguish author claims "
    "from evidence, uncertainty, baseline fairness, ablations, and reproducibility limits.",
)


OUTLINE_SCHEMA = {
    "type": "object",
    "properties": {
        "book_metadata": {"type": "object"},
        "plotting_plan": {"type": "array", "items": {"type": "object"}},
        "intro_related_work_plan": {"type": "object"},
        "prerequisite_graph": {"type": "object"},
        "claims_and_assumptions": {"type": "object"},
        "equation_prerequisite_map": {"type": "array", "items": {"type": "object"}},
        "prior_work_lineage": {"type": "object"},
        "experiment_reproduction_plan": {"type": "object"},
        "section_plan": {"type": "array", "items": {"type": "object"}},
    },
    "required": ["plotting_plan", "intro_related_work_plan", "section_plan"],
}

CANDIDATES_SCHEMA = {
    "type": "object",
    "properties": {
        "section_name": {"type": "string"},
        "candidates": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "year": {"type": "integer"},
                    "authors": {"type": "array", "items": {"type": "string"}},
                    "venue": {"type": "string"},
                    "source_type": {"type": "string"},
                    "doi": {"type": "string"},
                    "arxiv_id": {"type": "string"},
                    "rfc_number": {"type": "string"},
                    "isbn": {"type": "string"},
                    "url": {"type": "string"},
                    "publication_date": {"type": "string"},
                    "summary": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["title", "year", "reason"],
            },
        },
    },
    "required": ["candidates"],
}

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "Summary": {"type": "string"},
        "Strengths": {"type": "array", "items": {"type": "string"}},
        "Weaknesses": {"type": "array", "items": {"type": "string"}},
        "Technical_Depth": {"type": "integer"},
        "Practical_Utility": {"type": "integer"},
        "Code_and_Architecture_Quality": {"type": "integer"},
        "Pedagogical_Clarity": {"type": "integer"},
        "Structural_Coherence": {"type": "integer"},
        "Editorial_Polish": {"type": "integer"},
        "Voice_Fidelity": {"type": "integer"},
        "Readability": {"type": "integer"},
        "Warmth": {"type": "integer"},
        "Questions": {"type": "array", "items": {"type": "string"}},
        "Limitations": {"type": "array", "items": {"type": "string"}},
        "Overall": {"type": "integer"},
        "Confidence": {"type": "integer"},
        "Decision": {"type": "string"},
    },
    "required": [
        "Summary",
        "Strengths",
        "Weaknesses",
        "Technical_Depth",
        "Practical_Utility",
        "Code_and_Architecture_Quality",
        "Pedagogical_Clarity",
        "Structural_Coherence",
        "Editorial_Polish",
        "Voice_Fidelity",
        "Readability",
        "Warmth",
        "Overall",
        "Decision",
    ],
}

REVISION_ADOC_SCHEMA = {
    "type": "object",
    "properties": {
        "worklog": {
            "type": "object",
            "properties": {
                "addressed_weaknesses": {"type": "array", "items": {"type": "string"}},
                "integrated_answers": {"type": "array", "items": {"type": "string"}},
                "actions_taken": {"type": "array", "items": {"type": "string"}},
            },
        },
        "asciidoc": {"type": "string"},
    },
    "required": ["worklog", "asciidoc"],
}


def _read_text(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _normalize_book_blueprint(blueprint: dict) -> dict:
    """Keep canonical and compatibility planning keys synchronized."""
    if not isinstance(blueprint, dict):
        return {}
    if "section_plan" not in blueprint and "chapter_plan" in blueprint:
        blueprint["section_plan"] = blueprint["chapter_plan"]
    if "chapter_plan" not in blueprint and "section_plan" in blueprint:
        blueprint["chapter_plan"] = blueprint["section_plan"]
    if (
        "intro_related_work_plan" not in blueprint
        and "reference_research_plan" in blueprint
    ):
        blueprint["intro_related_work_plan"] = blueprint["reference_research_plan"]
    if (
        "reference_research_plan" not in blueprint
        and "intro_related_work_plan" in blueprint
    ):
        blueprint["reference_research_plan"] = blueprint["intro_related_work_plan"]
    return blueprint


def _detect_source_input_type(
    slide_manifest: dict,
    codebase_manifest: dict,
    paper_manifest: dict,
    proposal_path: str,
    notes_path: str,
) -> str:
    if paper_manifest:
        return "research-paper"
    if codebase_manifest:
        return "codebase"
    if slide_manifest:
        return "slides"
    if proposal_path.lower().endswith(".md") and notes_path.lower().endswith(".md"):
        return "markdown"
    return "prepared_text"


def _load_paper_source_context(
    raw_materials_dir: str,
) -> tuple[dict, dict, dict, str]:
    """Load compact paper provenance and the prerequisite-graph seed."""
    manifest_path = os.path.join(raw_materials_dir, "paper_source_manifest.json")
    graph_path = os.path.join(raw_materials_dir, "prerequisite_graph_seed.json")
    if not os.path.isfile(manifest_path):
        return {}, {}, {}, ""
    try:
        with open(manifest_path, "r", encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
    except (OSError, json.JSONDecodeError):
        return {}, {}, {}, ""
    if not isinstance(manifest, dict):
        return {}, {}, {}, ""
    graph: dict = {}
    if os.path.isfile(graph_path):
        try:
            with open(graph_path, "r", encoding="utf-8") as graph_file:
                raw_graph = json.load(graph_file)
            if isinstance(raw_graph, dict):
                graph = raw_graph
        except (OSError, json.JSONDecodeError):
            graph = {}

    def _load_optional_json(filename: str, default):
        path = os.path.join(raw_materials_dir, filename)
        if not os.path.isfile(path):
            return default
        try:
            with open(path, "r", encoding="utf-8") as stream:
                value = json.load(stream)
            return value
        except (OSError, json.JSONDecodeError):
            return default

    claims_and_assumptions = _load_optional_json(
        "claims_and_assumptions.json", {"claims": [], "assumptions": []}
    )
    equation_prerequisites = _load_optional_json(
        "equation_prerequisites.json", []
    )
    prior_work_lineage = _load_optional_json("prior_work_lineage_seed.json", {})
    experiment_map = _load_optional_json("experiment_map.json", {})
    structured_seeds = {
        "claims_and_assumptions": claims_and_assumptions,
        "equation_prerequisite_map": equation_prerequisites,
        "prior_work_lineage": prior_work_lineage,
        "experiment_reproduction_plan": experiment_map,
    }

    section_lines = [
        f"- {item.get('source_locator', 'unknown')}: {item.get('title', 'Untitled')}"
        for item in manifest.get("sections", [])[:80]
        if isinstance(item, dict)
    ]
    equation_lines = [
        f"- Equation ({item.get('equation_number', '?')}), "
        f"{item.get('source_locator', 'unknown')}"
        for item in manifest.get("equations", [])[:80]
        if isinstance(item, dict)
    ]
    identifiers = manifest.get("identifiers") or {}
    context = (
        "Target-paper provenance:\n"
        f"- Title: {manifest.get('title', 'unknown')}\n"
        f"- Original file: {manifest.get('source_file', 'unknown')}\n"
        f"- SHA-256: {manifest.get('source_sha256', 'unknown')}\n"
        f"- Pages: {manifest.get('page_count', 0)}\n"
        f"- DOI: {identifiers.get('doi') or 'not detected'}\n"
        f"- arXiv ID: {identifiers.get('arxiv_id') or 'not detected'}\n"
        f"- Copyright policy: {manifest.get('copyright_policy', 'source figures not cleared')}\n"
        "- Section locator map:\n"
        + ("\n".join(section_lines) or "- No reliable section headings detected")
        + "\n- Numbered equation locator map:\n"
        + ("\n".join(equation_lines) or "- No reliable numbered equations detected")
        + "\n- Prerequisite graph seed:\n"
        + json.dumps(graph, ensure_ascii=False)
        + "\n- Claims and assumptions seed:\n"
        + json.dumps(claims_and_assumptions, ensure_ascii=False)
        + "\n- Equation-specific prerequisite seed:\n"
        + json.dumps(equation_prerequisites, ensure_ascii=False)
        + "\n- Prior-work lineage seed:\n"
        + json.dumps(prior_work_lineage, ensure_ascii=False)
        + "\n- Paper experiments versus reader reproductions:\n"
        + json.dumps(experiment_map, ensure_ascii=False)
    )
    return manifest, graph, structured_seeds, context


def _load_slide_source_context(raw_materials_dir: str) -> tuple[dict, str]:
    """Load compact provenance without duplicating all extracted slide text in prompts."""
    manifest_path = os.path.join(raw_materials_dir, "slide_source_manifest.json")
    if not os.path.isfile(manifest_path):
        return {}, ""
    try:
        with open(manifest_path, "r", encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
    except (OSError, json.JSONDecodeError):
        return {}, ""
    if not isinstance(manifest, dict):
        return {}, ""
    outline_lines = []
    for slide in manifest.get("slides", []):
        if not isinstance(slide, dict):
            continue
        locator = slide.get("source_locator") or f"slide {slide.get('slide_number', '?')}"
        title = slide.get("title") or "Untitled"
        figures = slide.get("figures") or []
        authoring_status = (
            "hidden; excluded from authoring"
            if not slide.get("included_in_book", True)
            else "included"
        )
        outline_lines.append(
            f"- {locator}: {title} ({authoring_status}; extracted visuals: "
            f"{len(figures) if isinstance(figures, list) else 0})"
        )
    context = (
        "Source-deck provenance:\n"
        f"- Original file: {manifest.get('source_file', 'unknown')}\n"
        f"- Type: {manifest.get('source_type', 'unknown')}\n"
        f"- SHA-256: {manifest.get('source_sha256', 'unknown')}\n"
        f"- Slide/page count: {manifest.get('slide_count', len(outline_lines))}\n"
        f"- Included for authoring: {manifest.get('included_slide_count', len(outline_lines))}\n"
        f"- Hidden/excluded: {manifest.get('hidden_slide_count', 0)}\n"
        "- Traceable sequence:\n"
        + "\n".join(outline_lines)
    )
    return manifest, context


def _load_codebase_source_context(raw_materials_dir: str) -> tuple[dict, str]:
    """Load compact code provenance without duplicating source excerpts in prompts."""
    manifest_path = os.path.join(raw_materials_dir, "codebase_source_manifest.json")
    if not os.path.isfile(manifest_path):
        return {}, ""
    try:
        with open(manifest_path, "r", encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
    except (OSError, json.JSONDecodeError):
        return {}, ""
    if not isinstance(manifest, dict):
        return {}, ""
    evidence_lines = []
    for source_file in manifest.get("files", []):
        if not isinstance(source_file, dict):
            continue
        symbols = source_file.get("symbols") or []
        symbol_summary = ", ".join(str(symbol) for symbol in symbols[:5])
        evidence_lines.append(
            f"- {source_file.get('path', 'unknown')} "
            f"({source_file.get('category', 'source')}; "
            f"SHA-256 {source_file.get('sha256', 'unknown')}; "
            f"symbols: {symbol_summary or 'not detected'})"
        )
    context = (
        "Codebase provenance (static inspection only):\n"
        f"- Project: {manifest.get('source_name', 'unknown')}\n"
        f"- Source-tree SHA-256: {manifest.get('source_tree_sha256', 'unknown')}\n"
        f"- Files discovered: {manifest.get('discovered_file_count', 0)}\n"
        f"- Evidence files included: {manifest.get('included_file_count', len(evidence_lines))}\n"
        f"- Secret-like values redacted: {manifest.get('redaction_count', 0)}\n"
        "- Evidence map:\n"
        + "\n".join(evidence_lines)
    )
    return manifest, context


def _resolve_file(folder: str, primary: str, fallbacks: list[str]) -> str:
    for name in [primary] + [fb for fb in fallbacks if fb != primary]:
        candidate = os.path.join(folder, name)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(folder, primary)


_SUPPORTED_FIGURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf"}
_VISUALS_PER_CHAPTER = {"minimal": 0, "balanced": 1, "high": 2}


def _normalize_visual_density(value: object) -> str:
    density = str(value or "high").strip().lower()
    return density if density in _VISUALS_PER_CHAPTER else "high"


def _catalog_user_figures(figures_dir: str) -> list[dict]:
    """Register user-supplied figures that were copied into the managed workspace."""
    metadata_by_name: dict[str, dict] = {}
    metadata_path = os.path.join(figures_dir, "info.json")
    if os.path.isfile(metadata_path):
        try:
            with open(metadata_path, "r", encoding="utf-8") as metadata_file:
                raw_metadata = json.load(metadata_file)
            if isinstance(raw_metadata, list):
                metadata_by_name = {
                    str(item.get("name", "")).replace("\\", "/"): item
                    for item in raw_metadata
                    if isinstance(item, dict) and item.get("name")
                }
        except (OSError, json.JSONDecodeError):
            metadata_by_name = {}

    figures: list[dict] = []
    if not os.path.isdir(figures_dir):
        return figures

    for root, dirs, files in os.walk(figures_dir):
        dirs.sort()
        for filename in sorted(files):
            ext = os.path.splitext(filename)[1].lower()
            if ext not in _SUPPORTED_FIGURE_EXTENSIONS:
                continue
            absolute_path = os.path.join(root, filename)
            relative_name = os.path.relpath(absolute_path, figures_dir).replace(
                os.sep, "/"
            )
            supplied = metadata_by_name.get(relative_name, {})
            stem = os.path.splitext(os.path.basename(relative_name))[0]
            readable_stem = re.sub(r"[_-]+", " ", stem).strip()
            title = str(supplied.get("title") or readable_stem or stem)
            caption = str(supplied.get("caption") or title)
            figures.append(
                {
                    "figure_id": sanitize_slug(
                        supplied.get("figure_id") or stem, default="user_figure"
                    ),
                    "title": title,
                    "name": relative_name,
                    "image_path": f"figures/{relative_name}",
                    "caption": caption,
                    "chapter_title": supplied.get("chapter_title", ""),
                    "placement_hint": supplied.get("placement_hint", ""),
                    "pedagogical_purpose": supplied.get(
                        "pedagogical_purpose", "User-supplied reference visual"
                    ),
                    "generated_by": "user",
                    "status": "ready",
                    "size_bytes": os.path.getsize(absolute_path),
                }
            )
    return figures


def _ensure_visual_coverage(outline: dict, visual_density: str) -> dict:
    """Fill chapter-level visual gaps without inventing quantitative plots."""
    density = _normalize_visual_density(visual_density)
    target = _VISUALS_PER_CHAPTER[density]
    raw_plans = outline.get("plotting_plan", [])
    plans = [dict(plan) for plan in raw_plans if isinstance(plan, dict)]
    if target == 0:
        outline["plotting_plan"] = plans
        return outline

    sections = outline.get("section_plan", [])
    if not isinstance(sections, list):
        sections = []

    def _norm(text: object) -> str:
        return re.sub(r"\s+", " ", str(text or "")).strip().casefold()

    def _is_supplemental(title: str) -> bool:
        low = _norm(title)
        return any(
            marker in low
            for marker in ("preface", "appendix", "서문", "머리말", "부록")
        )

    used_ids = {
        sanitize_slug(plan.get("figure_id", ""), default="visual") for plan in plans
    }
    for chapter_index, section in enumerate(sections, 1):
        if not isinstance(section, dict):
            continue
        chapter_title = str(section.get("section_title") or "").strip()
        if not chapter_title or _is_supplemental(chapter_title):
            continue

        chapter_key = _norm(chapter_title)
        matching = [
            plan
            for plan in plans
            if _norm(plan.get("chapter_title")) == chapter_key
        ]
        missing = max(0, target - len(matching))
        if not missing:
            continue

        objectives = section.get("learning_objectives", [])
        if not isinstance(objectives, list):
            objectives = []
        subsections = section.get("subsections", [])
        if not isinstance(subsections, list):
            subsections = []
        subsection_titles = [
            str(item.get("subsection_title"))
            for item in subsections
            if isinstance(item, dict) and item.get("subsection_title")
        ]
        concept_seed = "; ".join(str(item) for item in objectives[:4]) or chapter_title
        flow_seed = "; ".join(subsection_titles[:5]) or concept_seed
        candidates = [
            {
                "suffix": "concept_map",
                "title": f"{chapter_title}: 핵심 개념 지도",
                "objective": (
                    "Create a reader-facing concept map that explains the relationships, "
                    f"boundaries, inputs, outputs, and key trade-offs for: {concept_seed}. "
                    "Prefer a small number of clearly labeled elements and directional links."
                ),
                "placement_hint": "Place after the chapter opening mental model.",
                "pedagogical_purpose": "Build the reader's mental model before implementation details.",
            },
            {
                "suffix": "execution_flow",
                "title": f"{chapter_title}: 실행 흐름과 판단 지점",
                "objective": (
                    "Create a numbered process/data-flow diagram with decision points, state "
                    f"transitions, and failure or recovery paths grounded in: {flow_seed}."
                ),
                "placement_hint": "Place beside the first end-to-end walkthrough.",
                "pedagogical_purpose": "Make control flow and cause-and-effect visible at a glance.",
            },
        ]
        for candidate in candidates[:missing]:
            base_id = f"fig_ch{chapter_index:02d}_{candidate['suffix']}"
            figure_id = base_id
            serial = 2
            while figure_id in used_ids:
                figure_id = f"{base_id}_{serial}"
                serial += 1
            used_ids.add(figure_id)
            plans.append(
                {
                    "figure_id": figure_id,
                    "title": candidate["title"],
                    "plot_type": "diagram",
                    "data_source": "both",
                    "objective": candidate["objective"],
                    "aspect_ratio": "16:9",
                    "chapter_title": chapter_title,
                    "placement_hint": candidate["placement_hint"],
                    "pedagogical_purpose": candidate["pedagogical_purpose"],
                    "auto_added": True,
                }
            )

    outline["plotting_plan"] = plans
    return outline


def _generate_citation_key(authors_list: list[str], year: int, title: str) -> str:
    first_author = (authors_list[0].split()[-1] if authors_list else "Ref")
    clean_author = re.sub(r"[^a-zA-Z]", "", first_author).capitalize() or "Ref"
    year_str = str(year or 2024)
    words = [
        w.capitalize()
        for w in re.sub(r"[^a-zA-Z0-9\s]", "", title.lower()).split()
        if w not in {"the", "a", "an", "in", "on", "at", "for", "to", "of", "and", "with", "by"}
    ]
    title_part = "".join(words[:2]) if words else "Work"
    return f"{clean_author}{year_str}{title_part}"


def _collect_search_tasks(outline: dict) -> list[dict]:
    tasks = []
    plan = outline.get("intro_related_work_plan") or outline.get(
        "reference_research_plan", {}
    )
    if not isinstance(plan, dict):
        plan = {}
    intro_strat = plan.get("introduction_strategy", {})
    if not isinstance(intro_strat, dict):
        intro_strat = {}
    for direction in intro_strat.get("search_directions", []):
        if isinstance(direction, dict):
            direction_str = str(direction.get("query") or direction.get("topic") or direction)
        else:
            direction_str = str(direction)
        if not direction_str.strip():
            continue
        tasks.append(
            {
                "section": "Introduction",
                "focus": direction_str,
                "context": f"Hook: {intro_strat.get('hook_hypothesis', '')}. Gap: {intro_strat.get('problem_gap_hypothesis', '')}",
                "search_type": "exploration",
            }
        )
    rw_strat = plan.get("related_work_strategy", {})
    if not isinstance(rw_strat, dict):
        rw_strat = {}
    for sub in rw_strat.get("subsections", []):
        if isinstance(sub, str):
            sub_title = sub.strip()
            if sub_title:
                tasks.append(
                    {
                        "section": f"Related Work: {sub_title}",
                        "focus": sub_title,
                        "context": str(rw_strat.get("overview", "")),
                        "search_type": "exploration",
                    }
                )
            continue
        if not isinstance(sub, dict):
            continue
        queries = sub.get("limitation_search_queries") or [
            f"{sub.get('subsection_title', '')} {sub.get('methodology_cluster', '')}".strip()
        ]
        for q in queries:
            q_str = str(q).strip()
            if not q_str:
                continue
            tasks.append(
                {
                    "section": f"Related Work: {sub.get('subsection_title', 'General')}",
                    "focus": q_str,
                    "context": f"Mission: {sub.get('sota_investigation_mission', '')}. Hypothesis: {sub.get('limitation_hypothesis', '')}",
                    "search_type": "exploration",
                }
            )
    blueprint = outline.get("section_plan") or outline.get("chapter_plan", [])
    if not isinstance(blueprint, list):
        blueprint = []
    for section in blueprint:
        if not isinstance(section, dict):
            continue
        sec_title = section.get("section_title", "Chapter")
        for sub in section.get("subsections", []):
            if not isinstance(sub, dict):
                continue
            sub_title = sub.get("subsection_title", "Section")
            bullets = " ".join(str(b) for b in sub.get("content_bullets", []))
            for hint in sub.get("citation_hints", []):
                hint_str = str(hint).strip()
                if not hint_str:
                    continue
                tasks.append(
                    {
                        "section": f"{sec_title} - {sub_title}",
                        "focus": hint_str,
                        "context": f"Canonical reference for: {bullets}",
                        "search_type": "targeted",
                    }
                )
    return tasks


def _update_adoc_continuity_ledger(
    continuity_ledger: dict, adoc_text: str, exported_chapters: list[str]
) -> dict:
    anchors = set(re.findall(r"\[\[([^\],]+)", adoc_text))
    anchors.update(re.findall(r"(?m)^\[#([^\],]+)", adoc_text))
    continuity_ledger["defined_labels"] = sorted(anchors)
    continuity_ledger["authored_chapters"] = re.findall(r"(?m)^==\s+(.+)$", adoc_text)
    continuity_ledger["code_listings"] = re.findall(r"(?m)^\[source,([^\]]+)\]", adoc_text)
    continuity_ledger["cited_keys"] = sorted(
        set(m.split(",")[0].strip() for m in re.findall(r"<<([^<>]+)>>", adoc_text))
    )
    continuity_ledger["exported_chapter_files"] = [
        os.path.basename(p) for p in exported_chapters
    ]
    return continuity_ledger


async def _run_asciidoc_authoring_and_qa(
    *,
    base_dir: str,
    manuscript_work_dir: str,
    outline: dict,
    citation_map: dict,
    proposal_text: str,
    notes_text: str,
    guidelines_text: str,
    figures_info: list,
    user_figures_info: list,
    target_audience: str,
    author_voice: str,
    visual_density: str,
    research_cutoff: str,
    strict_asciidoc: bool,
    max_reflections: int,
    model_tier: str,
    reflection_model_tier: str,
    source_input_type: str,
    slide_source_manifest: dict,
    slide_source_context: str,
    codebase_source_manifest: dict,
    codebase_source_context: str,
    paper_source_manifest: dict,
    paper_source_context: str,
    phase_fn,
    log_fn,
    agent_fn,
    parallel_fn,
    pipeline_fn,
) -> dict:
    """AsciiDoc-first Phase 3 & Phase 4 manuscript authoring and QA pipeline."""
    from pathlib import Path

    phase_fn("3. Multi-Chapter Authoring & Continuity Ledger (AsciiDoc)")
    adoc_writeup_dir = os.path.join(base_dir, "asciidoc_writeup")
    os.makedirs(adoc_writeup_dir, exist_ok=True)
    src_figs = os.path.join(manuscript_work_dir, "figures")
    adoc_figs = os.path.join(adoc_writeup_dir, "figures")
    if os.path.isdir(src_figs):
        shutil.copytree(src_figs, adoc_figs, dirs_exist_ok=True)

    book_meta = outline.get("book_metadata", {})
    if not isinstance(book_meta, dict):
        book_meta = {}
    continuity_ledger = {
        "output_format": "asciidoc",
        "book_title": book_meta.get("title", ""),
        "target_audience": target_audience,
        "author_voice": author_voice,
        "running_case_study": book_meta.get("running_case_study", ""),
        "terminology_glossary": book_meta.get("terminology_glossary", {}),
        "prerequisite_graph": outline.get("prerequisite_graph", {}),
        "existing_chapters_or_sections": [],
        "defined_labels": [],
    }

    figures_context = (
        "\n".join(
            f"- Filename: {fig['name']} | Caption: {fig['caption']}"
            f" | Chapter: {fig.get('chapter_title') or 'best editorial fit'}"
            f" | Placement: {fig.get('placement_hint') or 'near first relevant explanation'}"
            f" | Teaching purpose: {fig.get('pedagogical_purpose') or 'clarify the surrounding concept'}"
            for fig in figures_info
        )
        or "No figures provided."
    )
    citation_context = (
        "\n".join(
            f"- Key: {k} | {v['title']} ({v['year']}): {v['abstract']}"
            for k, v in citation_map.items()
        )
        or "No citation data provided."
    )

    author_prompt = (
        f"{section_writing_agent_adoc_prompt}\n\n"
        f"--- INPUT: book_continuity_ledger.json ---\n{json.dumps(continuity_ledger, indent=2, ensure_ascii=False)}\n\n"
        f"--- INPUT: author_voice ---\n{author_voice}\n\n"
        f"--- INPUT: outline.json ---\n{json.dumps(outline, indent=2, ensure_ascii=False)}\n\n"
        f"--- INPUT: citation_map.json ---\n{citation_context}\n\n"
        f"--- INPUT: book_proposal.md ---\n{proposal_text}\n\n"
        f"--- INPUT: technical_notes.md ---\n{notes_text}\n\n"
        + (f"--- INPUT: slide source provenance ---\n{slide_source_context}\n\n" if slide_source_context else "")
        + (f"--- INPUT: codebase source provenance ---\n{codebase_source_context}\n\n" if codebase_source_context else "")
        + (f"--- INPUT: target-paper provenance ---\n{paper_source_context}\n\n" if paper_source_context else "")
        + f"--- INPUT: figures_list ---\n{figures_context}\n\n"
        + f"--- INPUT: editorial manuscript contract ---\n{guidelines_text}\n\n"
        + "Return the FULL completed AsciiDoc manuscript wrapped in ```asciidoc ... ```."
    )

    draft_adoc_raw = await agent_fn(
        prompt=author_prompt,
        schema={"type": "string"},
        role="Principal Technical Book Author (AsciiDoc)",
        model=model_tier,
    )
    current_adoc = parse_agent_asciidoc_response(str(draft_adoc_raw))
    current_adoc, _ = audit_and_clean_adoc_citations(
        current_adoc, set(citation_map.keys()), citation_map
    )
    raw_draft_path = os.path.join(adoc_writeup_dir, "raw_draft_book.adoc")
    with open(raw_draft_path, "w", encoding="utf-8") as fh:
        fh.write(current_adoc)

    exported_chapters = export_modular_adoc_chapters(current_adoc, adoc_writeup_dir)
    _update_adoc_continuity_ledger(continuity_ledger, current_adoc, exported_chapters)
    with open(os.path.join(base_dir, "book_continuity_ledger.json"), "w", encoding="utf-8") as fh:
        json.dump(continuity_ledger, fh, indent=4, ensure_ascii=False)
    log_fn(f"Exported {len(exported_chapters)} modular AsciiDoc chapters and updated book_continuity_ledger.json.")

    phase_fn(
        "4. 4-Persona Paper Review Board & AsciiDoc QA"
        if source_input_type == "research-paper"
        else "4. 3-Persona Editorial Review Board & AsciiDoc QA"
    )
    refinement_workdir = str(
        safe_prepare_managed_subdir(
            Path(base_dir) / "content_refinement_workdir", role="refinement_workdir"
        )
    )
    shutil.copytree(adoc_writeup_dir, refinement_workdir, dirs_exist_ok=True)
    os.makedirs(os.path.join(refinement_workdir, "peer_reviews"), exist_ok=True)

    initial_adoc_path = os.path.join(refinement_workdir, "initial_draft.adoc")
    with open(initial_adoc_path, "w", encoding="utf-8") as fh:
        fh.write(current_adoc)
    valid_init, init_issues = validate_asciidoc_syntax(current_adoc)
    if not valid_init:
        raise RuntimeError(
            f"Initial AsciiDoc manuscript failed syntax validation: {'; '.join(init_issues)}"
        )

    async def _run_adoc_review_board(adoc_text: str, label: str) -> tuple[dict, float]:
        # AsciiDoc is natively human-readable plain text — review directly without Markdown conversion!
        review_personas = list(REVIEW_BOARD_PERSONAS)
        if source_input_type == "research-paper":
            review_personas.append(PAPER_REPRODUCIBILITY_REVIEWER)

        def _spawn_reviewer(persona_tuple):
            persona_id, persona_description = persona_tuple
            sys_prompt = get_agentreview_system_prompt(
                is_knowledgeable=True,
                is_responsible=True,
                is_benign=True,
                persona=persona_id,
            )
            if persona_id == PAPER_REPRODUCIBILITY_REVIEWER[0]:
                sys_prompt += f"\n\nEditorial Role:\n{persona_description}\n"
            r_prompt = (
                f"{sys_prompt}\n\n{AGENTREVIEW_INSTRUCTIONS}\n\n"
                + (
                    f"{PAPER_BACKGROUND_BOOK_GUIDELINES}\n"
                    "Audit especially whether prerequisites truly lead to the target paper, "
                    "paper-specific claims retain locators, equations are re-derived, and "
                    "claim-to-evidence checks are skeptical rather than promotional.\n\n"
                    if source_input_type == "research-paper"
                    else ""
                )
                + f"Here is the technical book manuscript (AsciiDoc) you are asked to review:\n```\n{adoc_text}\n```"
            )
            return agent_fn(
                prompt=r_prompt,
                schema=REVIEW_SCHEMA,
                role=f"Review Board ({label}): {persona_id}",
                model=reflection_model_tier,
            )

        raw_reviews = await parallel_fn(review_personas, _spawn_reviewer)
        parsed_reviews = []
        for r in raw_reviews:
            if isinstance(r, str):
                r = parse_agent_json_response(r) or {}
            parsed_reviews.append(_populate_score_aliases(dict(r)))

        meta_prompt = (
            meta_reviewer_system_prompt.format(reviewer_count=len(parsed_reviews))
            + "\n\n"
            + AGENTREVIEW_INSTRUCTIONS
            + "\n\n"
            + "\n".join(
                f"Review {idx+1} ({review_personas[idx][0]}):\n```json\n{json.dumps(rv, ensure_ascii=False)}\n```"
                for idx, rv in enumerate(parsed_reviews)
            )
        )
        meta_raw = await agent_fn(
            prompt=meta_prompt,
            schema=REVIEW_SCHEMA,
            role=f"Editor-in-Chief Meta-Review ({label})",
            model=reflection_model_tier,
        )
        if isinstance(meta_raw, str):
            meta_raw = parse_agent_json_response(meta_raw) or parsed_reviews[0]
        meta_review = _populate_score_aliases(dict(meta_raw))
        score = float(meta_review.get("Overall", 0))
        review_out = os.path.join(refinement_workdir, "peer_reviews", f"review_{label}.json")
        with open(review_out, "w", encoding="utf-8") as fh:
            json.dump(meta_review, fh, indent=4, ensure_ascii=False)
        log_fn(f"Editorial Review Board score for {label}: {score}/10")
        return meta_review, score

    current_review, current_score = await _run_adoc_review_board(current_adoc, "v0")
    worklogs = {}

    for round_idx in range(max_reflections):
        v_label = f"v{round_idx + 1}"
        rev_prompt = (
            f"{content_refinement_agent_adoc_system_prompt}\n\n"
            f"EDITORIAL REVISION ITERATION {round_idx + 1}.\n"
            f"Current Editorial Review Board Score: {current_score}/10\n"
            f"Review Feedback:\n{json.dumps(current_review, indent=2, ensure_ascii=False)}\n\n"
            f"Author Voice Contract (binding):\n{author_voice}\n\n"
            f"Book Proposal:\n{proposal_text}\n\n"
            f"Publisher Guidelines:\n{guidelines_text}\n\n"
            f"Technical Notes (Ground Truth):\n{notes_text}\n\n"
            f"Citation Map:\n{json.dumps(citation_map, indent=2, ensure_ascii=False)}\n\n"
            f"Current AsciiDoc Manuscript:\n{current_adoc}\n\n"
            f"Return JSON with keys 'worklog' and 'asciidoc' (full revised AsciiDoc)."
        )
        rev_res = await agent_fn(
            prompt=rev_prompt,
            schema=REVISION_ADOC_SCHEMA,
            role=f"Editorial Revision ({v_label})",
            model=reflection_model_tier,
        )
        if isinstance(rev_res, str):
            rev_res = parse_agent_json_response(rev_res) or {}
        new_adoc = parse_agent_asciidoc_response(str(rev_res.get("asciidoc", "")))
        if not new_adoc:
            break
        new_adoc, _ = audit_and_clean_adoc_citations(new_adoc, set(citation_map.keys()), citation_map)
        valid_new, _ = validate_asciidoc_syntax(new_adoc)
        if not valid_new:
            log_fn(f"Revision {v_label} failed AsciiDoc syntax validation; reverting.")
            continue

        new_review, new_score = await _run_adoc_review_board(new_adoc, v_label)
        if new_score >= current_score:
            worklogs[v_label] = {
                "round": round_idx + 1,
                "agent_plan": rev_res.get("worklog", {}),
                "score_before": current_score,
                "score_after": new_score,
                "outcome": "ACCEPTED_SCORE_INCREASE" if new_score > current_score else "ACCEPTED_NEUTRAL_IMPROVEMENT",
            }
            current_adoc = new_adoc
            current_score = new_score
            current_review = new_review
        else:
            worklogs[v_label] = {
                "round": round_idx + 1,
                "agent_plan": rev_res.get("worklog", {}),
                "score_before": current_score,
                "score_after": new_score,
                "outcome": "REJECTED_SCORE_DECREASE",
            }
            break

    with open(os.path.join(refinement_workdir, "content_refinement_worklog.json"), "w", encoding="utf-8") as fh:
        json.dump(worklogs, fh, indent=4, ensure_ascii=False)

    # AsciiDoc Typesetting & Layout QA
    layout_diagnostics = inspect_asciidoc_layout_issues(current_adoc, cwd=refinement_workdir)
    fmt_prompt = (
        f"{format_agent_adoc_system_prompt}\n\n"
        f"Automated AsciiDoc Layout & Syntax Diagnostics:\n{json.dumps(layout_diagnostics, indent=2, ensure_ascii=False)}\n\n"
        f"Publisher Guidelines:\n{guidelines_text}\n\n"
        f"Current AsciiDoc Manuscript:\n{current_adoc}\n\n"
        f"Return the FULL polished AsciiDoc wrapped in ```asciidoc ... ```."
    )
    fmt_raw = await agent_fn(
        prompt=fmt_prompt,
        schema={"type": "string"},
        role="Production AsciiDoc QA Editor",
        model=reflection_model_tier,
    )
    polished_adoc = parse_agent_asciidoc_response(str(fmt_raw)) or current_adoc
    polished_adoc, _ = audit_and_clean_adoc_citations(polished_adoc, set(citation_map.keys()), citation_map)
    valid_pol, _ = validate_asciidoc_syntax(polished_adoc)
    if valid_pol:
        current_adoc = polished_adoc

    # Emit final self-contained AsciiDoc artifacts (NO final_book.md needed!)
    final_book_adoc = os.path.join(base_dir, "final_book.adoc")
    manifest_path = os.path.join(base_dir, "build_manifest.json")

    with open(final_book_adoc, "w", encoding="utf-8") as fh:
        fh.write(current_adoc)
    shutil.copy(final_book_adoc, os.path.join(adoc_writeup_dir, "main.adoc"))

    dst_figs = os.path.join(base_dir, "figures")
    if os.path.isdir(adoc_figs) and os.path.abspath(adoc_figs) != os.path.abspath(dst_figs):
        shutil.copytree(adoc_figs, dst_figs, dirs_exist_ok=True)

    final_valid, final_syn_issues = validate_asciidoc_syntax(current_adoc)
    paper_quality_gate = None
    if paper_source_manifest:
        from utils.paper_analysis import validate_paper_background_manuscript

        paper_quality_gate = validate_paper_background_manuscript(current_adoc)
    paper_contract_valid = bool(
        paper_quality_gate is None or paper_quality_gate.get("passed")
    )
    if strict_asciidoc and (not final_valid or not paper_contract_valid):
        failures = list(final_syn_issues)
        if paper_quality_gate:
            failures.extend(paper_quality_gate.get("failures", []))
        raise RuntimeError(
            "Final publication quality gate failed: " + "; ".join(failures)
        )
    combined_failures = list(final_syn_issues)
    if paper_quality_gate:
        combined_failures.extend(paper_quality_gate.get("failures", []))
    quality_gate = {
        "passed": final_valid and paper_contract_valid,
        "syntax_valid": final_valid,
        "syntax_issues": final_syn_issues,
        "paper_background_book": paper_quality_gate,
        "renderer": "external-asciidoc-typst",
        "failures": combined_failures,
    }
    is_publication_grade = bool(quality_gate["passed"])

    async def _finalize_adoc_stage(stage_name: str):
        if stage_name == "chapter_and_ledger_sync":
            chapters = export_modular_adoc_chapters(current_adoc, adoc_writeup_dir)
            _update_adoc_continuity_ledger(continuity_ledger, current_adoc, chapters)
            with open(os.path.join(base_dir, "book_continuity_ledger.json"), "w", encoding="utf-8") as fh:
                json.dump(continuity_ledger, fh, indent=4, ensure_ascii=False)
            return chapters
        if stage_name == "build_manifest":
            manifest = {
                "output_format": "asciidoc",
                "render_mode": "external-asciidoc-typst",
                "is_publication_grade": is_publication_grade,
                "publication_quality_gate": quality_gate,
                "final_book_adoc": os.path.basename(final_book_adoc),
                "markdown_exported": False,
                "source_input_type": source_input_type,
                "research_cutoff": research_cutoff,
                "author_voice": author_voice,
                "visual_density": visual_density,
                "ready_figure_count": len(figures_info),
                "user_figure_count": len(user_figures_info),
            }
            if paper_source_manifest:
                manifest["target_paper"] = {
                    "title": paper_source_manifest.get("title"),
                    "source_sha256": paper_source_manifest.get("source_sha256"),
                    "page_count": paper_source_manifest.get("page_count"),
                    "identifiers": paper_source_manifest.get("identifiers", {}),
                    "source_figures_reused": bool(
                        paper_source_manifest.get("approved_source_figures")
                    ),
                }
                graph = outline.get("prerequisite_graph", {})
                manifest["prerequisite_graph_node_count"] = len(
                    graph.get("nodes", []) if isinstance(graph, dict) else []
                )
                manifest["prerequisite_graph"] = "prerequisite_graph.json"
                manifest["paper_analysis_artifacts"] = [
                    "claims_and_assumptions.json",
                    "equation_prerequisites.json",
                    "prior_work_lineage.json",
                    "experiment_reproduction_plan.json",
                ]
            with open(manifest_path, "w", encoding="utf-8") as fh:
                json.dump(manifest, fh, indent=4, ensure_ascii=False)
            return manifest
        return None

    pipeline_outputs = await pipeline_fn(
        ["chapter_and_ledger_sync", "build_manifest"],
        _finalize_adoc_stage,
    )
    final_chapters = (
        pipeline_outputs[0]
        if isinstance(pipeline_outputs, list) and len(pipeline_outputs) > 0
        else export_modular_adoc_chapters(current_adoc, adoc_writeup_dir)
    )

    result_status = "success" if is_publication_grade else "invalid_asciidoc"
    log_fn(
        f"✅ BookOrchestra manuscript complete ({result_status})! "
        f"Final Score: {current_score}/10 | AsciiDoc: {final_book_adoc} | "
        f"Chapters: {len(final_chapters)}"
    )
    return {
        "status": result_status,
        "output_format": "asciidoc",
        "render_mode": "external-asciidoc-typst",
        "is_publication_grade": is_publication_grade,
        "final_score": current_score,
        "final_book_adoc": final_book_adoc,
        "final_book_html": None,
        "final_book_pdf": None,
        "delivered_pdf": None,
        "build_manifest": manifest_path,
        "source_input_type": source_input_type,
        "chapters": final_chapters,
    }


async def run_book_orchestra_workflow(
    workflow_args: dict,
    phase_fn,
    log_fn,
    agent_fn,
    parallel_fn,
    pipeline_fn,
) -> dict:
    """
    Core async orchestration entrypoint callable both at top level inside `run_workflow`
    and in unit/integration tests with mocked workflow primitives.
    """
    output_format = str(workflow_args.get("output_format") or "asciidoc").strip().lower()
    if output_format != "asciidoc":
        raise ValueError("BookOrchestra supports AsciiDoc output only.")
    raw_materials_rel = workflow_args.get("raw_materials_dir")
    slides_rel = workflow_args.get("slides_file")
    codebase_rel = workflow_args.get("codebase_dir")
    paper_rel = workflow_args.get("paper_file")
    paper_id = workflow_args.get("paper_id")
    paper_figure_license_manifest = workflow_args.get(
        "paper_figure_license_manifest"
    )
    if paper_figure_license_manifest and not (paper_rel or paper_id):
        raise ValueError(
            "paper_figure_license_manifest requires paper_file or paper_id."
        )
    output_rel = workflow_args.get("output_dir", "./book_output_agy")
    proposal_filename = workflow_args.get("proposal_filename", "book_proposal.md")
    notes_filename = workflow_args.get("technical_notes_filename", "technical_notes.md")
    target_audience = workflow_args.get(
        "target_audience", "Senior Software & Systems Engineers"
    )
    book_style = workflow_args.get(
        "book_style", "Practical Architecture & Production Engineering"
    )
    author_voice = str(
        workflow_args.get("author_voice")
        or (
            "Derive and preserve the proposal's own voice. Prefer a warm, exploratory, "
            "reader-facing engineering narrative with concrete examples and varied pacing; "
            "do not default to dense institutional or reference-manual prose."
        )
    ).strip()
    use_plotting = bool(workflow_args.get("use_plotting", True))
    visual_density = _normalize_visual_density(
        workflow_args.get("visual_density", "high")
    )
    strict_asciidoc = bool(workflow_args.get("strict_asciidoc", False))
    max_reflections = int(workflow_args.get("max_reflections", 2))
    raw_cutoff = workflow_args.get("research_cutoff")
    if not raw_cutoff or str(raw_cutoff).strip().lower() in ("current", "auto", "latest", "none", "null"):
        research_cutoff = datetime.datetime.now().strftime("%Y-%m")
    else:
        research_cutoff = str(raw_cutoff).strip()
    model_tier = workflow_args.get(
        "writer_model_name", workflow_args.get("model", "inherit")
    )
    reflection_model_tier = workflow_args.get(
        "reflection_model_name", "pro" if model_tier == "inherit" else model_tier
    )
    plotting_model_tier = workflow_args.get("plotting_model_name", "flash")
    image_model_name = workflow_args.get("image_model_name", "image-generator")
    plotting_max_critic_rounds = max(
        0, int(workflow_args.get("plotting_max_critic_rounds", 3))
    )

    base_dir_arg = (
        output_rel
        if os.path.isabs(output_rel)
        else os.path.join(_WORK_ROOT, output_rel)
    )
    supplied_sources = [
        value
        for value in (raw_materials_rel, slides_rel, codebase_rel, paper_rel, paper_id)
        if value and str(value).strip()
    ]
    if len(supplied_sources) > 1:
        raise ValueError(
            "raw_materials_dir, slides_file, codebase_dir, paper_file, and paper_id are mutually exclusive inputs."
        )
    if paper_rel or paper_id:
        from utils.paper_ingestion import prepare_paper_materials
        from utils.paper_analysis import download_arxiv_pdf

        download_workspace = None
        try:
            if paper_id:
                download_workspace = tempfile.TemporaryDirectory(
                    prefix="book_orchestra_arxiv_"
                )
                paper_path = str(
                    download_arxiv_pdf(
                        str(paper_id),
                        os.path.join(download_workspace.name, "paper.pdf"),
                    )
                )
            else:
                paper_path = (
                    paper_rel
                    if os.path.isabs(paper_rel)
                    else os.path.join(_WORK_ROOT, paper_rel)
                )
            license_manifest_path = None
            if paper_figure_license_manifest:
                license_manifest_path = (
                    paper_figure_license_manifest
                    if os.path.isabs(paper_figure_license_manifest)
                    else os.path.join(_WORK_ROOT, paper_figure_license_manifest)
                )
            validate_paper_output_workspace(paper_path, base_dir_arg)
            paper_result = prepare_paper_materials(
                paper_path,
                os.path.join(base_dir_arg, "raw_materials"),
                target_audience=target_audience,
                book_style=book_style,
                author_voice=author_voice,
                paper_identifier=str(paper_id) if paper_id else None,
                figure_license_manifest=license_manifest_path,
            )
        finally:
            if download_workspace is not None:
                download_workspace.cleanup()
        raw_materials_dir = paper_result["raw_materials_dir"]
        log_fn(
            "Prepared paper-grounded source materials: "
            f"{paper_result['page_count']} pages, "
            f"{paper_result['section_count']} section locators, and "
            f"{paper_result['equation_count']} numbered equations."
        )
    elif slides_rel:
        slides_path = (
            slides_rel
            if os.path.isabs(slides_rel)
            else os.path.join(_WORK_ROOT, slides_rel)
        )
        from utils.slide_ingestion import prepare_slide_materials

        validate_slide_output_workspace(slides_path, base_dir_arg)
        slide_result = prepare_slide_materials(
            slides_path,
            os.path.join(base_dir_arg, "raw_materials"),
            target_audience=target_audience,
            book_style=book_style,
            author_voice=author_voice,
        )
        raw_materials_dir = slide_result["raw_materials_dir"]
        log_fn(
            "Prepared slide-grounded source materials: "
            f"{slide_result['included_slide_count']} included slides/pages, "
            f"{slide_result['hidden_slide_count']} hidden, and "
            f"{slide_result['extracted_figure_count']} reusable visuals."
        )
    elif codebase_rel:
        codebase_path = (
            codebase_rel
            if os.path.isabs(codebase_rel)
            else os.path.join(_WORK_ROOT, codebase_rel)
        )
        from utils.codebase_ingestion import prepare_codebase_materials

        validate_codebase_output_workspace(codebase_path, base_dir_arg)
        codebase_result = prepare_codebase_materials(
            codebase_path,
            os.path.join(base_dir_arg, "raw_materials"),
            target_audience=target_audience,
            book_style=book_style,
            author_voice=author_voice,
        )
        raw_materials_dir = codebase_result["raw_materials_dir"]
        log_fn(
            "Prepared codebase-grounded source materials: "
            f"{codebase_result['included_file_count']} evidence files and "
            f"{codebase_result['redaction_count']} secret-like values redacted."
        )
    else:
        if not raw_materials_rel or not str(raw_materials_rel).strip():
            raise ValueError(
                "raw_materials_dir is required unless slides_file, codebase_dir, paper_file, or paper_id is supplied."
            )
        raw_materials_rel = str(raw_materials_rel).strip()
        raw_materials_dir = (
            raw_materials_rel
            if os.path.isabs(raw_materials_rel)
            else os.path.join(_WORK_ROOT, raw_materials_rel)
        )

    (
        _,
        base_path,
        target_raw_path,
        manuscript_work_path,
    ) = prepare_safe_output_workspace(
        raw_materials_dir=raw_materials_dir,
        output_dir=base_dir_arg,
    )
    base_dir = str(base_path)
    target_raw_dir = str(target_raw_path)
    manuscript_work_dir = str(manuscript_work_path)

    figures_dir = os.path.join(manuscript_work_dir, "figures")
    os.makedirs(figures_dir, exist_ok=True)
    user_figures_dir = os.path.join(target_raw_dir, "figures")
    if os.path.exists(user_figures_dir):
        shutil.copytree(user_figures_dir, figures_dir, dirs_exist_ok=True)
    user_figures_info = _catalog_user_figures(figures_dir)

    proposal_path = _resolve_file(
        target_raw_dir,
        proposal_filename,
        ["book_proposal.md", "idea_sparse.md", "idea_dense.md", "idea.md"],
    )
    notes_path = _resolve_file(
        target_raw_dir,
        notes_filename,
        ["technical_notes.md", "experimental_log.md"],
    )
    proposal_text = _read_text(proposal_path)
    notes_text = _read_text(notes_path)
    slide_source_manifest, slide_source_context = _load_slide_source_context(
        target_raw_dir
    )
    codebase_source_manifest, codebase_source_context = _load_codebase_source_context(
        target_raw_dir
    )
    (
        paper_source_manifest,
        prerequisite_graph_seed,
        paper_structured_seeds,
        paper_source_context,
    ) = _load_paper_source_context(target_raw_dir)
    source_input_type = _detect_source_input_type(
        slide_source_manifest,
        codebase_source_manifest,
        paper_source_manifest,
        proposal_path,
        notes_path,
    )
    guidelines_text = DEFAULT_EDITORIAL_GUIDELINES
    if paper_source_manifest:
        guidelines_text += "\n" + PAPER_BACKGROUND_BOOK_GUIDELINES

    # =========================================================================
    # PHASE 1: Book Blueprint & Table of Contents
    # =========================================================================
    phase_fn("1. Book Blueprint & Architecture Plan")
    log_fn(f"Designing Book Blueprint for target audience: {target_audience}")

    blueprint_prompt = (
        outline_agent_system_prompt.format(cutoff_date=research_cutoff)
        + f"\n\nPublishing Profile:\n- Target Audience: {target_audience}\n- Book Style: {book_style}\n- Author Voice Contract: {author_voice}\n- Visual Density: {visual_density}\n\n"
        + f"--- 'book_proposal.md' ---\n{proposal_text}\n\n"
        + f"--- 'technical_notes.md' ---\n{notes_text}\n\n"
        + (
            f"--- 'slide_source_manifest.json' (provenance summary) ---\n{slide_source_context}\n\n"
            if slide_source_context
            else ""
        )
        + (
            f"--- 'codebase_source_manifest.json' (provenance summary) ---\n{codebase_source_context}\n\n"
            if codebase_source_context
            else ""
        )
        + (
            f"--- 'paper_source_manifest.json' and prerequisite graph ---\n{paper_source_context}\n\n"
            if paper_source_context
            else ""
        )
        + f"--- editorial manuscript contract ---\n{guidelines_text}\n"
    )

    raw_outline = await agent_fn(
        prompt=blueprint_prompt,
        schema=OUTLINE_SCHEMA,
        role="Book Blueprint Architect",
        model=model_tier,
    )
    if isinstance(raw_outline, str):
        raw_outline = parse_agent_json_response(raw_outline) or json.loads(raw_outline)
    outline = _normalize_book_blueprint(dict(raw_outline))
    if paper_source_manifest and not outline.get("prerequisite_graph"):
        outline["prerequisite_graph"] = prerequisite_graph_seed
    if paper_source_manifest:
        for key, seed in paper_structured_seeds.items():
            if not outline.get(key):
                outline[key] = seed
    if use_plotting:
        before_visual_count = len(outline.get("plotting_plan", []))
        outline = _ensure_visual_coverage(outline, visual_density)
        after_visual_count = len(outline.get("plotting_plan", []))
        if after_visual_count > before_visual_count:
            log_fn(
                f"Visual coverage policy ({visual_density}) added "
                f"{after_visual_count - before_visual_count} chapter-learning diagrams."
            )

    outline_path = os.path.join(base_dir, "outline.json")
    with open(outline_path, "w", encoding="utf-8") as f:
        json.dump(outline, f, indent=4, ensure_ascii=False)
    if paper_source_manifest:
        paper_artifacts = {
            "prerequisite_graph.json": outline.get(
                "prerequisite_graph", prerequisite_graph_seed
            ),
            "claims_and_assumptions.json": outline.get(
                "claims_and_assumptions",
                paper_structured_seeds.get("claims_and_assumptions", {}),
            ),
            "equation_prerequisites.json": outline.get(
                "equation_prerequisite_map",
                paper_structured_seeds.get("equation_prerequisite_map", []),
            ),
            "prior_work_lineage.json": outline.get(
                "prior_work_lineage",
                paper_structured_seeds.get("prior_work_lineage", {}),
            ),
            "experiment_reproduction_plan.json": outline.get(
                "experiment_reproduction_plan",
                paper_structured_seeds.get("experiment_reproduction_plan", {}),
            ),
        }
        for filename, value in paper_artifacts.items():
            with open(os.path.join(base_dir, filename), "w", encoding="utf-8") as stream:
                json.dump(value, stream, indent=4, ensure_ascii=False)
    log_fn(
        f"Book Blueprint saved to {outline_path} "
        f"({len(outline.get('section_plan', []))} main chapters planned)."
    )

    # =========================================================================
    # PHASE 2: Technical Ecosystem Research & Visuals (Parallel Fan-out)
    # =========================================================================
    phase_fn("2. Technical Ecosystem Research & Architecture Visuals")
    lit_output_dir = os.path.join(base_dir, "literature_agent_output")
    os.makedirs(lit_output_dir, exist_ok=True)

    search_tasks = _collect_search_tasks(outline)
    log_fn(f"Executing {len(search_tasks)} reference discovery tasks in parallel...")

    def _make_search_agent(task):
        t_prompt = (
            f"Find authoritative technical references (foundational systems papers, RFCs, "
            f"official engineering specifications, or classic books) published on or before {research_cutoff}.\n"
            f"Section: {task['section']}\n"
            f"Search Focus: {task['focus']}\n"
            f"Context: {task['context']}\n"
            f"CRITICAL: Include verifiable identifiers (doi, arxiv_id, rfc_number, isbn, or official url) "
            f"and source_type ('paper', 'book', 'rfc', 'standard', 'techreport'). "
            f"Return 1 exact canonical reference if targeted, or 3-5 top references if exploration."
        )
        return agent_fn(
            prompt=t_prompt,
            schema=CANDIDATES_SCHEMA,
            role=f"Research: {task['focus'][:32]}",
            type_name="research",
            model="flash" if model_tier == "inherit" else model_tier,
        )

    if search_tasks:
        discovery_results = await parallel_fn(search_tasks, _make_search_agent)
    else:
        discovery_results = []

    registry = {}
    grounding_notes_blob = f"{proposal_text}\n{notes_text}"
    for task, res in zip(search_tasks, discovery_results):
        if isinstance(res, str):
            res = parse_agent_json_response(res) or {}
        if not isinstance(res, dict):
            continue
        task_grounding = f"{grounding_notes_blob}\n{task.get('focus', '')}\n{task.get('context', '')}"
        cands = res.get("candidates", [])
        if not isinstance(cands, list):
            continue
        for cand in cands:
            if not isinstance(cand, dict):
                continue
            title = str(cand.get("title") or "").strip()
            if not title:
                continue
            if not is_reference_before_cutoff(cand, research_cutoff):
                log_fn(
                    f"Skipping reference after cutoff ({research_cutoff}): {title} ({cand.get('year')})"
                )
                continue
            is_verified, ver_src = has_verifiable_identifier_or_grounding(
                cand, grounding_text=task_grounding
            )
            if not is_verified:
                log_fn(f"Skipping unverified reference (no DOI/URL/RFC/ISBN or grounding): {title}")
                continue
            norm = re.sub(r"[^a-z0-9]", "", title.lower())
            if norm in registry:
                continue
            authors = cand.get("authors") or ["Technical Authors"]
            year = int(cand.get("year") or 2024)
            key = _generate_citation_key(authors, year, title)
            registry[norm] = {
                "citation_key": key,
                "title": title,
                "authors": authors,
                "venue": cand.get("venue") or "Systems & Engineering Literature",
                "year": year,
                "abstract": cand.get("summary") or cand.get("reason") or title,
                "found_in_section": task["section"],
                "reason": cand.get("reason", ""),
                "source_type": cand.get("source_type"),
                "doi": cand.get("doi"),
                "arxiv_id": cand.get("arxiv_id"),
                "rfc_number": cand.get("rfc_number"),
                "isbn": cand.get("isbn"),
                "url": cand.get("url"),
                "verification_source": ver_src,
            }

    papers_list = list(registry.values())
    # Deduplicate citation keys & build properly typed BibTeX + citation_map
    seen_keys = set()
    bib_entries = []
    citation_map = {}
    section_to_keys = {}
    for p in papers_list:
        base_key = p["citation_key"]
        ukey = base_key
        sfx = "a"
        while ukey in seen_keys:
            ukey = f"{base_key}{sfx}"
            sfx = chr(ord(sfx) + 1)
        p["citation_key"] = ukey
        seen_keys.add(ukey)
        bib_entries.append(format_bibtex_entry(p))
        citation_map[ukey] = {
            "citation_key": ukey,
            "title": p["title"],
            "authors": p["authors"],
            "venue": p["venue"],
            "year": p["year"],
            "abstract": p["abstract"],
            "source_type": p.get("source_type"),
            "doi": p.get("doi"),
            "arxiv_id": p.get("arxiv_id"),
            "rfc_number": p.get("rfc_number"),
            "isbn": p.get("isbn"),
            "url": p.get("url"),
            "verification_source": p.get("verification_source"),
        }
        sec = p["found_in_section"]
        section_to_keys.setdefault(sec, []).append(ukey)

    # Inject citation candidates into outline
    plan = outline.get("intro_related_work_plan", {})
    if isinstance(plan, dict):
        if not isinstance(plan.get("introduction_strategy"), dict):
            plan["introduction_strategy"] = {}
        plan["introduction_strategy"]["citation_candidates"] = list(
            set(section_to_keys.get("Introduction", []))
        )
        rw = plan.get("related_work_strategy")
        if isinstance(rw, dict):
            for idx, sub in enumerate(rw.get("subsections", [])):
                if isinstance(sub, dict):
                    k = f"Related Work: {sub.get('subsection_title', 'General')}"
                    sub["citation_candidates"] = section_to_keys.get(k, [])
                elif isinstance(sub, str):
                    k = f"Related Work: {sub.strip()}"
                    rw["subsections"][idx] = {
                        "subsection_title": sub.strip(),
                        "citation_candidates": section_to_keys.get(k, []),
                    }
    for sec in outline.get("section_plan", []):
        if not isinstance(sec, dict):
            continue
        sec_title = sec.get("section_title", "Chapter")
        for sub in sec.get("subsections", []):
            if isinstance(sub, dict):
                k = f"{sec_title} - {sub.get('subsection_title', 'Section')}"
                sub["citation_candidates"] = section_to_keys.get(k, [])

    if paper_source_manifest:
        proposed_lineage = outline.get("prior_work_lineage", {})
        verified_nodes = []
        for citation_key, citation in citation_map.items():
            verified_nodes.append(
                {
                    "id": citation_key,
                    "title": citation.get("title"),
                    "authors": citation.get("authors", []),
                    "year": citation.get("year"),
                    "doi": citation.get("doi"),
                    "arxiv_id": citation.get("arxiv_id"),
                    "url": citation.get("url"),
                    "verification_source": citation.get("verification_source"),
                    "verified": True,
                }
            )
        target_node = {
            "id": "target-paper",
            "title": paper_source_manifest.get("title") or "Target paper",
            "identifiers": paper_source_manifest.get("identifiers", {}),
            "source_sha256": paper_source_manifest.get("source_sha256"),
            "verified": True,
        }
        verified_lineage = {
            "schema_version": 2,
            "target_paper": target_node,
            "nodes": [target_node, *verified_nodes],
            "edges": [
                {
                    "from": node["id"],
                    "to": "target-paper",
                    "relation": "cited-or-contextual-prior-work",
                    "verified_reference": True,
                }
                for node in verified_nodes
            ],
            "proposed_semantic_lineage": proposed_lineage,
            "verification_note": (
                "Nodes come from the verified literature-discovery stage. The generic "
                "edge relation does not assert causal or intellectual dependence; inspect "
                "proposed_semantic_lineage and the target paper before making that claim."
            ),
        }
        outline["prior_work_lineage"] = verified_lineage
        with open(
            os.path.join(base_dir, "prior_work_lineage.json"),
            "w",
            encoding="utf-8",
        ) as stream:
            json.dump(verified_lineage, stream, indent=4, ensure_ascii=False)

    with open(os.path.join(lit_output_dir, "references.bib"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(bib_entries))
    with open(
        os.path.join(lit_output_dir, "citation_map.json"), "w", encoding="utf-8"
    ) as f:
        json.dump(citation_map, f, indent=4, ensure_ascii=False)
    with open(
        os.path.join(lit_output_dir, "outline_v1.json"), "w", encoding="utf-8"
    ) as f:
        json.dump(outline, f, indent=4, ensure_ascii=False)
    shutil.copy(os.path.join(lit_output_dir, "outline_v1.json"), outline_path)
    # Generate Architecture Diagrams & Benchmark Plots in Parallel if enabled
    figures_info = list(user_figures_info)
    if figures_info:
        log_fn(f"Registered {len(figures_info)} user-supplied figure(s).")
    raw_plotting = outline.get("plotting_plan", []) if use_plotting else []
    plotting_plan = [fp for fp in raw_plotting if isinstance(fp, dict)] if isinstance(raw_plotting, list) else []
    if plotting_plan:
        log_fn(
            f"Generating {len(plotting_plan)} architecture diagrams and benchmark plots in parallel "
            f"(max_critic_rounds={plotting_max_critic_rounds})..."
        )

        # Limit concurrent image-generator calls to avoid burst 429 RESOURCE_EXHAUSTED errors
        image_gen_semaphore = asyncio.Semaphore(2)
        _image_schema = {
            "type": "object",
            "properties": {
                "image_path": {
                    "type": "string",
                    "description": "Exact absolute path where the generated PNG or JPEG image file was saved.",
                },
                "error": {
                    "type": "string",
                    "description": "Error reason if generation failed, or empty string on success.",
                },
            },
            "required": ["image_path"],
        }

        def _is_quota_error_response(resp) -> bool:
            text = json.dumps(resp, ensure_ascii=False) if isinstance(resp, dict) else str(resp or "")
            low = text.lower()
            return any(
                tok in low
                for tok in (
                    "resource_exhausted",
                    "429",
                    "too many requests",
                    "quota",
                    "rate limit",
                )
            )

        async def _generate_with_image_agent(
            fig_id: str,
            visual_prompt: str,
            role_label: str,
            max_attempts: int = 2,
        ) -> tuple[bytes | None, str | None]:
            for attempt in range(max(1, max_attempts)):
                try:
                    async with image_gen_semaphore:
                        diag_resp = await agent_fn(
                            prompt=visual_prompt,
                            schema=_image_schema,
                            role=role_label if attempt == 0 else f"{role_label} (retry {attempt})",
                            type_name=image_model_name,
                        )
                    raw_bytes, fmt = extract_safe_generated_image_bytes(
                        diag_resp, figures_dir=figures_dir
                    )
                    if raw_bytes and fmt in (".png", ".jpg"):
                        return raw_bytes, fmt
                    if _is_quota_error_response(diag_resp):
                        log_fn(
                            f"⚠️ Image generation quota/capacity limit hit for '{fig_id}'; stopping retries."
                        )
                        return None, None
                except Exception as exc:
                    if _is_quota_error_response(str(exc)):
                        log_fn(
                            f"⚠️ Image generation quota/capacity error for '{fig_id}'; stopping retries."
                        )
                        return None, None
            return None, None

        async def _generate_single_visual(fig_plan: dict) -> dict:
            fig_id = sanitize_slug(
                fig_plan.get("figure_id", "fig_architecture"),
                default="fig_architecture",
            )
            title = fig_plan.get("title", fig_id)
            plot_type = str(fig_plan.get("plot_type") or "diagram").lower()
            objective = fig_plan.get("objective", "")
            aspect_ratio = fig_plan.get("aspect_ratio", "16:9")
            pedagogical_purpose = fig_plan.get("pedagogical_purpose", "")
            chapter_title = str(fig_plan.get("chapter_title", "")).strip()
            chapter_blueprint = next(
                (
                    section
                    for section in outline.get("section_plan", [])
                    if isinstance(section, dict)
                    and str(section.get("section_title", "")).strip() == chapter_title
                ),
                {},
            )

            raw_bytes: bytes | None = None
            ext: str | None = None
            generated_by = "failed"

            if "plot" in plot_type or "chart" in plot_type:
                if _find_matplotlib_python() is not None:
                    code_prompt = (
                        f"{PLOT_PLANNER_AGENT_SYSTEM_PROMPT}\n\n"
                        f"{PLOT_VISUALIZER_AGENT_SYSTEM_PROMPT}\n\n"
                        f"Title: {title}\nObjective: {objective}\nAspect Ratio: {aspect_ratio}\n"
                        f"Raw Technical Notes & Benchmarks:\n{notes_text}\n\n"
                        f"STRICT SANDBOX RULES:\n"
                        f"- ONLY import from: matplotlib, matplotlib.pyplot, matplotlib.patches, "
                        f"matplotlib.ticker, matplotlib.cm, matplotlib.colors, matplotlib.lines, "
                        f"matplotlib.gridspec, matplotlib.patheffects, numpy, math, statistics.\n"
                        f"- NEVER import os, sys, platform, pathlib, or matplotlib.font_manager "
                        f"(Korean/Unicode fonts and minus signs are ALREADY pre-configured by the sandbox).\n"
                        f"- NEVER call plt.savefig() or plt.show(); the sandbox captures the active figure automatically.\n"
                        f"- Return ONLY clean, runnable Python code wrapped in ```python ... ```."
                    )
                    code_resp = await agent_fn(
                        prompt=code_prompt,
                        schema={"type": "string"},
                        role=f"Benchmark Plotter: {fig_id}",
                        model=plotting_model_tier,
                    )
                    current_code = str(code_resp)
                    b64_img = execute_plot_code_worker(
                        current_code, allow_placeholder_fallback=False
                    )

                    for critic_round in range(plotting_max_critic_rounds):
                        if b64_img and critic_round > 0:
                            break
                        critic_prompt = (
                            f"You are a Senior Performance Engineer & Matplotlib Code Reviewer.\n"
                            f"Review the following Matplotlib plot code for numerical fidelity, clarity, and sandbox compliance.\n\n"
                            f"Figure ID: {fig_id}\nTitle: {title}\nObjective: {objective}\n"
                            f"Execution Succeeded: {bool(b64_img)}\n"
                            f"Current Matplotlib Code:\n{current_code}\n\n"
                            f"SANDBOX RULES: Only import matplotlib.pyplot/patches/ticker/lines/gridspec, numpy, math, statistics. "
                            f"Do NOT import platform, os, sys, or font_manager. Do NOT call plt.savefig() or plt.show().\n\n"
                            f"OUTPUT FORMAT: If Execution Succeeded is True and the plot code is valid and accurate, "
                            f"reply with the exact text: No changes needed.\n"
                            f"Otherwise reply ONLY with the corrected runnable Python code inside ```python ... ``` (do NOT wrap in JSON)."
                        )
                        critic_resp = await agent_fn(
                            prompt=critic_prompt,
                            schema={"type": "string"},
                            role=f"Plot Critic ({fig_id} r{critic_round + 1})",
                            model=plotting_model_tier,
                        )
                        critic_str = str(critic_resp).strip()
                        if "no changes needed" in critic_str.lower() and b64_img:
                            break
                        if "```python" in critic_str:
                            cand_b64 = execute_plot_code_worker(
                                critic_str, allow_placeholder_fallback=False
                            )
                            if cand_b64:
                                current_code = critic_str
                                b64_img = cand_b64
                                break

                    if b64_img:
                        cand_bytes = base64.b64decode(b64_img)
                        cand_fmt = detect_media_format(cand_bytes)
                        if cand_fmt in (".png", ".jpg"):
                            raw_bytes, ext = cand_bytes, cand_fmt
                            generated_by = "matplotlib"

                # If matplotlib is not installed or plot code failed, render a crisp data chart via image-generator
                if raw_bytes is None:
                    chart_prompt = (
                        f"{PLOT_PLANNER_AGENT_SYSTEM_PROMPT}\n\n"
                        f"Generate a crisp, publication-grade white-background engineering data chart image "
                        f"(aspect ratio {aspect_ratio}) for:\n"
                        f"Title: {title}\n"
                        f"Objective: {objective}\n\n"
                        f"Teaching purpose: {pedagogical_purpose}\n"
                        f"Use ONLY the exact quantitative figures from the technical notes below (never fabricate numbers). "
                        f"Keep labels sharp, legible, and clean with high contrast on a pure white background.\n\n"
                        f"Technical Notes:\n{notes_text[:8000]}\n\n"
                        f"Save the generated image file and return its exact absolute path in `image_path`."
                    )
                    raw_bytes, ext = await _generate_with_image_agent(
                        fig_id=fig_id,
                        visual_prompt=chart_prompt,
                        role_label=f"Chart Illustrator: {fig_id}",
                        max_attempts=min(2, max(1, plotting_max_critic_rounds)),
                    )
                    if raw_bytes and ext:
                        generated_by = "image-generator"
            else:
                diag_spec = (
                    f"Title: {title}\n"
                    f"Objective: {objective}\n"
                    f"Teaching purpose: {pedagogical_purpose}\n"
                    f"Aspect Ratio: {aspect_ratio}\n"
                    f"Chapter Blueprint:\n{json.dumps(chapter_blueprint, ensure_ascii=False)[:6000]}\n"
                    f"Architecture Context:\n{proposal_text[:6000]}"
                )
                diag_prompt = (
                    f"{DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT}\n\n"
                    f"Generate a crisp, pure white-background technical architecture diagram "
                    f"(O'Reilly / DDIA editorial style, legible text, no baked-in figure number caption) for:\n"
                    f"{diag_spec}\n\n"
                    f"Use the manuscript's language for labels. Keep the visual focused: prefer 5–12 labeled "
                    f"elements, explicit arrow direction, a clear reading order, and generous whitespace. "
                    f"Do not add components or claims absent from the supplied blueprint/context.\n\n"
                    f"Save the generated image file and return its exact absolute path in `image_path`."
                )
                raw_bytes, ext = await _generate_with_image_agent(
                    fig_id=fig_id,
                    visual_prompt=diag_prompt,
                    role_label=f"Architecture Illustrator: {fig_id}",
                    max_attempts=min(2, max(1, plotting_max_critic_rounds)),
                )
                if raw_bytes and ext:
                    generated_by = "image-generator"

            caption = f"{title}: {objective}".strip(": ")
            if not raw_bytes or ext not in (".png", ".jpg"):
                return {
                    "figure_id": fig_id,
                    "title": title,
                    "name": None,
                    "image_path": None,
                    "caption": caption,
                    "chapter_title": fig_plan.get("chapter_title", ""),
                    "placement_hint": fig_plan.get("placement_hint", ""),
                    "pedagogical_purpose": fig_plan.get(
                        "pedagogical_purpose", ""
                    ),
                    "generated_by": "failed",
                    "status": "failed",
                    "error": "No valid PNG or JPEG was produced after generation attempts.",
                    "size_bytes": 0,
                }

            filename = f"{fig_id}{ext}"
            if os.path.exists(os.path.join(figures_dir, filename)):
                stem = f"{fig_id}_generated"
                filename = f"{stem}{ext}"
                serial = 2
                while os.path.exists(os.path.join(figures_dir, filename)):
                    filename = f"{stem}_{serial}{ext}"
                    serial += 1
            img_rel = f"figures/{filename}"
            img_abs_path = resolve_safe_child_path(figures_dir, filename)
            img_abs = str(img_abs_path)
            os.makedirs(os.path.dirname(img_abs), exist_ok=True)
            with open(img_abs, "wb") as fh:
                fh.write(raw_bytes)

            return {
                "figure_id": fig_id,
                "title": title,
                "name": filename,
                "image_path": img_rel,
                "caption": caption,
                "chapter_title": fig_plan.get("chapter_title", ""),
                "placement_hint": fig_plan.get("placement_hint", ""),
                "pedagogical_purpose": fig_plan.get("pedagogical_purpose", ""),
                "generated_by": generated_by,
                "status": "ready",
                "size_bytes": len(raw_bytes),
            }

        plot_results = await parallel_fn(plotting_plan, _generate_single_visual)
        ready_results = [
            result
            for result in plot_results
            if isinstance(result, dict)
            and result.get("status") == "ready"
            and result.get("name")
        ]
        failed_count = len(plot_results) - len(ready_results)
        log_fn(
            f"Visual generation complete: {len(ready_results)}/{len(plot_results)} real images generated; "
            f"{failed_count} failed plan(s) were excluded from the manuscript."
        )
        with open(
            os.path.join(base_dir, "plotting_results.json"), "w", encoding="utf-8"
        ) as f:
            json.dump(plot_results, f, indent=4, ensure_ascii=False)
        figures_info.extend(ready_results)

    with open(os.path.join(figures_dir, "info.json"), "w", encoding="utf-8") as f:
        json.dump(figures_info, f, indent=4, ensure_ascii=False)

    # =========================================================================
    # PHASE 3 & 4: AsciiDoc authoring, review, and manuscript QA
    # =========================================================================
    return await _run_asciidoc_authoring_and_qa(
        base_dir=base_dir,
        manuscript_work_dir=manuscript_work_dir,
        outline=outline,
        citation_map=citation_map,
        proposal_text=proposal_text,
        notes_text=notes_text,
        guidelines_text=guidelines_text,
        figures_info=figures_info,
        user_figures_info=user_figures_info,
        target_audience=target_audience,
        author_voice=author_voice,
        visual_density=visual_density,
        research_cutoff=research_cutoff,
        strict_asciidoc=strict_asciidoc,
        max_reflections=max_reflections,
        model_tier=model_tier,
        reflection_model_tier=reflection_model_tier,
        source_input_type=source_input_type,
        slide_source_manifest=slide_source_manifest,
        slide_source_context=slide_source_context,
        codebase_source_manifest=codebase_source_manifest,
        codebase_source_context=codebase_source_context,
        paper_source_manifest=paper_source_manifest,
        paper_source_context=paper_source_context,
        phase_fn=phase_fn,
        log_fn=log_fn,
        agent_fn=agent_fn,
        parallel_fn=parallel_fn,
        pipeline_fn=pipeline_fn,
    )


def run_book_orchestra_sync(workflow_args: dict) -> dict:
    """
    Synchronous bridge that executes `run_book_orchestra_workflow(...)` using
    `utils.agent_runtime_utils` so CLI and Streamlit run the exact same core
    orchestration engine as Antigravity native `run_workflow`.
    """
    import asyncio
    from utils.agent_runtime_utils import (
        call_agent_with_text_prompt,
        generate_image_with_agent,
    )

    def _phase(name: str):
        print(f"\n=== Phase: {name} ===")

    def _log(*items):
        print(" ".join(str(x) for x in items))

    async def _agent(
        prompt: str,
        schema: dict | None = None,
        role: str = "Agent",
        type_name: str = "self",
        workspace: str = "inherit",
        model: str | None = None,
    ):
        if type_name == "image-generator":
            return generate_image_with_agent(
                model_name=model or "image-generator",
                prompt=prompt,
            )
        gen_cfg: dict = {}
        if schema and schema.get("type") == "object":
            gen_cfg["response_schema"] = schema
        if type_name == "research":
            gen_cfg["tools"] = [{"google_search": {}}]

        parse_fn = (
            None
            if (schema and schema.get("type") == "string")
            else (lambda x: x)
        )
        res = await asyncio.to_thread(
            call_agent_with_text_prompt,
            prompt=prompt,
            model_name=model or "inherit",
            result_parsing_func=parse_fn,
            generation_configs=gen_cfg,
            check_parsed_response_not_none=False,
        )
        return res.get("raw_response", "")

    async def _parallel(items, fn):
        async def _eval(item):
            out = fn(item)
            if asyncio.iscoroutine(out):
                return await out
            return out

        return await asyncio.gather(*(_eval(it) for it in items))

    async def _pipeline(items, fn):
        outputs = []
        for item in items:
            out = fn(item)
            if asyncio.iscoroutine(out):
                out = await out
            outputs.append(out)
        return outputs

    return asyncio.run(
        run_book_orchestra_workflow(
            workflow_args=workflow_args,
            phase_fn=_phase,
            log_fn=_log,
            agent_fn=_agent,
            parallel_fn=_parallel,
            pipeline_fn=_pipeline,
        )
    )
