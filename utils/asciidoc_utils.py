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

"""AsciiDoc authoring, validation, modular chapter export, and HTML/PDF build utilities."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from typing import Any


_LAST_ADOC_COMPILE_MODE = "none"


def get_last_adoc_compile_mode() -> str:
    """Return the last AsciiDoc compilation backend used."""
    return _LAST_ADOC_COMPILE_MODE


def detect_asciidoc_typst_submodule(repo_root: str | None = None) -> dict[str, Any]:
    """Inspect the bundled `tools/asciidoc-typst` submodule and its CLI/Typst readiness."""
    root = repo_root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sub_dir = os.path.join(root, "tools", "asciidoc-typst")
    spec_path = os.path.join(sub_dir, "SAFE_DOCUMENT_SPEC.md")
    rust_writer = os.path.join(sub_dir, "rust", "src", "typst_writer.rs")
    ts_norm = os.path.join(sub_dir, "typescript", "src", "safeDocument.ts")
    lean_bin = os.path.join(sub_dir, "lean", ".lake", "build", "bin", "safeDocumentVerify")
    cli_dir = os.path.join(root, "tools", "asciidoc_typst_cli")
    cli_py = os.path.join(cli_dir, "adoc_to_safe_doc.py")
    cli_rust_bin = os.path.join(cli_dir, "target", "release", "asciidoc-typst-cli")
    if not os.path.isfile(cli_rust_bin):
        cli_rust_bin = os.path.join(cli_dir, "target", "debug", "asciidoc-typst-cli")
    adapter_cmd = (
        os.environ.get("BOOK_ORCHESTRA_ASCIIDOC_TYPST_CMD")
        or shutil.which("asciidoc-typst")
        or (cli_py if (os.path.isfile(cli_py) and os.path.isfile(cli_rust_bin)) else None)
    )
    return {
        "present": os.path.isfile(spec_path) and os.path.isfile(rust_writer),
        "path": sub_dir,
        "has_rust_writer": os.path.isfile(rust_writer),
        "has_ts_normalizer": os.path.isfile(ts_norm),
        "lean_verifier": lean_bin if os.path.isfile(lean_bin) else None,
        "typst_bin": shutil.which("typst"),
        "cli_rust_bin": cli_rust_bin if os.path.isfile(cli_rust_bin) else None,
        "adapter_cmd": adapter_cmd,
    }


def detect_asciidoc_tools(repo_root: str | None = None) -> dict[str, Any]:
    """Locate installed AsciiDoc CLI compilers and the `tools/asciidoc-typst` submodule."""
    sub = detect_asciidoc_typst_submodule(repo_root=repo_root)
    return {
        "asciidoctor": shutil.which("asciidoctor"),
        "asciidoctor-pdf": shutil.which("asciidoctor-pdf"),
        "typst": sub["typst_bin"],
        "asciidoc-typst": sub["adapter_cmd"],
        "asciidoc_typst_submodule": sub,
    }


def parse_agent_asciidoc_response(raw_text: str) -> str:
    """Extract clean AsciiDoc source from an agent response (fenced or raw)."""
    if not raw_text:
        return ""
    text = str(raw_text).strip()
    fence = re.search(
        r"```(?:asciidoc|adoc|asciidoctor)\s*\n(.*?)```",
        text,
        re.DOTALL | re.IGNORECASE,
    )
    if fence:
        return fence.group(1).strip() + "\n"
    generic = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if generic and re.search(r"(?m)^=\s+\S+", generic.group(1)):
        return generic.group(1).strip() + "\n"
    # If raw text contains a document title `= ...`, trim any leading chatter before it
    doc_start = re.search(r"(?m)^=\s+\S+", text)
    if doc_start:
        return text[doc_start.start() :].strip() + "\n"
    return text + "\n"


def validate_asciidoc_syntax(adoc_text: str) -> tuple[bool, list[str]]:
    """Validate structural integrity of an AsciiDoc book manuscript."""
    issues: list[str] = []
    if not adoc_text or not adoc_text.strip():
        return False, ["AsciiDoc manuscript is empty."]

    lines = adoc_text.splitlines()
    if not any(re.match(r"^=\s+\S+", ln) for ln in lines):
        issues.append("Missing level-0 AsciiDoc book title (`= Book Title`).")
    if not any(re.match(r"^==\s+\S+", ln) for ln in lines):
        issues.append("Missing level-1 chapter heading (`== Chapter Title`).")

    # Check for leaked raw LaTeX structural commands outside stem/math blocks
    latex_leaks = [
        r"\\documentclass\b",
        r"\\begin\{document\}",
        r"\\chapter\{",
        r"\\begin\{lstlisting\}",
    ]
    for pat in latex_leaks:
        if re.search(pat, adoc_text):
            issues.append(f"Detected leaked LaTeX syntax `{pat}` inside AsciiDoc manuscript.")

    # Verify balanced AsciiDoc delimited blocks (----, ====, ****, ++++, |===)
    stack: list[tuple[str, int]] = []
    in_verbatim = False
    for idx, raw_ln in enumerate(lines, 1):
        ln = raw_ln.strip()
        if ln == "|===":
            if stack and stack[-1][0] == "|===":
                stack.pop()
            else:
                stack.append(("|===", idx))
            continue
        if re.fullmatch(r"-{4,}|={4,}|\*{4,}|\+{4,}", ln):
            delim = ln[:4]
            if in_verbatim and delim != stack[-1][0]:
                continue  # Ignore delimiter-like lines inside source/passthrough blocks
            if stack and stack[-1][0] == delim:
                stack.pop()
                if delim in ("----", "++++"):
                    in_verbatim = False
            else:
                stack.append((delim, idx))
                if delim in ("----", "++++"):
                    in_verbatim = True

    for delim, line_no in stack:
        issues.append(f"Unclosed AsciiDoc delimited block `{delim}` opened at line {line_no}.")

    return len(issues) == 0, issues


def inspect_asciidoc_layout_issues(adoc_text: str, cwd: str | None = None) -> dict[str, Any]:
    """Static layout and asset QA diagnostics for an AsciiDoc manuscript."""
    fig_issues: dict[str, dict[str, str]] = {}
    other_issues: list[dict[str, str]] = []

    # 1. Check every block image target exists on disk
    for m in re.finditer(r"(?m)^image::([^\[]+)\[", adoc_text):
        rel_path = m.group(1).strip()
        if cwd:
            candidates = [
                os.path.join(cwd, rel_path),
                os.path.join(cwd, "figures", rel_path),
            ]
            if not any(os.path.isfile(c) for c in candidates):
                fig_issues[rel_path] = {
                    "detected_issue": f"Referenced image not found: {rel_path}"
                }

    # 2. Check long code lines inside [source] blocks (> 96 chars)
    in_code = False
    long_lines = 0
    for ln in adoc_text.splitlines():
        if ln.strip() == "----":
            in_code = not in_code
            continue
        if in_code and len(ln) > 96:
            long_lines += 1
    if long_lines > 0:
        other_issues.append(
            {
                "detected_issue": f"{long_lines} code line(s) exceed 96 characters; wrap for clean PDF margins."
            }
        )

    # 3. Syntax check issues
    ok, syn_issues = validate_asciidoc_syntax(adoc_text)
    if not ok:
        for iss in syn_issues:
            other_issues.append({"detected_issue": iss})

    return {
        "figure_and_tables": fig_issues,
        "other_issues": other_issues,
    }


def export_modular_adoc_chapters(adoc_text: str, output_dir: str) -> list[str]:
    """Split an AsciiDoc manuscript by top-level chapter headings (`== ...`) into `chapters/*.adoc`."""
    chapters_dir = os.path.join(output_dir, "chapters")
    if os.path.exists(chapters_dir):
        shutil.rmtree(chapters_dir, ignore_errors=True)
    os.makedirs(chapters_dir, exist_ok=True)

    exported: list[str] = []
    matches = list(re.finditer(r"(?m)^==\s+(.+)$", adoc_text))
    for idx, match in enumerate(matches):
        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(adoc_text)
        chunk = adoc_text[start:end].strip()
        raw_title = match.group(1).strip()
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", raw_title.lower()).strip("_")[:48] or "chapter"
        cpath = os.path.join(chapters_dir, f"ch{idx + 1:02d}_{slug}.adoc")
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(chunk + "\n")
        exported.append(cpath)
    return exported


def audit_and_clean_adoc_citations(
    adoc_text: str,
    valid_keys: set[str],
    citation_map: dict[str, dict[str, Any]] | None = None,
) -> tuple[str, list[str]]:
    """Audit `<<key>>` citations against verified bibliography keys and ensure a `[bibliography]` block."""
    removed: list[str] = []
    if not adoc_text:
        return adoc_text, removed

    # Collect internal anchors defined in the manuscript so we never strip internal xrefs
    internal_anchors = set(re.findall(r"\[\[([^\],]+)", adoc_text))
    internal_anchors.update(re.findall(r"(?m)^\[#([^\],]+)", adoc_text))

    # Build/preserve verified bibliography entries if citation_map is provided
    cited_bib_keys: list[str] = []

    def _check_xref(m: re.Match[str]) -> str:
        full_ref = m.group(1).strip()
        key = full_ref.split(",")[0].strip()
        if key in internal_anchors:
            return m.group(0)
        if not valid_keys or key in valid_keys:
            if key in valid_keys and key not in cited_bib_keys:
                cited_bib_keys.append(key)
            return m.group(0)
        removed.append(key)
        return ""

    cleaned = re.sub(r"<<([^<>]+)>>", _check_xref, adoc_text)

    if citation_map and cited_bib_keys and "[bibliography]" not in cleaned:
        bib_lines = ["", "[bibliography]", "== References", ""]
        for key in cited_bib_keys:
            meta = citation_map.get(key, {})
            authors = meta.get("authors") or []
            author_str = ", ".join(authors) if isinstance(authors, list) and authors else str(meta.get("author") or "Unknown")
            year = meta.get("year", "")
            title = meta.get("title", key)
            venue = meta.get("venue", "")
            parts = [p for p in [author_str, f"({year})" if year else "", f"_{title}_", venue] if p]
            bib_lines.append(f"* [[[{key}]]] " + ". ".join(parts) + ".")
        cleaned = cleaned.rstrip() + "\n" + "\n".join(bib_lines) + "\n"

    return cleaned, removed


def compile_asciidoc_html(
    cwd: str,
    html_out_path: str,
    adoc_stem: str = "final_book",
    timeout: int = 60,
) -> tuple[bool, str]:
    """Compile `<adoc_stem>.adoc` to standalone HTML5 via `asciidoctor`."""
    bin_path = shutil.which("asciidoctor")
    if not bin_path:
        return False, "asciidoctor binary not found"
    adoc_path = os.path.join(cwd, f"{adoc_stem}.adoc")
    if not os.path.isfile(adoc_path):
        return False, f"AsciiDoc source not found: {adoc_path}"

    cmd = [
        bin_path,
        "-a",
        "toc=left",
        "-a",
        "sectnums",
        "-a",
        "stem=latexmath",
        "-b",
        "html5",
        "-o",
        os.path.abspath(html_out_path),
        os.path.abspath(adoc_path),
    ]
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    ok = proc.returncode == 0 and os.path.isfile(html_out_path)
    return ok, (proc.stderr or proc.stdout).strip()


def compile_asciidoc_pdf(
    cwd: str,
    pdf_out_path: str,
    adoc_stem: str = "final_book",
    timeout: int = 120,
    strict_asciidoc: bool = False,
) -> tuple[bool, str]:
    """Compile `<adoc_stem>.adoc` to PDF.

    Prefers the `tools/asciidoc-typst` CLI adapter (via `BOOK_ORCHESTRA_ASCIIDOC_TYPST_CMD`
    or `asciidoc-typst` binary) when available, and falls back to `asciidoctor-pdf`.
    """
    global _LAST_ADOC_COMPILE_MODE
    adoc_path = os.path.join(cwd, f"{adoc_stem}.adoc")
    if not os.path.isfile(adoc_path):
        _LAST_ADOC_COMPILE_MODE = "failed"
        return False, f"AsciiDoc source not found: {adoc_path}"

    with open(adoc_path, "r", encoding="utf-8") as fh:
        valid, syn_issues = validate_asciidoc_syntax(fh.read())
    if not valid:
        _LAST_ADOC_COMPILE_MODE = "failed"
        return False, "; ".join(syn_issues)

    sub = detect_asciidoc_typst_submodule()
    if sub["adapter_cmd"]:
        import sys as _sys

        base_cmd = (
            [_sys.executable, sub["adapter_cmd"]]
            if str(sub["adapter_cmd"]).endswith(".py")
            else [sub["adapter_cmd"]]
        )
        adapter_cmd = [
            *base_cmd,
            os.path.abspath(adoc_path),
            "-o",
            os.path.abspath(pdf_out_path),
        ]
        proc = subprocess.run(adapter_cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
        if proc.returncode == 0 and os.path.isfile(pdf_out_path):
            _LAST_ADOC_COMPILE_MODE = "asciidoc-typst"
            return True, (proc.stderr or proc.stdout).strip()

    bin_path = shutil.which("asciidoctor-pdf")
    if not bin_path:
        _LAST_ADOC_COMPILE_MODE = "adoc_only"
        return (not strict_asciidoc), "No asciidoc-typst adapter or asciidoctor-pdf binary found"

    cmd = [
        bin_path,
        "-a",
        "sectnums",
        "-a",
        "toc",
        "-o",
        os.path.abspath(pdf_out_path),
        os.path.abspath(adoc_path),
    ]
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    if proc.returncode == 0 and os.path.isfile(pdf_out_path):
        _LAST_ADOC_COMPILE_MODE = "asciidoctor-pdf"
        return True, (proc.stderr or proc.stdout).strip()

    _LAST_ADOC_COMPILE_MODE = "failed"
    return False, (proc.stderr or proc.stdout).strip()
