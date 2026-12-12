#!/usr/bin/env python3
"""BookOrchestra AsciiDoc -> SafeDocument v4 -> tools/asciidoc-typst -> Typst/PDF CLI.

Converts an AsciiDoc (.adoc) book into the SafeDocument v4 JSON contract shared with
`tools/asciidoc-typst/rust/src/typst_writer.rs`, invokes the Rust `asciidoc-typst-cli`
binary to emit an escaped Typst (.typ) manuscript, and compiles it to PDF when `typst`
is installed on PATH.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any


def _loc(line: int) -> dict[str, int]:
    return {"line": line}


def parse_inlines(text: str, bib_keys: set[str]) -> list[dict[str, Any]]:
    """Parse common AsciiDoc inline markup into SafeInline nodes."""
    if not text:
        return []
    tokens: list[dict[str, Any]] = []
    # Match inline stem:[...], `code`, *strong*, _emphasis_, <<xref>>
    pat = re.compile(
        r"stem:\[([^\]]+)\]"
        r"|`([^`]+)`"
        r"|\*([^*\n]+)\*"
        r"|_([^_\n]+)_"
        r"|<<([^<>]+)>>"
    )
    pos = 0
    for m in pat.finditer(text):
        if m.start() > pos:
            tokens.append({"type": "text", "value": text[pos : m.start()]})
        if m.group(1) is not None:
            tokens.append({"type": "math", "tex": m.group(1).strip()})
        elif m.group(2) is not None:
            tokens.append({"type": "code", "value": m.group(2)})
        elif m.group(3) is not None:
            tokens.append({"type": "strong", "children": [{"type": "text", "value": m.group(3)}]})
        elif m.group(4) is not None:
            tokens.append({"type": "emphasis", "children": [{"type": "text", "value": m.group(4)}]})
        elif m.group(5) is not None:
            raw_ref = m.group(5).strip()
            key = raw_ref.split(",")[0].strip()
            label = raw_ref.split(",", 1)[1].strip() if "," in raw_ref else key
            if key in bib_keys:
                tokens.append({"type": "citation", "key": key})
            else:
                tokens.append({
                    "type": "link",
                    "target": f"#{key}",
                    "children": [{"type": "text", "value": label}],
                    "hasExplicitLabel": "," in raw_ref,
                    "referenceForm": "normal",
                    "isWikilink": False,
                    "isUnresolvedWikilink": False,
                })
        pos = m.end()
    if pos < len(text):
        tokens.append({"type": "text", "value": text[pos:]})
    return tokens or [{"type": "text", "value": text}]


def parse_asciidoc_to_safe_request(adoc_text: str, base_dir: str | None = None) -> dict[str, Any]:
    """Convert an AsciiDoc book into `{document, bibliography, assets, cover, templateId}`."""
    lines = adoc_text.splitlines()
    title = "Untitled Book"
    author = ""
    language = "ko" if re.search(r"[\uac00-\ud7a3]", adoc_text) else "en"
    imagesdir = ""

    # Pre-scan bibliography entries `* [[[Key]]] Author (Year). _Title_. Venue.`
    bibliography: list[dict[str, str]] = []
    bib_keys: set[str] = set()
    for ln in lines:
        bm = re.match(r"^\*\s+\[\[\[([A-Za-z0-9_-]+)\]\]\]\s+(.*)$", ln.strip())
        if bm:
            key, rest = bm.group(1), bm.group(2).strip()
            bib_keys.add(key)
            ym = re.search(r"\((\d{4})\)", rest)
            tm = re.search(r"_([^_]+)_", rest)
            year = ym.group(1) if ym else ""
            btitle = tm.group(1) if tm else rest
            bauthor = rest.split("(")[0].strip().rstrip(".") if ym else ""
            bibliography.append({
                "key": key,
                "author": bauthor,
                "title": btitle,
                "year": year,
                "publisher": "",
                "url": "",
            })

    # Parse header attributes
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith("= ") and title == "Untitled Book":
            title = s[2:].strip()
            i += 1
            if i < len(lines) and lines[i].strip() and not lines[i].strip().startswith((":", "=", "[")):
                author = lines[i].strip()
                i += 1
            continue
        if s.startswith(":"):
            am = re.match(r"^:([^:]+):\s*(.*)$", s)
            if am:
                k, v = am.group(1).strip().lower(), am.group(2).strip()
                if k == "lang" and v:
                    language = v
                elif k == "imagesdir":
                    imagesdir = v
            i += 1
            continue
        break

    root_blocks: list[dict[str, Any]] = []
    section_stack: list[tuple[int, dict[str, Any]]] = []
    assets: list[str] = []

    def _append_block(blk: dict[str, Any]) -> None:
        if section_stack:
            section_stack[-1][1]["blocks"].append(blk)
        else:
            root_blocks.append(blk)

    pending_id: str | None = None
    pending_title: str | None = None
    pending_role: str | None = None
    pending_attr: str | None = None
    in_bib_section = False

    while i < len(lines):
        line_no = i + 1
        raw = lines[i]
        s = raw.strip()

        if not s:
            i += 1
            continue

        # Block anchor [[id]] or [#id]
        am = re.match(r"^\[\[([^\]]+)\]\]$", s) or re.match(r"^\[#([^\]]+)\]$", s)
        if am:
            pending_id = am.group(1).split(",")[0].strip()
            i += 1
            continue

        # Block title `.Title` (not ordered list `..`)
        if s.startswith(".") and len(s) > 1 and s[1] not in (".", " "):
            pending_title = s[1:].strip()
            i += 1
            continue

        # Block attribute list `[...]`
        if s.startswith("[") and s.endswith("]"):
            inner = s[1:-1].strip()
            low = inner.lower()
            if low in ("preface", "appendix", "part", "dedication", "colophon", "glossary", "abstract"):
                pending_role = low
            elif low == "bibliography":
                in_bib_section = True
            else:
                pending_attr = inner
            i += 1
            continue

        # Headings (`==`, `===`, `====`)
        hm = re.match(r"^(={2,6})\s+(.+)$", s)
        if hm:
            level = len(hm.group(1)) - 1  # == -> level 1
            htitle = hm.group(2).strip()
            if in_bib_section:
                # Skip bibliography list lines; handled via structured `bibliography`
                i += 1
                while i < len(lines) and not re.match(r"^={2,6}\s+", lines[i].strip()):
                    i += 1
                in_bib_section = False
                pending_id = pending_title = pending_role = pending_attr = None
                continue
            sec: dict[str, Any] = {
                "type": "section",
                "id": pending_id,
                "title": htitle,
                "level": level,
                "sectionRole": pending_role,
                "location": _loc(line_no),
                "blocks": [],
            }
            while section_stack and section_stack[-1][0] >= level:
                section_stack.pop()
            _append_block(sec)
            section_stack.append((level, sec))
            pending_id = pending_title = pending_role = pending_attr = None
            i += 1
            continue

        # Source / listing block `----`
        if s == "----":
            lang = None
            if pending_attr and pending_attr.lower().startswith("source"):
                parts = [p.strip() for p in pending_attr.split(",")]
                if len(parts) > 1 and parts[1]:
                    lang = parts[1]
            i += 1
            code_lines = []
            while i < len(lines) and lines[i].strip() != "----":
                code_lines.append(lines[i])
                i += 1
            i += 1
            _append_block({
                "type": "code",
                "id": pending_id,
                "caption": pending_title,
                "language": lang,
                "code": "\n".join(code_lines),
                "callouts": [],
                "location": _loc(line_no),
            })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Math block `[stem]\n++++`
        if s == "++++":
            i += 1
            math_lines = []
            while i < len(lines) and lines[i].strip() != "++++":
                math_lines.append(lines[i])
                i += 1
            i += 1
            _append_block({
                "type": "mathBlock",
                "id": pending_id,
                "caption": pending_title,
                "tex": "\n".join(math_lines).strip(),
                "location": _loc(line_no),
            })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Admonition or Example block `====`
        if s == "====":
            kind_map = {
                "tip": "tip", "note": "note", "warning": "warning",
                "important": "important", "caution": "caution",
            }
            admon_kind = kind_map.get((pending_attr or "").strip().lower())
            i += 1
            inner_lines = []
            while i < len(lines) and lines[i].strip() != "====":
                inner_lines.append(lines[i])
                i += 1
            i += 1
            inner_text = "\n".join(inner_lines).strip()
            if admon_kind:
                _append_block({
                    "type": "admonition",
                    "kind": admon_kind,
                    "text": inner_text,
                    "inlines": parse_inlines(inner_text, bib_keys),
                    "blocks": [],
                    "location": _loc(line_no),
                })
            else:
                _append_block({
                    "type": "container",
                    "kind": "example",
                    "title": pending_title,
                    "location": _loc(line_no),
                    "blocks": [{
                        "type": "paragraph",
                        "text": inner_text,
                        "inlines": parse_inlines(inner_text, bib_keys),
                        "location": _loc(line_no),
                    }],
                })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Sidebar block `****`
        if s == "****":
            i += 1
            inner_lines = []
            while i < len(lines) and lines[i].strip() != "****":
                inner_lines.append(lines[i])
                i += 1
            i += 1
            inner_blocks: list[dict[str, Any]] = []
            for ln in inner_lines:
                t = ln.strip()
                if not t:
                    continue
                inner_blocks.append({
                    "type": "paragraph",
                    "text": t,
                    "inlines": parse_inlines(t, bib_keys),
                    "location": _loc(line_no),
                })
            _append_block({
                "type": "container",
                "kind": "sidebar",
                "title": pending_title,
                "location": _loc(line_no),
                "blocks": inner_blocks,
            })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Table `|===`
        if s == "|===":
            has_header = bool(pending_attr and "header" in pending_attr.lower())
            i += 1
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip() != "|===":
                row_s = lines[i].strip()
                if row_s.startswith("|"):
                    cells = [c.strip() for c in row_s[1:].split("|")]
                    rows.append(cells)
                i += 1
            i += 1
            if rows:
                _append_block({
                    "type": "table",
                    "id": pending_id,
                    "caption": pending_title,
                    "rows": rows,
                    "hasHeader": has_header,
                    "location": _loc(line_no),
                })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Block image `image::path[alt, ...]`
        im = re.match(r"^image::([^\[]+)\[(.*)\]$", s)
        if im:
            rel = im.group(1).strip()
            if imagesdir and not rel.startswith(imagesdir + "/") and not os.path.isabs(rel):
                rel = f"{imagesdir}/{rel}"
            alt = im.group(2).split(",")[0].strip() if im.group(2) else rel
            if rel not in assets:
                assets.append(rel)
            _append_block({
                "type": "image",
                "id": pending_id,
                "asset": {"kind": "document-relative", "relativePath": rel},
                "alt": alt,
                "caption": pending_title,
                "location": _loc(line_no),
            })
            pending_id = pending_title = pending_role = pending_attr = None
            i += 1
            continue

        # Unordered or ordered list
        if re.match(r"^(\*|\d+\.)\s+", s):
            ordered = bool(re.match(r"^\d+\.\s+", s))
            items = []
            while i < len(lines):
                ls = lines[i].strip()
                lm = re.match(r"^(?:\*|\d+\.)\s+(.+)$", ls)
                if not lm:
                    break
                item_txt = lm.group(1).strip()
                items.append({
                    "text": item_txt,
                    "inlines": parse_inlines(item_txt, bib_keys),
                    "blocks": [],
                    "location": _loc(i + 1),
                    "checked": None,
                })
                i += 1
            _append_block({
                "type": "list",
                "ordered": ordered,
                "items": items,
                "location": _loc(line_no),
            })
            pending_id = pending_title = pending_role = pending_attr = None
            continue

        # Paragraph
        para_lines = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("=", "[", ".", "----", "====", "****", "++++", "|===", "image::", "* ")):
                break
            if re.match(r"^\d+\.\s+", nxt):
                break
            para_lines.append(nxt)
            i += 1
        para_txt = " ".join(para_lines)
        _append_block({
            "type": "paragraph",
            "text": para_txt,
            "inlines": parse_inlines(para_txt, bib_keys),
            "location": _loc(line_no),
        })
        pending_id = pending_title = pending_role = pending_attr = None

    return {
        "document": {
            "version": 4,
            "metadata": {"title": title, "author": author, "language": language},
            "blocks": root_blocks,
            "diagnostics": [],
        },
        "bibliography": bibliography,
        "assets": assets,
        "cover": {"title": title, "author": author},
        "templateId": "book-serif",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render an AsciiDoc (.adoc) book via tools/asciidoc-typst -> Typst (.typ) -> PDF."
    )
    parser.add_argument("input_adoc", help="Input AsciiDoc (.adoc) file")
    parser.add_argument("-o", "--output", required=True, help="Output PDF (.pdf) or Typst (.typ) path")
    parser.add_argument("--typst-out", default=None, help="Optional explicit .typ output path")
    parser.add_argument("--typst-only", action="store_true", help="Emit .typ source only without calling typst compile")
    args = parser.parse_args(argv)

    in_path = Path(args.input_adoc).resolve()
    out_path = Path(args.output).resolve()
    typ_path = Path(args.typst_out).resolve() if args.typst_out else (
        out_path if out_path.suffix == ".typ" else out_path.with_suffix(".typ")
    )

    cli_dir = Path(__file__).resolve().parent
    rust_bin = cli_dir / "target" / "release" / "asciidoc-typst-cli"
    if not rust_bin.is_file():
        rust_bin = cli_dir / "target" / "debug" / "asciidoc-typst-cli"
    if not rust_bin.is_file():
        print(
            f"[ERROR] Rust binary not built yet. Run: cd {cli_dir} && cargo build --release",
            file=sys.stderr,
        )
        return 1

    req = parse_asciidoc_to_safe_request(in_path.read_text(encoding="utf-8"), base_dir=str(in_path.parent))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(req, tf, ensure_ascii=False)
        req_json_path = tf.name

    try:
        cmd = [str(rust_bin), "--input", req_json_path, "--typst-out", str(typ_path)]
        if not args.typst_only and out_path.suffix.lower() == ".pdf":
            cmd.extend(["--pdf-out", str(out_path)])
        proc = subprocess.run(cmd, cwd=str(in_path.parent), capture_output=True, text=True, check=False)
        if proc.stdout:
            print(proc.stdout.strip())
        if proc.stderr:
            print(proc.stderr.strip(), file=sys.stderr)
        return proc.returncode
    finally:
        if os.path.exists(req_json_path):
            os.remove(req_json_path)


if __name__ == "__main__":
    raise SystemExit(main())
