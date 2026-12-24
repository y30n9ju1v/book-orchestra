# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0

"""Grounded research-paper ingestion for background-book authoring."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from utils.paper_analysis import extract_scholarly_elements

from utils.path_security import (
    detect_media_format,
    is_within_directory,
    resolve_path,
    safe_replace_managed_dir,
    sanitize_slug,
)

try:
    import pymupdf  # type: ignore
except ImportError:  # pragma: no cover - fallback is covered instead
    pymupdf = None  # type: ignore

try:
    from pypdf import PdfReader  # type: ignore
except ImportError:  # pragma: no cover - optional fallback
    PdfReader = None  # type: ignore


_MAX_PAPER_BYTES = 100 * 1024 * 1024
_MAX_PAGE_TEXT_CHARS = 40_000
_MAX_NOTES_TEXT_CHARS = 600_000
_SECTION_RE = re.compile(
    r"^(?:(?:\d+(?:\.\d+)*)|(?:[IVXLC]+))\.?\s+[A-Z][^.!?]{1,100}$",
    re.IGNORECASE,
)
_KNOWN_SECTION_RE = re.compile(
    r"^(abstract|introduction|background|preliminaries|related work|method|methods|"
    r"methodology|approach|model|experiments?|evaluation|results?|discussion|"
    r"limitations?|conclusion|conclusions|references|bibliography|appendix)\s*$",
    re.IGNORECASE,
)
_EQUATION_NUMBER_RE = re.compile(r"(?:^|\s)\((\d{1,3})\)\s*$")
_CAPTION_RE = re.compile(r"^(fig(?:ure)?\.?|table)\s*([A-Z0-9]+)[.:]\s*(.+)$", re.IGNORECASE)
_ARXIV_RE = re.compile(r"(?:arXiv\s*:?\s*)(\d{4}\.\d{4,5})(?:v\d+)?", re.IGNORECASE)
_DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", re.IGNORECASE)
_ACRONYM_RE = re.compile(r"\b[A-Z][A-Z0-9-]{1,11}\b")
_ACRONYM_STOPWORDS = {
    "A", "AN", "AND", "ARE", "AS", "AT", "BY", "FOR", "FROM", "IN", "IS",
    "IT", "OF", "ON", "OR", "THE", "TO", "US", "USING", "VIA", "WE", "WITH",
    "FIG", "FIGURE", "TABLE", "APPENDIX", "ABSTRACT", "INTRODUCTION", "REFERENCES",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _extract_pdf_pages(path: Path) -> list[str]:
    if pymupdf is not None:
        try:
            document = pymupdf.open(path)
            return [page.get_text("text") or "" for page in document]
        except Exception:
            pass
    if PdfReader is not None:
        try:
            reader = PdfReader(str(path))
            return [page.extract_text() or "" for page in reader.pages]
        except Exception:
            pass
    raise ValueError(
        "Could not extract paper text. Install PyMuPDF or pypdf, or provide a text-readable PDF."
    )


def _clean_page_text(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\x00", "")
    text = re.sub(r"-\n(?=[a-z])", "", text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def _looks_like_section(line: str) -> bool:
    if len(line) > 120 or len(line.split()) > 14:
        return False
    return bool(_KNOWN_SECTION_RE.fullmatch(line) or _SECTION_RE.fullmatch(line))


def _extract_structure(pages: list[str]) -> tuple[list[dict], list[dict], list[dict]]:
    sections: list[dict] = []
    equations: list[dict] = []
    captions: list[dict] = []
    for page_number, page_text in enumerate(pages, start=1):
        lines = page_text.splitlines()
        for line_number, line in enumerate(lines, start=1):
            compact = line.strip()
            if not compact:
                continue
            locator = f"p. {page_number}, line {line_number}"
            if _looks_like_section(compact):
                sections.append({"title": compact, "page": page_number, "source_locator": locator})
            equation_match = _EQUATION_NUMBER_RE.search(compact)
            equation_text = compact
            if equation_match and not any(
                token in compact for token in ("=", "∑", "∫", "→", "||")
            ):
                previous = lines[line_number - 2].strip() if line_number > 1 else ""
                if any(token in previous for token in ("=", "∑", "∫", "→", "||")):
                    equation_text = f"{previous} {compact}"
            if equation_match and any(
                token in equation_text for token in ("=", "∑", "∫", "→", "||")
            ):
                equations.append(
                    {
                        "equation_number": equation_match.group(1),
                        "page": page_number,
                        "source_locator": locator,
                        "text_excerpt": equation_text[:500],
                    }
                )
            caption_match = _CAPTION_RE.match(compact)
            if caption_match:
                captions.append(
                    {
                        "kind": caption_match.group(1).lower().rstrip("."),
                        "label": caption_match.group(2),
                        "page": page_number,
                        "source_locator": locator,
                        "caption": caption_match.group(3)[:1000],
                    }
                )
    return sections[:300], equations[:300], captions[:300]


def _infer_title(first_page: str, fallback: str) -> str:
    candidates = []
    for line in first_page.splitlines()[:30]:
        line = line.strip()
        if not line or len(line) < 8 or len(line) > 220:
            continue
        if _KNOWN_SECTION_RE.fullmatch(line) or re.search(r"arXiv|doi:|copyright", line, re.I):
            continue
        score = len(line)
        if line.endswith(('.', ',', ';')):
            score -= 40
        candidates.append((score, line))
    return max(candidates, default=(0, fallback))[1]


def _extract_abstract(pages: list[str]) -> str:
    joined = "\n".join(pages[:2])
    match = re.search(
        r"(?is)(?:^|\n)abstract\s*[—–:-]?\s*(.+?)(?=\n(?:1\.?\s+)?introduction\b)",
        joined,
    )
    return re.sub(r"\s+", " ", match.group(1)).strip()[:8000] if match else ""


def _candidate_terms(text: str) -> list[str]:
    counts = Counter(
        token for token in _ACRONYM_RE.findall(text) if token not in _ACRONYM_STOPWORDS
    )
    return [term for term, _ in counts.most_common(20)]


def _build_prerequisite_graph(title: str, terms: list[str], has_equations: bool) -> dict:
    nodes = [
        {"id": "domain-foundations", "label": "Domain foundations", "kind": "foundation"},
        {"id": "prior-work", "label": "Prior-work lineage", "kind": "literature"},
        {"id": "paper-method", "label": "Target paper method", "kind": "method"},
        {"id": "experimental-literacy", "label": "Experimental and metric literacy", "kind": "evaluation"},
        {"id": "target-paper", "label": title, "kind": "capstone"},
    ]
    if has_equations:
        nodes.insert(
            1,
            {"id": "math-and-notation", "label": "Mathematical notation and derivations", "kind": "foundation"},
        )
    edges = [
        {"from": "domain-foundations", "to": "prior-work", "relation": "precedes"},
        {"from": "prior-work", "to": "paper-method", "relation": "motivates"},
        {"from": "paper-method", "to": "experimental-literacy", "relation": "evaluated-by"},
        {"from": "experimental-literacy", "to": "target-paper", "relation": "supports-critical-reading"},
        {"from": "paper-method", "to": "target-paper", "relation": "supports-reconstruction"},
    ]
    if has_equations:
        edges.append({"from": "math-and-notation", "to": "paper-method", "relation": "prerequisite"})
    return {
        "schema_version": 1,
        "status": "seed-requires-author-review",
        "nodes": nodes,
        "edges": edges,
        "candidate_terms_to_resolve": terms,
    }


def _load_figure_license_manifest(path_value: str | os.PathLike | None) -> tuple[dict, list[dict]]:
    if not path_value:
        return {}, []
    path = resolve_path(path_value)
    if not path.is_file():
        raise ValueError("Paper figure license manifest does not exist.")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid paper figure license manifest: {exc}") from exc
    if isinstance(raw, list):
        manifest = {"schema_version": 1, "figures": raw}
    elif isinstance(raw, dict):
        manifest = raw
    else:
        raise ValueError("Paper figure license manifest must be a JSON object or list.")
    entries = manifest.get("figures", [])
    if not isinstance(entries, list):
        raise ValueError("Paper figure license manifest 'figures' must be a list.")
    return manifest, [entry for entry in entries if isinstance(entry, dict)]


def _extract_approved_figures(
    source_path: Path,
    figures_dir: Path,
    entries: list[dict],
) -> list[dict]:
    approved = [entry for entry in entries if entry.get("approved_for_reuse") is True]
    if not approved:
        return []
    if pymupdf is None:
        raise ValueError("PyMuPDF is required to extract approved paper figures.")
    document = pymupdf.open(source_path)
    output = []
    for entry in approved:
        license_name = str(entry.get("license") or "").strip()
        attribution = str(entry.get("attribution") or "").strip()
        if not license_name or not attribution or entry.get("redistribution_confirmed") is not True:
            raise ValueError(
                "Every approved paper figure needs license, attribution, and "
                "redistribution_confirmed=true."
            )
        page_number = int(entry.get("page", 0))
        image_index = int(entry.get("image_index", 0))
        if not 1 <= page_number <= len(document) or image_index < 1:
            raise ValueError("Approved paper figure has an invalid page or image_index.")
        images = document[page_number - 1].get_images(full=True)
        if image_index > len(images):
            raise ValueError(
                f"Page {page_number} contains fewer than {image_index} extractable images."
            )
        extracted = document.extract_image(images[image_index - 1][0])
        image_bytes = extracted.get("image", b"")
        extension = detect_media_format(image_bytes)
        if extension not in {".png", ".jpg"}:
            raise ValueError("Approved source figure must decode to PNG or JPEG.")
        label = sanitize_slug(str(entry.get("figure_label") or f"p{page_number}_i{image_index}"))
        filename = f"paper_{label}{extension}"
        (figures_dir / filename).write_bytes(image_bytes)
        output.append(
            {
                "name": filename,
                "title": str(entry.get("title") or f"Source figure {label}"),
                "caption": str(entry.get("caption") or entry.get("title") or label),
                "source_page": page_number,
                "source_image_index": image_index,
                "license": license_name,
                "attribution": attribution,
                "approved_for_reuse": True,
                "generated_by": "paper_ingestion_licensed_source",
                "status": "ready",
            }
        )
    return output


def _build_proposal(
    source_name: str,
    title: str,
    target_audience: str,
    book_style: str,
    author_voice: str,
) -> str:
    return f"""# Book Proposal: Background Reader for {title}

