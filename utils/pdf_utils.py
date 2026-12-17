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

"""Small PDF text and font helpers used by the AsciiDoc authoring pipeline."""

import base64
import os
import re
import shutil
import subprocess

try:
    import pymupdf  # type: ignore
except ImportError:
    pymupdf = None  # type: ignore

try:
    from pypdf import PdfReader  # type: ignore
except ImportError:
    PdfReader = None  # type: ignore


def _extract_pdf_text_pdfminer(pdf_path: str) -> str:
    try:
        from pdfminer.high_level import extract_text  # type: ignore

        return extract_text(pdf_path) or ""
    except Exception:
        return ""


def _extract_pdf_text_raw_bytes(pdf_path: str) -> str:
    try:
        with open(pdf_path, "rb") as stream:
            raw = stream.read().decode("latin-1", errors="ignore")
        encoded = re.search(r"%UTF8_TEXT_B64:([A-Za-z0-9+/=]+)", raw)
        if encoded:
            return base64.b64decode(encoded.group(1)).decode(
                "utf-8", errors="replace"
            )
        matches = re.findall(r"\((.*?)\)\s*Tj", raw, re.DOTALL)
        return "\n".join(
            value.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\")
            for value in matches
        )
    except Exception:
        return ""


def _normalize_extracted_pdf_text(text: str) -> str:
    return text.replace("\u00a0", " ")


def load_book(pdf_path: str, num_pages: int | None = None, min_size: int = 100) -> str:
    """Extract text from a PDF attachment using the first available safe backend."""
    text = ""
    if pymupdf is not None:
        try:
            document = pymupdf.open(pdf_path)
            pages = document if num_pages is None else document[:num_pages]
            text = "".join(page.get_text() for page in pages)
            if len(text) >= min_size:
                return _normalize_extracted_pdf_text(text)
        except Exception:
            pass

    if PdfReader is not None:
        try:
            reader = PdfReader(pdf_path)
            pages = reader.pages if num_pages is None else reader.pages[:num_pages]
            text = "".join((page.extract_text() or "") for page in pages)
            if len(text) >= min_size:
                return _normalize_extracted_pdf_text(text)
        except Exception:
            pass

    text = _extract_pdf_text_pdfminer(pdf_path)
    if len(text) >= min_size:
        return _normalize_extracted_pdf_text(text)

    if shutil.which("pdftotext"):
        try:
            result = subprocess.run(
                ["pdftotext", pdf_path, "-"],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            if result.returncode == 0 and len(result.stdout) >= min_size:
                return _normalize_extracted_pdf_text(result.stdout)
        except Exception:
            pass

    raw_text = _extract_pdf_text_raw_bytes(pdf_path)
    for candidate in (text, raw_text):
        if candidate:
            return _normalize_extracted_pdf_text(candidate)
    raise ValueError(f"Text too short or unreadable from PDF: {pdf_path}")


def _find_preview_font() -> str | None:
    """Return a local Unicode/CJK font for generated technical diagrams."""
    candidates = [
        "/Library/Fonts/NotoSansCJKkr-Regular.otf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
        r"C:\Windows\Fonts\malgun.ttf",
    ]
    return next((path for path in candidates if os.path.isfile(path)), None)
