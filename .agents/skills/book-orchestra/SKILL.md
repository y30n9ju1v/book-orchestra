---
name: book-orchestra
description: Orchestrate multi-agent IT and engineering book authoring, diagram generation, and 3-persona editorial review natively inside Antigravity using run_workflow without external model-provider API keys.
---

# BookOrchestra — Antigravity Native Technical Book Publishing Skill

Use this skill whenever the user asks to plan, research, write, illustrate, review, or typeset an **IT, Software Engineering, Systems, or AI Engineering Book** in this workspace.

## Zero External API Keys Required
BookOrchestra runs natively on Antigravity's built-in **`run_workflow`** engine via `workflows/book_orchestra_workflow.py`. Do **NOT** ask the user for a `GEMINI_API_KEY`, `VERTEX_AI_PROJECT`, `OPENAI_API_KEY`, or `SEMANTIC_SCHOLAR_API_KEY`.

## How to Run BookOrchestra via `run_workflow`

Call the `run_workflow` tool with `ScriptPath` pointing to `workflows/book_orchestra_workflow.py` in the current workspace and `Args` configured for the target book materials and publisher template:

```json
{
  "ScriptPath": "workflows/book_orchestra_workflow.py",
  "Description": "Run BookOrchestra multi-agent technical book publishing pipeline",
  "Args": {
    "raw_materials_dir": "examples/distributed_llm_systems_book/raw_materials",
    "latex_template_dir": "templates/oreilly_style_book",
    "output_dir": "./book_output_agy",
    "proposal_filename": "book_proposal.md",
    "technical_notes_filename": "technical_notes.md",
    "target_audience": "Senior Software & Systems Engineers",
    "book_style": "Practical Architecture & Production Engineering",
    "author_voice": "Warm, exploratory, reader-facing, and rich in concrete examples",
    "use_plotting": true,
    "visual_density": "high",
    "max_reflections": 2
  }
}
```

For lecture material, pass `"slides_file": "path/to/lecture.pptx"` (or a slide PDF) instead of preparing Markdown manually. BookOrchestra extracts visible text, speaker notes, tables/chart caches, and reusable images into managed raw materials, preserves the original deck and a SHA-256 source manifest, and applies a friendly explanatory-book contract.

For an existing software project, pass `"codebase_dir": "path/to/local/repository"`. BookOrchestra statically inventories supported source, documentation, configuration, and tests; excludes VCS metadata, dependencies, build outputs, binary/secret files, and symlinks; redacts secret-like literals; and creates `codebase_source_manifest.json`, a sanitized selected-source snapshot, and a path/symbol-grounded explanation contract. Never execute code during ingestion. Clone remote repositories separately, review their license, and then pass the local directory; do not ask for repository credentials.

## Recommended Model & Agent Tier Routing
- **Coordinator / Parent Chat**: **Gemini 4 Neon** (Medium effort) — best suited for deep analysis, complex coding, and multi-agent workflow orchestration.
- **Role-based tiers (`Args` defaults)**:
  - `writer_model_name: "inherit"` (Blueprint, Preface/Ch1, Full Book Authoring — runs on Gemini 4 Neon)
  - `reflection_model_name: "pro"` (3-Persona Editorial Review Board, Meta-Review, Revision, Typesetting QA)
  - `plotting_model_name: "flash"` (Matplotlib chart generation & Visual QA critic loop — fast/efficient Hydrogen/Flash tier)
  - Parallel Reference Discovery (`type_name="research"`) automatically uses `"flash"` when `writer_model_name` is `"inherit"`.

## Available Publisher Templates (`templates/`)
Every template provides both `template.adoc` (default AsciiDoc book template) and `template.tex` (legacy LaTeX):
- `templates/oreilly_style_book`: O'Reilly-style hands-on architecture and production engineering guide (`[TIP]`, `[NOTE]`, `[WARNING]`, `.Chapter Learning Objectives`, `.Active Output & Ultralearning Check`, `[source,...]`).
- `templates/manning_in_action_book`: Manning "In Action" project-driven progressive build template.
- `templates/systems_handbook`: Addison-Wesley / DDIA / Google SRE style deep systems engineering handbook.

## Ultralearning & Active Output Contract
Every BookOrchestra book pairs explanation with learn-by-doing practice inspired by *Ultralearning*:
- **Metalearning**: Preface includes a chapter-by-chapter map distinguishing concepts to understand, references to look up, and core procedures to build by hand.
- **Directness, Drill, Feedback, Retrieval & Experimentation**: Each chapter includes 1–2 `.Active Output & Ultralearning Check` sidebars (`**** ... ****` in AsciiDoc, `outputbox` in legacy LaTeX) combining a hands-on `TODO` mini-mission (with automated `assert`/visual feedback), a focused Bug-Hunt drill on the chapter's #1 bottleneck, a Predict/Closed-Book Retrieval prompt, and an open-ended variation experiment backed by concise self-check answers or an Appendix answer key.

## Generated Outputs in `output_dir`
### Default Mode (`output_format: "asciidoc"`)
AsciiDoc itself is human-readable plain text and a single source of truth, so no separate `final_book.md` export is needed:
- `final_book.adoc`: Full canonical AsciiDoc book manuscript (with `figures/` in `output_dir`)
- `final_book.html`: Standalone HTML5 book compiled via `asciidoctor` (with TOC, syntax highlighting, and MathJax STEM math)
- `final_book.pdf`: Typeset PDF book rendered via the bundled `tools/asciidoc-typst` submodule pipeline (`AsciiDoc → SafeDocument v4 → Typst → PDF` when an adapter CLI is configured via `BOOK_ORCHESTRA_ASCIIDOC_TYPST_CMD` / `asciidoc-typst`), falling back to `asciidoctor-pdf`
- `asciidoc_writeup/chapters/ch01_*.adoc`, `ch02_*.adoc`, ...: Modular per-chapter AsciiDoc files
- `build_manifest.json`: Build metadata recording `output_format: "asciidoc"`, `render_mode`, `final_book_adoc`, `final_book_html`, `delivered_pdf`, and `markdown_exported: false`
- `book_continuity_ledger.json`, `outline.json`, `content_refinement_workdir/peer_reviews/`: Continuity ledger, blueprint, and 3-Persona Editorial Review Board JSON assessments

### Legacy Mode (`output_format: "latex"`)
- `final_book.tex`, `final_book.pdf` (or `preview_book.pdf`), `final_book.md`, `latex_writeup/chapters/ch01_*.tex`