## Source and purpose

Build a self-contained background book that prepares the reader to read, reconstruct,
implement, and critically evaluate **{title}**. The target paper is `{source_name}`.
This is not a paper summary and must not replace reading the original paper. The target
paper is the capstone: prerequisite chapters should make its notation, assumptions,
method, and experiments independently intelligible.

## Audience

{target_audience}

## Editorial style and voice

- Style: {book_style}
- Voice: {author_voice}
- Progress from intuition and small worked examples to derivation, implementation,
  failure diagnosis, and finally the paper's own formulation.

## Required reader journey

1. A paper-reading map: claims, contributions, assumptions, and a recommended reading order.
2. Domain foundations needed by this paper, excluding unrelated textbook breadth.
3. Mathematical notation and derivations with symbol and shape tables.
4. Prior-work lineage explaining why the target method was needed.
5. A clean-room reconstruction of the method using original educational diagrams.
6. A minimal implementation or executable pseudocode with invariants and tests.
7. An experiment-reading chapter covering datasets, metrics, baselines, ablations,
   uncertainty, and whether the evidence supports each claim.
8. A capstone guided rereading keyed to source page/section/equation locators.
9. Chapter exercises and a separated answer/rubric appendix.

## Grounding and copyright contract

- Paraphrase explanations; do not reproduce long passages from the target paper.
- Do not reuse source figures unless a human has verified a compatible license.
- Create original teaching diagrams and clearly distinguish them from paper figures.
- Preserve page/section/equation locators for paper-specific claims.
- Treat inferred prerequisites as hypotheses to verify against authoritative sources.
- Separate the paper authors' claims, independently verified facts, and this book's
  pedagogical interpretation.
