# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.

"""Scholarly structure analysis, arXiv retrieval, and paper-book quality gates."""

from __future__ import annotations

import os
import re
import urllib.parse
import urllib.request
from pathlib import Path


_ARXIV_ID_RE = re.compile(r"^(?:arxiv\s*:\s*)?(\d{4}\.\d{4,5})(?:v\d+)?$", re.I)
_ALLOWED_ARXIV_HOSTS = {"arxiv.org", "export.arxiv.org"}
_MAX_DOWNLOAD_BYTES = 100 * 1024 * 1024
_SCHOLARLY_BLOCK_RE = re.compile(
    r"^(definition|theorem|lemma|proposition|corollary|remark)\s*([A-Z0-9.]*)[.:]?\s*(.*)$",
    re.I,
)
_ALGORITHM_RE = re.compile(
    r"^(algorithm|procedure|pseudocode)\s*([A-Z0-9.]*)[.:]?\s*(.*)$", re.I
)
_REFERENCE_RE = re.compile(r"^(?:\[(\d+)\]|(\d+)\.)\s+(.+)$")
_CLAIM_RE = re.compile(
    r"\b(we (?:show|demonstrate|prove|find|achieve|outperform|introduce|propose)|"
    r"results? (?:show|demonstrate|indicate)|our method|significantly|state[- ]of[- ]the[- ]art)\b",
    re.I,
)
_ASSUMPTION_RE = re.compile(
    r"\b(we assume|assuming|assumption|under the condition|given that|subject to|"
    r"provided that|independent(?:ly)?|i\.i\.d\.|stationary|bounded)\b",
    re.I,
)
_METRIC_RE = re.compile(
    r"\b(accuracy|precision|recall|f1|auc|ap|map|iou|miou|psnr|ssim|lpips|"
    r"bleu|rouge|perplexity|latency|throughput|memory|flops|error|rmse|mae)\b",
    re.I,
)
_SYMBOL_RE = re.compile(r"(?<![A-Za-z])(?:[A-Za-z]|\\[A-Za-z]+)(?:_[A-Za-z0-9{}]+)?")