"""


def _build_notes(
    source_name: str,
    title: str,
    pages: list[str],
    abstract: str,
    sections: list[dict],
    equations: list[dict],
    captions: list[dict],
    identifiers: dict,
) -> tuple[str, bool]:
    lines = [
        "# Target Paper Technical Notes",
        "",
        f"- Source: `{source_name}`",
        f"- Inferred title: {title}",
        f"- Page count: {len(pages)}",
        f"- DOI: {identifiers.get('doi') or 'not detected'}",
        f"- arXiv ID: {identifiers.get('arxiv_id') or 'not detected'}",
        "- Source figures: catalogued by caption only; not copied for reuse",
        "",
        "## Abstract extracted from the source",
        "",
        abstract or "No reliably delimited abstract was detected; consult the preserved PDF.",
        "",
        "## Structural locator map",
        "",
    ]
    lines.extend(
        f"- {item['source_locator']}: {item['title']}" for item in sections
    )
    if not sections:
        lines.append("- No reliable headings detected; use the page-delimited text below.")
    lines.extend(["", "## Equation locator map", ""])
    lines.extend(
        f"- Equation ({item['equation_number']}), {item['source_locator']}: "
        f"`{item['text_excerpt']}`"
        for item in equations
    )
    if not equations:
        lines.append("- No numbered equations were reliably detected from PDF text extraction.")
    lines.extend(["", "## Figure and table caption map", ""])
    lines.extend(
        f"- {item['kind'].title()} {item['label']}, {item['source_locator']}: {item['caption']}"
        for item in captions
    )
    if not captions:
        lines.append("- No captions were reliably detected from PDF text extraction.")
    lines.extend(["", "## Page-delimited extracted text", ""])
    consumed = 0
    truncated = False
    for page_number, text in enumerate(pages, start=1):
        if consumed >= _MAX_NOTES_TEXT_CHARS:
            truncated = True
            break
        remaining = _MAX_NOTES_TEXT_CHARS - consumed
        excerpt = text[: min(_MAX_PAGE_TEXT_CHARS, remaining)]
        page_was_truncated = len(text) > len(excerpt)
        lines.extend(
            [
                f"### Source page {page_number}",
                "",
                excerpt,
                "",
                "_[Page text truncated by ingestion safety limit.]_" if page_was_truncated else "",
                "",
            ]
        )
        consumed += len(excerpt)
        truncated = truncated or page_was_truncated
    if consumed < sum(len(page) for page in pages):
        truncated = True
    if truncated:
        lines.extend(
            [
                "## Extraction limit notice",
                "",
                "The prompt-facing text was truncated for safety. The preserved source PDF remains the authority.",
            ]
        )
    return "\n".join(lines).rstrip() + "\n", truncated


def prepare_paper_materials(
    paper_file: str | os.PathLike,
    output_dir: str | os.PathLike,
    *,
    target_audience: str = "Researchers and engineers new to the paper's topic",
    book_style: str = "Prerequisite-first paper reading guide with derivations and exercises",
    author_voice: str = "Warm, precise, skeptical, and explicit about assumptions",
    title: str | None = None,
    paper_identifier: str | None = None,
    figure_license_manifest: str | os.PathLike | None = None,
) -> dict:
    """Convert a text-readable research PDF into grounded BookOrchestra materials."""
    source_path = resolve_path(paper_file)
    materials_dir = resolve_path(output_dir)
    if not source_path.is_file() or source_path.suffix.lower() != ".pdf":
        raise ValueError("Paper source must be an existing .pdf file.")
    if source_path.stat().st_size > _MAX_PAPER_BYTES:
        raise ValueError("Paper source exceeds the 100 MiB safety limit.")
    with open(source_path, "rb") as stream:
        if detect_media_format(stream.read(16)) != ".pdf":
            raise ValueError("Paper source does not contain a valid PDF header.")
    if is_within_directory(source_path, materials_dir):
        raise ValueError("Paper source must be outside the generated raw-materials directory.")

    raw_pages = _extract_pdf_pages(source_path)
    pages = [_clean_page_text(page) for page in raw_pages]
    if not pages or sum(len(page) for page in pages) < 200:
        raise ValueError("Paper PDF contains too little extractable text; OCR may be required.")
    inferred_title = title or _infer_title(pages[0], source_path.stem)
    abstract = _extract_abstract(pages)
    sections, equations, captions = _extract_structure(pages)
    scholarly = extract_scholarly_elements(pages, sections, equations)
    full_text = "\n".join(pages)
    front_text = "\n".join(pages[:2])
    all_dois = list(
        dict.fromkeys(match.rstrip(".,;)") for match in _DOI_RE.findall(full_text))
    )
    all_arxiv_ids = list(dict.fromkeys(_ARXIV_RE.findall(full_text)))
    doi_match = _DOI_RE.search(front_text) or _DOI_RE.search(full_text)
    arxiv_match = _ARXIV_RE.search(front_text) or _ARXIV_RE.search(full_text)
    identifiers = {
        "doi": doi_match.group(1).rstrip(".,;)") if doi_match else None,
        "arxiv_id": arxiv_match.group(1) if arxiv_match else None,
        "all_dois": all_dois[:100],
        "all_arxiv_ids": all_arxiv_ids[:100],
    }
    if paper_identifier:
        identifiers["requested_paper_id"] = str(paper_identifier).strip()
    terms = _candidate_terms(f"{inferred_title}\n{abstract}\n{full_text[:100_000]}")
    graph = _build_prerequisite_graph(inferred_title, terms, bool(equations))
    notes, extraction_truncated = _build_notes(
        source_path.name,
        inferred_title,
        pages,
        abstract,
        sections,
        equations,
        captions,
        identifiers,
    )

    materials_dir.parent.mkdir(parents=True, exist_ok=True)
    staging_dir = Path(
        tempfile.mkdtemp(prefix=".paper_materials_", dir=str(materials_dir.parent))
    )
    try:
        source_dir = staging_dir / "source_paper"
        figures_dir = staging_dir / "figures"
        source_dir.mkdir(parents=True, exist_ok=True)
        figures_dir.mkdir(parents=True, exist_ok=True)
        license_manifest, license_entries = _load_figure_license_manifest(
            figure_license_manifest
        )
        approved_figures = _extract_approved_figures(
            source_path, figures_dir, license_entries
        )
        safe_source_name = f"{sanitize_slug(source_path.stem, default='target_paper')}.pdf"
        shutil.copy2(source_path, source_dir / safe_source_name)
        page_records = [
            {
                "page": page_number,
                "source_locator": f"p. {page_number}",
                "char_count": len(text),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "excerpt": text[:500],
            }
            for page_number, text in enumerate(pages, start=1)
        ]
        manifest = {
            "schema_version": 1,
            "source_file": source_path.name,
            "preserved_source": f"source_paper/{safe_source_name}",
            "source_type": "research-paper-pdf",
            "source_sha256": _sha256(source_path),
            "title": inferred_title,
            "identifiers": identifiers,
            "page_count": len(pages),
            "extraction_truncated": extraction_truncated,
            "copyright_policy": (
                "only figures explicitly approved by the supplied license manifest are reused"
                if approved_figures
                else "captions catalogued; source figures not copied for reuse"
            ),
            "sections": sections,
            "equations": equations,
            "figure_and_table_captions": captions,
            "scholarly_blocks": scholarly["scholarly_blocks"],
            "algorithms": scholarly["algorithms"],
            "references": scholarly["references"],
            "claims": scholarly["claims"],
            "assumptions": scholarly["assumptions"],
            "approved_source_figures": approved_figures,
            "pages": page_records,
        }
        (staging_dir / "book_proposal.md").write_text(
            _build_proposal(
                source_path.name,
                inferred_title,
                target_audience,
                book_style,
                author_voice,
            ),
            encoding="utf-8",
        )
        (staging_dir / "technical_notes.md").write_text(notes, encoding="utf-8")
        (staging_dir / "paper_source_manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (staging_dir / "prerequisite_graph_seed.json").write_text(
            json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (staging_dir / "claims_and_assumptions.json").write_text(
            json.dumps(
                {"claims": scholarly["claims"], "assumptions": scholarly["assumptions"]},
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (staging_dir / "equation_prerequisites.json").write_text(
            json.dumps(scholarly["equation_prerequisites"], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (staging_dir / "prior_work_lineage_seed.json").write_text(
            json.dumps(scholarly["prior_work_lineage"], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (staging_dir / "experiment_map.json").write_text(
            json.dumps(scholarly["experiment_map"], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        if license_manifest:
            (staging_dir / "paper_figure_license_manifest.json").write_text(
                json.dumps(license_manifest, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        (figures_dir / "info.json").write_text(
            json.dumps(approved_figures, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        safe_replace_managed_dir(staging_dir, materials_dir, role="paper_materials")
    finally:
        shutil.rmtree(staging_dir, ignore_errors=True)

    return {
        "raw_materials_dir": str(materials_dir),
        "proposal_path": str(materials_dir / "book_proposal.md"),
        "technical_notes_path": str(materials_dir / "technical_notes.md"),
        "manifest_path": str(materials_dir / "paper_source_manifest.json"),
        "prerequisite_graph_path": str(materials_dir / "prerequisite_graph_seed.json"),
        "claims_path": str(materials_dir / "claims_and_assumptions.json"),
        "equation_prerequisites_path": str(materials_dir / "equation_prerequisites.json"),
        "prior_work_lineage_path": str(materials_dir / "prior_work_lineage_seed.json"),
        "experiment_map_path": str(materials_dir / "experiment_map.json"),
        "title": inferred_title,
        "page_count": len(pages),
        "section_count": len(sections),
        "equation_count": len(equations),
        "caption_count": len(captions),
        "scholarly_block_count": len(scholarly["scholarly_blocks"]),
        "algorithm_count": len(scholarly["algorithms"]),
        "reference_count": len(scholarly["references"]),
        "claim_count": len(scholarly["claims"]),
        "assumption_count": len(scholarly["assumptions"]),
        "approved_figure_count": len(approved_figures),
    }