class _SafeArxivRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname not in _ALLOWED_ARXIV_HOSTS:
            raise ValueError("arXiv download redirected to an untrusted host.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def normalize_arxiv_id(paper_id: str) -> str:
    """Return a strict modern arXiv identifier or reject the input."""
    match = _ARXIV_ID_RE.fullmatch(str(paper_id or "").strip())
    if not match:
        raise ValueError("paper_id must look like 'arXiv:2309.06180'.")
    return match.group(1)


def download_arxiv_pdf(paper_id: str, destination: str | os.PathLike) -> Path:
    """Download a strictly validated arXiv PDF with redirect and size guards."""
    normalized = normalize_arxiv_id(paper_id)
    destination_path = Path(destination).expanduser().resolve()
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    partial_path = destination_path.with_name(destination_path.name + ".part")
    partial_path.unlink(missing_ok=True)
    request = urllib.request.Request(
        f"https://arxiv.org/pdf/{normalized}",
        headers={"User-Agent": "BookOrchestra/0.2 paper-ingestion"},
    )
    opener = urllib.request.build_opener(_SafeArxivRedirectHandler())
    total = 0
    first = b""
    try:
        with opener.open(request, timeout=30) as response, open(partial_path, "wb") as out:
            final = urllib.parse.urlparse(response.geturl())
            if final.scheme != "https" or final.hostname not in _ALLOWED_ARXIV_HOSTS:
                raise ValueError("arXiv response came from an untrusted host.")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                if not first:
                    first = chunk[:16]
                total += len(chunk)
                if total > _MAX_DOWNLOAD_BYTES:
                    raise ValueError("Downloaded arXiv PDF exceeds the 100 MiB safety limit.")
                out.write(chunk)
        if not first.startswith(b"%PDF-"):
            raise ValueError("arXiv response was not a PDF.")
        os.replace(partial_path, destination_path)
    except Exception:
        partial_path.unlink(missing_ok=True)
        raise
    return destination_path


def _line_records(pages: list[str]) -> list[dict]:
    records = []
    for page_number, page in enumerate(pages, start=1):
        for line_number, line in enumerate(page.splitlines(), start=1):
            compact = re.sub(r"\s+", " ", line).strip()
            if compact:
                records.append(
                    {
                        "text": compact,
                        "page": page_number,
                        "line": line_number,
                        "source_locator": f"p. {page_number}, line {line_number}",
                    }
                )
    return records


def _equation_prerequisites(equations: list[dict], sections: list[dict]) -> list[dict]:
    mappings = []
    for equation in equations:
        text = str(equation.get("text_excerpt", ""))
        symbols = sorted(set(_SYMBOL_RE.findall(text)))[:30]
        concepts = []
        lower = text.lower()
        for token, concept in (
            ("softmax", "softmax and normalized exponentials"),
            ("log", "logarithms and log-likelihood"),
            ("exp", "exponential functions"),
            ("∑", "finite summation"),
            ("\\sum", "finite summation"),
            ("∫", "integration"),
            ("\\int", "integration"),
            ("||", "vector norms"),
            ("^t", "matrix transpose and matrix multiplication"),
            ("argmin", "optimization and argmin"),
            ("argmax", "optimization and argmax"),
            ("p(", "probability distributions"),
        ):
            if token in lower and concept not in concepts:
                concepts.append(concept)
        page = int(equation.get("page", 0) or 0)
        preceding = [item for item in sections if int(item.get("page", 0) or 0) <= page]
        section = preceding[-1].get("title") if preceding else None
        mappings.append(
            {
                "equation_number": equation.get("equation_number"),
                "source_locator": equation.get("source_locator"),
                "section_context": section,
                "symbols_to_define": symbols,
                "candidate_prerequisites": concepts or ["algebra and notation used by the equation"],
                "status": "seed-requires-author-verification",
            }
        )
    return mappings


def extract_scholarly_elements(
    pages: list[str], sections: list[dict], equations: list[dict]
) -> dict:
    """Extract locator-preserving scholarly blocks and structured authoring seeds."""
    records = _line_records(pages)
    blocks, algorithms, references, claims, assumptions = [], [], [], [], []
    in_references = False
    for record in records:
        text = record["text"]
        if re.fullmatch(r"references|bibliography", text, re.I):
            in_references = True
            continue
        block_match = _SCHOLARLY_BLOCK_RE.match(text)
        if block_match:
            blocks.append(
                {
                    "kind": block_match.group(1).lower(),
                    "label": block_match.group(2) or None,
                    "title_or_excerpt": block_match.group(3)[:1000],
                    "source_locator": record["source_locator"],
                }
            )
        algorithm_match = _ALGORITHM_RE.match(text)
        if algorithm_match:
            algorithms.append(
                {
                    "label": algorithm_match.group(2) or None,
                    "title_or_excerpt": algorithm_match.group(3)[:1000],
                    "source_locator": record["source_locator"],
                }
            )
        if in_references:
            reference_match = _REFERENCE_RE.match(text)
            if reference_match:
                references.append(
                    {
                        "reference_number": reference_match.group(1) or reference_match.group(2),
                        "text": reference_match.group(3)[:2000],
                        "source_locator": record["source_locator"],
                    }
                )
        if _CLAIM_RE.search(text):
            claims.append(
                {
                    "text": text[:1500],
                    "source_locator": record["source_locator"],
                    "status": "author-claim-needs-evidence-map",
                }
            )
        if _ASSUMPTION_RE.search(text):
            assumptions.append(
                {
                    "text": text[:1500],
                    "source_locator": record["source_locator"],
                    "status": "assumption-needs-boundary-test",
                }
            )

    experiment_sections = [
        item
        for item in sections
        if re.search(r"experiment|evaluation|result|ablation", str(item.get("title", "")), re.I)
    ]
    experiment_pages = {int(item.get("page", 0) or 0) for item in experiment_sections}
    experiment_records = [record for record in records if record["page"] in experiment_pages]
    metrics = sorted(
        {match.group(1).lower() for record in experiment_records for match in _METRIC_RE.finditer(record["text"])}
    )
    paper_experiments = [
        {
            "section": item.get("title"),
            "source_locator": item.get("source_locator"),
            "detected_metrics": metrics,
            "status": "extract datasets, baselines, protocol, uncertainty, and ablations",
        }
        for item in experiment_sections
    ]
    reader_reproduction = [
        {
            "based_on": item.get("source_locator"),
            "goal": f"Build a minimal, independently executable reproduction of {item.get('title')}",
            "required_controls": [
                "fixed seed and environment manifest",
                "small synthetic or legally redistributable dataset",
                "shape/unit/invariant assertions",
                "paper claim versus observed result table",
            ],
            "must_be_labeled": "reader reproduction; not the paper authors' experiment",
        }
        for item in experiment_sections
    ]
    prior_lineage = {
        "schema_version": 1,
        "status": "seed-requires-reference-verification",
        "nodes": [
            {
                "id": f"ref-{item['reference_number']}",
                "label": item["text"],
                "source_locator": item["source_locator"],
            }
            for item in references
        ],
        "edges": [
            {"from": f"ref-{item['reference_number']}", "to": "target-paper", "relation": "cited-by"}
            for item in references
        ],
    }
    return {
        "scholarly_blocks": blocks[:300],
        "algorithms": algorithms[:200],
        "references": references[:500],
        "claims": claims[:300],
        "assumptions": assumptions[:300],
        "equation_prerequisites": _equation_prerequisites(equations, sections),
        "prior_work_lineage": prior_lineage,
        "experiment_map": {
            "paper_experiments": paper_experiments,
            "reader_reproduction_experiments": reader_reproduction,
        },
    }


def validate_paper_background_manuscript(asciidoc_text: str) -> dict:
    """Check the promised paper-reading journey and provenance in the final manuscript."""
    headings = re.findall(r"(?m)^==\s+(.+)$", asciidoc_text or "")
    excluded = re.compile(r"preface|appendix|부록|references|참고문헌|answer|해답", re.I)
    chapters = [heading for heading in headings if not excluded.search(heading)]
    components = {
        "reading_map": r"독해\s*지도|reading\s+map|contributions?|기여",
        "mathematical_background": r"수학|mathemat|notation|표기|derivation|유도",
        "domain_and_prior_work": r"분야\s*배경|선행\s*연구|background|prior\s+work|related\s+work",
        "method_reconstruction": r"핵심\s*방법|방법\s*재구성|method|approach|reconstruction",
        "implementation_workbook": r"구현|implementation|workbook|코드|code",
        "experiment_reading": r"실험|experiment|evaluation|ablation|baseline",
        "guided_rereading": r"재독해|guided\s+reread|원\s*논문|original\s+paper",
        "exercises": r"연습문제|exercise|retrieval|인출",
        "answer_key": r"해답|풀이|answer\s+key|solutions?",
    }
    coverage = {
        name: bool(re.search(pattern, asciidoc_text or "", re.I))
        for name, pattern in components.items()
    }
    provenance_count = len(
        re.findall(
            r"(?:\bp\.|\bpage|쪽)\s*\d+|(?:equation|식)\s*\(?\d+\)?|"
            r"(?:section|절)\s*\d+(?:\.\d+)*",
            asciidoc_text or "",
            re.I,
        )
    )
    failures = []
    if not 6 <= len(chapters) <= 10:
        failures.append(f"Expected 6–10 main chapters, found {len(chapters)}.")
    missing = [name for name, present in coverage.items() if not present]
    if missing:
        failures.append("Missing required paper-book components: " + ", ".join(missing))
    if provenance_count < 3:
        failures.append("Fewer than three page/section/equation provenance locators found.")
    return {
        "passed": not failures,
        "main_chapter_count": len(chapters),
        "main_chapters": chapters,
        "required_component_coverage": coverage,
        "provenance_locator_count": provenance_count,
        "failures": failures,
    }
