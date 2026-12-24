import importlib.util
import json
import os
import tempfile
import unittest
import zipfile
from unittest.mock import AsyncMock, patch


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _write_test_raw_materials(parent_dir):
    raw_dir = os.path.join(parent_dir, "raw_materials")
    os.makedirs(raw_dir, exist_ok=True)
    materials = {
        "book_proposal.md": """# Book Proposal: Reliable Service Design

## Audience
Software engineers learning to design and operate a small production service.

## Structure
1. Boundaries and invariants
2. Capacity, failures, and operations
""",
        "technical_notes.md": """# Technical Notes

A bounded queue has a capacity of 128 requests. The service rejects excess work
instead of allowing unbounded memory growth. At 500 requests per second, the
measured p99 latency is 240 ms under the documented test workload.
""",
    }
    for filename, content in materials.items():
        with open(os.path.join(raw_dir, filename), "w", encoding="utf-8") as stream:
            stream.write(content)
    return raw_dir






class TestBookManuscript(unittest.TestCase):
    def test_book_orchestra_does_not_bundle_layout_templates(self):
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "templates")))

        from methods.agy_workflow_runner import DEFAULT_EDITORIAL_GUIDELINES

        self.assertIn("portable AsciiDoc", DEFAULT_EDITORIAL_GUIDELINES)
        self.assertIn("asciidoc-typst", DEFAULT_EDITORIAL_GUIDELINES)


    def test_legacy_assets_are_absent(self):
        # Verify legacy paper templates and CVPR assets are removed
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "templates")))
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "paper_writing_cli.py")))
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "assets", "overview.png")))


class TestPdfUtilsAndCli(unittest.TestCase):




    def test_cli_arg_parsers(self):
        from book_writing_cli import build_arg_parser

        parser = build_arg_parser()
        args = parser.parse_args(
            [
                "--raw_materials_dir",
                "/tmp/raw_materials",
                "--target_audience",
                "Staff Engineers",
            ]
        )
        self.assertFalse(args.strict_asciidoc)
        self.assertEqual(args.proposal_filename, "book_proposal.md")
        self.assertEqual(args.technical_notes_filename, "technical_notes.md")
        self.assertEqual(args.target_audience, "Staff Engineers")

        slide_args = parser.parse_args(["--slides_file", "lecture.pptx"])
        self.assertEqual(slide_args.slides_file, "lecture.pptx")
        self.assertIsNone(slide_args.raw_materials_dir)

        codebase_args = parser.parse_args(["--codebase_dir", "./project"])
        self.assertEqual(codebase_args.codebase_dir, "./project")
        self.assertIsNone(codebase_args.raw_materials_dir)
        self.assertIsNone(codebase_args.slides_file)

        paper_args = parser.parse_args(["--paper_file", "target-paper.pdf"])
        self.assertEqual(paper_args.paper_file, "target-paper.pdf")
        self.assertIsNone(paper_args.raw_materials_dir)
        self.assertIsNone(paper_args.slides_file)
        self.assertIsNone(paper_args.codebase_dir)

        paper_id_args = parser.parse_args(["--paper_id", "arXiv:2309.06180"])
        self.assertEqual(paper_id_args.paper_id, "arXiv:2309.06180")
        self.assertIsNone(paper_id_args.paper_file)

        with self.assertRaises(SystemExit):
            parser.parse_args(
                [
                    "--slides_file",
                    "lecture.pptx",
                    "--raw_materials_dir",
                    "raw_materials",
                ]
            )

        with self.assertRaises(SystemExit):
            parser.parse_args(
                [
                    "--paper_file",
                    "target-paper.pdf",
                    "--slides_file",
                    "lecture.pptx",
                ]
            )

        with self.assertRaises(SystemExit):
            parser.parse_args(
                [
                    "--codebase_dir",
                    "./project",
                    "--raw_materials_dir",
                    "raw_materials",
                ]
            )

    def test_paper_ingestion_builds_provenance_and_prerequisite_graph(self):
        from utils.paper_ingestion import prepare_paper_materials
        from utils.path_security import validate_paper_output_workspace

        page_one = """A Small Paper About Reliable Attention
Alice Example and Bob Example
Abstract
We introduce RATT, a reliable attention method with bounded memory.
1 Introduction
The method prevents unbounded state growth.
2 Background
y = softmax(Q K^T) V
(1)
Theorem 1: The bounded cache never exceeds capacity.
Algorithm 1: Reliable attention admission control.
"""
        page_two = """3 Method
RATT applies a bounded cache and an explicit admission rule.
Figure 1: Reliable attention data flow.
4 Experiments
We compare latency and memory under the documented workload.
5 Limitations
The synthetic workload does not represent every deployment.
References
[1] A verifiable prior work. doi:10.1000/example.1
"""

        with tempfile.TemporaryDirectory() as tmpdir:
            paper_path = os.path.join(tmpdir, "target.pdf")
            output_root = os.path.join(tmpdir, "book_output")
            materials_dir = os.path.join(output_root, "raw_materials")
            with open(paper_path, "wb") as stream:
                stream.write(b"%PDF-1.7\nsynthetic fixture")

            validated_source, validated_output = validate_paper_output_workspace(
                paper_path, output_root
            )
            self.assertEqual(str(validated_source), os.path.realpath(paper_path))
            self.assertEqual(str(validated_output), os.path.realpath(output_root))

            with patch(
                "utils.paper_ingestion._extract_pdf_pages",
                return_value=[page_one, page_two],
            ):
                result = prepare_paper_materials(
                    paper_path,
                    materials_dir,
                    title="Reliable Attention",
                    target_audience="ML engineers reading their first systems paper",
                )

            self.assertEqual(result["page_count"], 2)
            self.assertGreaterEqual(result["section_count"], 5)
            self.assertEqual(result["equation_count"], 1)
            self.assertEqual(result["caption_count"], 1)
            self.assertEqual(result["scholarly_block_count"], 1)
            self.assertEqual(result["algorithm_count"], 1)
            self.assertEqual(result["reference_count"], 1)
            self.assertGreaterEqual(result["claim_count"], 1)
            self.assertGreaterEqual(result["assumption_count"], 1)
            with open(result["manifest_path"], "r", encoding="utf-8") as stream:
                manifest = json.load(stream)
            self.assertEqual(manifest["source_type"], "research-paper-pdf")
            self.assertEqual(manifest["title"], "Reliable Attention")
            self.assertEqual(manifest["page_count"], 2)
            self.assertEqual(len(manifest["source_sha256"]), 64)
            self.assertFalse(manifest["extraction_truncated"])
            self.assertIn("not copied", manifest["copyright_policy"])
            self.assertTrue(
                os.path.isfile(
                    os.path.join(materials_dir, manifest["preserved_source"])
                )
            )

            with open(result["prerequisite_graph_path"], "r", encoding="utf-8") as stream:
                graph = json.load(stream)
            node_ids = {node["id"] for node in graph["nodes"]}
            self.assertIn("math-and-notation", node_ids)
            self.assertIn("target-paper", node_ids)
            self.assertTrue(
                any(edge["to"] == "target-paper" for edge in graph["edges"])
            )

            with open(result["proposal_path"], "r", encoding="utf-8") as stream:
                proposal = stream.read()
            self.assertIn("not a paper summary", proposal)
            self.assertIn("Do not reuse source figures", proposal)
            with open(result["technical_notes_path"], "r", encoding="utf-8") as stream:
                notes = stream.read()
            self.assertIn("Source page 1", notes)
            self.assertIn("Equation (1)", notes)
            self.assertIn("Figure 1", notes)

            with open(result["claims_path"], "r", encoding="utf-8") as stream:
                claims = json.load(stream)
            self.assertTrue(claims["claims"])
            self.assertTrue(claims["assumptions"])
            with open(
                result["equation_prerequisites_path"], "r", encoding="utf-8"
            ) as stream:
                equation_prerequisites = json.load(stream)
            self.assertEqual(equation_prerequisites[0]["equation_number"], "1")
            self.assertIn(
                "softmax and normalized exponentials",
                equation_prerequisites[0]["candidate_prerequisites"],
            )
            with open(result["prior_work_lineage_path"], "r", encoding="utf-8") as stream:
                lineage = json.load(stream)
            self.assertEqual(lineage["nodes"][0]["id"], "ref-1")
            with open(result["experiment_map_path"], "r", encoding="utf-8") as stream:
                experiment_map = json.load(stream)
            self.assertTrue(experiment_map["paper_experiments"])
            self.assertTrue(experiment_map["reader_reproduction_experiments"])

            unsafe_paper = os.path.join(materials_dir, "inside.pdf")
            with open(unsafe_paper, "wb") as stream:
                stream.write(b"%PDF-1.7\nunsafe fixture")
            with self.assertRaisesRegex(ValueError, "managed output"):
                validate_paper_output_workspace(unsafe_paper, output_root)

    def test_arxiv_id_download_guard_and_paper_quality_gate(self):
        import io

        from utils.paper_analysis import (
            download_arxiv_pdf,
            normalize_arxiv_id,
            validate_paper_background_manuscript,
        )

        self.assertEqual(normalize_arxiv_id("arXiv:2309.06180v2"), "2309.06180")
        with self.assertRaises(ValueError):
            normalize_arxiv_id("https://evil.example/paper.pdf")

        class FakeResponse(io.BytesIO):
            def geturl(self):
                return "https://arxiv.org/pdf/2309.06180"

        class FakeOpener:
            def open(self, _request, timeout=30):
                self.timeout = timeout
                return FakeResponse(b"%PDF-1.7\nmock arxiv pdf")

        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("urllib.request.build_opener", return_value=FakeOpener()):
                downloaded = download_arxiv_pdf(
                    "arXiv:2309.06180", os.path.join(tmpdir, "paper.pdf")
                )
            self.assertTrue(downloaded.is_file())
            self.assertTrue(downloaded.read_bytes().startswith(b"%PDF-"))

        manuscript = """= Paper Background Book
:doctype: book

== 1. 독해 지도와 기여
원 논문의 문제와 기여를 page 1에서 확인합니다.
== 2. 수학적 배경과 수식 유도
Equation (1)을 직접 유도합니다.
== 3. 분야 배경과 선행 연구
Section 2의 prior work를 비교합니다.
== 4. 핵심 방법 재구성과 구현
최소 code와 shape 불변량을 구현합니다.
== 5. 실험 읽는 법
baseline과 ablation을 비판합니다.
== 6. 원 논문 재독해와 연습문제
인출 exercise를 풉니다.
[appendix]
== 해답과 풀이
풀이 기준입니다.
"""
        gate = validate_paper_background_manuscript(manuscript)
        self.assertTrue(gate["passed"], gate["failures"])
        self.assertEqual(gate["main_chapter_count"], 6)
        failed_gate = validate_paper_background_manuscript(
            "= Summary\n\n== One chapter\nNo locators or exercises.\n"
        )
        self.assertFalse(failed_gate["passed"])
        self.assertGreaterEqual(len(failed_gate["failures"]), 2)

    @unittest.skipUnless(
        importlib.util.find_spec("pymupdf"), "PyMuPDF is not installed"
    )
    def test_paper_figure_reuse_requires_explicit_license_approval(self):
        import base64
        import pymupdf

        from utils.diagram_plot_utils import _minimal_png_base64
        from utils.paper_ingestion import prepare_paper_materials

        with tempfile.TemporaryDirectory() as tmpdir:
            paper_path = os.path.join(tmpdir, "licensed-paper.pdf")
            document = pymupdf.open()
            page = document.new_page()
            page.insert_textbox(
                pymupdf.Rect(72, 40, 520, 170),
                "Licensed Figure Paper\nAbstract\n"
                + ("This paper explains a reproducible method and its assumptions. " * 8)
                + "\n1 Introduction\n2 Experiments\nReferences",
                fontsize=8,
            )
            page.insert_image(
                pymupdf.Rect(72, 180, 172, 280),
                stream=base64.b64decode(_minimal_png_base64()),
            )
            document.save(paper_path)
            document.close()

            license_path = os.path.join(tmpdir, "figure-license.json")
            with open(license_path, "w", encoding="utf-8") as stream:
                json.dump(
                    {
                        "figures": [
                            {
                                "figure_label": "overview",
                                "page": 1,
                                "image_index": 1,
                                "license": "CC BY 4.0",
                                "attribution": "Example Authors, Figure 1",
                                "approved_for_reuse": True,
                                "redistribution_confirmed": True,
                            }
                        ]
                    },
                    stream,
                )
            result = prepare_paper_materials(
                paper_path,
                os.path.join(tmpdir, "out", "raw_materials"),
                figure_license_manifest=license_path,
            )
            self.assertEqual(result["approved_figure_count"], 1)
            with open(
                os.path.join(result["raw_materials_dir"], "figures", "info.json"),
                "r",
                encoding="utf-8",
            ) as stream:
                info = json.load(stream)
            self.assertEqual(info[0]["license"], "CC BY 4.0")
            self.assertTrue(info[0]["approved_for_reuse"])

    def test_codebase_ingestion_builds_redacted_grounded_materials(self):
        from utils.codebase_ingestion import prepare_codebase_materials
        from utils.path_security import validate_codebase_output_workspace

        with tempfile.TemporaryDirectory() as tmpdir:
            root = os.path.join(tmpdir, "sample_project")
            output = os.path.join(root, "book_output_codebase")
            os.makedirs(os.path.join(root, "src"))
            os.makedirs(os.path.join(root, "tests"))
            os.makedirs(os.path.join(root, "node_modules"))
            with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as stream:
                stream.write("# Queue Service\nProcesses jobs with bounded retries.\n")
            with open(os.path.join(root, "pyproject.toml"), "w", encoding="utf-8") as stream:
                stream.write('[project]\nname = "queue-service"\n')
            with open(os.path.join(root, "settings.json"), "w", encoding="utf-8") as stream:
                stream.write('{"client_secret": "json-secret-must-not-leak"}\n')
            source_path = os.path.join(root, "src", "main.py")
            with open(source_path, "w", encoding="utf-8") as stream:
                stream.write(
                    'API_KEY = "sk-this-value-must-never-reach-the-book"\n\n'
                    "class Worker:\n"
                    "    def run(self, job):\n"
                    "        return job.execute()\n"
                )
            with open(os.path.join(root, "tests", "test_main.py"), "w", encoding="utf-8") as stream:
                stream.write("def test_worker_contract():\n    assert True\n")
            with open(os.path.join(root, ".env"), "w", encoding="utf-8") as stream:
                stream.write("PASSWORD=do-not-read\n")
            with open(os.path.join(root, ".env.staging"), "w", encoding="utf-8") as stream:
                stream.write("SECRET=staging-do-not-read\n")
            with open(os.path.join(root, "secrets.yaml"), "w", encoding="utf-8") as stream:
                stream.write("token: yaml-secret-do-not-read\n")
            with open(os.path.join(root, "src", "token.py"), "w", encoding="utf-8") as stream:
                stream.write(
                    'DB_URL = "postgres://admin:supersecretpw@db.internal:5432/app"\n'
                    'GOOGLE_KEY = "AIzaSyA12345678901234567890123456789012"\n'
                    "def verify_token(raw: str) -> bool:\n"
                    "    return bool(raw)\n"
                )
            with open(
                os.path.join(root, "node_modules", "dependency.js"),
                "w",
                encoding="utf-8",
            ) as stream:
                stream.write("module.exports = 'ignored';\n")

            validated_source, validated_output = validate_codebase_output_workspace(
                root, output
            )
            self.assertEqual(str(validated_source), os.path.realpath(root))
            self.assertEqual(str(validated_output), os.path.realpath(output))

            result = prepare_codebase_materials(
                root,
                os.path.join(output, "raw_materials"),
                target_audience="Developers new to this service",
            )
            self.assertGreaterEqual(result["included_file_count"], 4)
            self.assertGreaterEqual(result["redaction_count"], 1)
            with open(result["manifest_path"], "r", encoding="utf-8") as stream:
                manifest = json.load(stream)
            included_paths = {item["path"] for item in manifest["files"]}
            self.assertIn("src/main.py", included_paths)
            self.assertIn("src/token.py", included_paths)
            self.assertNotIn(".env", included_paths)
            self.assertNotIn(".env.staging", included_paths)
            self.assertNotIn("secrets.yaml", included_paths)
            self.assertNotIn("node_modules/dependency.js", included_paths)
            self.assertTrue(manifest["snapshot_is_secret_redacted"])

            with open(result["technical_notes_path"], "r", encoding="utf-8") as stream:
                notes = stream.read()
            self.assertIn("class Worker (line 3)", notes)
            self.assertIn("<REDACTED>", notes)
            self.assertNotIn("sk-this-value-must-never-reach-the-book", notes)
            self.assertNotIn("json-secret-must-not-leak", notes)
            self.assertNotIn("supersecretpw", notes)
            self.assertNotIn("AIzaSyA12345678901234567890123456789012", notes)

            # Verify sibling materials_dir (whose parent is tmpdir, ancestor of root) does not prune root/src
            sibling_result = prepare_codebase_materials(
                root, os.path.join(tmpdir, "sibling_raw_materials")
            )
            self.assertGreaterEqual(sibling_result["included_file_count"], 5)
            sanitized_source = os.path.join(
                output, "raw_materials", "source_code", "src", "main.py"
            )
            with open(sanitized_source, "r", encoding="utf-8") as stream:
                self.assertNotIn("sk-this-value-must-never-reach-the-book", stream.read())
            with open(source_path, "r", encoding="utf-8") as stream:
                self.assertIn("sk-this-value-must-never-reach-the-book", stream.read())

            with self.assertRaisesRegex(ValueError, "VCS metadata"):
                validate_codebase_output_workspace(
                    root, os.path.join(root, ".git", "book_output")
                )

    def test_pptx_slide_ingestion_preserves_grounding_notes_and_visuals(self):
        import base64

        from utils.diagram_plot_utils import _minimal_png_base64
        from utils.slide_ingestion import prepare_slide_materials

        slide_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:cSld><p:spTree>
    <p:sp><p:nvSpPr><p:cNvPr id="1" name="Heading"/><p:cNvSpPr/><p:nvPr><p:ph/></p:nvPr></p:nvSpPr>
      <p:txBody><a:p><a:r><a:t>Async Foundations</a:t></a:r></a:p></p:txBody></p:sp>
    <p:sp><p:nvSpPr><p:cNvPr id="2" name="Body"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
      <p:txBody><a:p><a:r><a:t>Tasks are scheduled cooperatively</a:t></a:r><a:br/><a:r><a:t>with backpressure</a:t></a:r></a:p></p:txBody></p:sp>
    <p:pic><p:blipFill><a:blip r:embed="rId2"/></p:blipFill></p:pic>
  </p:spTree></p:cSld>
</p:sld>"""
        rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart" Target="../charts/chart1.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>"""
        notes_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
  <p:cSld><p:spTree><p:sp>
    <p:nvSpPr><p:cNvPr id="1" name="Notes"/><p:cNvSpPr/><p:nvPr><p:ph type="body"/></p:nvPr></p:nvSpPr>
    <p:txBody><a:p><a:r><a:t>Compare a task switch with an OS thread switch.</a:t></a:r></a:p></p:txBody>
  </p:sp></p:spTree></p:cSld>
</p:notes>"""
        orientation_slide_xml = slide_xml.replace(
            "Async Foundations", "Course Orientation"
        ).replace(
            "Tasks are scheduled cooperatively", "How to use this course"
        ).replace(
            '<p:pic><p:blipFill><a:blip r:embed="rId2"/></p:blipFill></p:pic>',
            "",
        ).replace("<p:sld ", '<p:sld show="0" ', 1)
        layout_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:sldLayout xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:sp><p:nvSpPr><p:cNvPr id="1" name="Layout heading"/><p:cNvSpPr/><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr></p:sp>
    <p:sp><p:nvSpPr><p:cNvPr id="2" name="Footer"/><p:cNvSpPr/><p:nvPr><p:ph type="ftr"/></p:nvPr></p:nvSpPr></p:sp>
  </p:spTree></p:cSld>
</p:sldLayout>"""
        chart_xml = """<?xml version="1.0" encoding="UTF-8"?>
<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"
              xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
  <c:chart><c:title><c:tx><c:rich><a:p><a:r><a:t>Throughput</a:t></a:r></a:p></c:rich></c:tx></c:title>
    <c:plotArea><c:barChart><c:ser>
      <c:tx><c:strRef><c:strCache><c:pt idx="0"><c:v>workers</c:v></c:pt></c:strCache></c:strRef></c:tx>
      <c:cat><c:strRef><c:strCache><c:pt idx="0"><c:v></c:v></c:pt><c:pt idx="1"><c:v>2</c:v></c:pt></c:strCache></c:strRef></c:cat>
      <c:val><c:numRef><c:numCache><c:pt idx="0"><c:v>10</c:v></c:pt><c:pt idx="1"><c:v>19</c:v></c:pt></c:numCache></c:numRef></c:val>
    </c:ser></c:barChart></c:plotArea>
  </c:chart>
</c:chartSpace>"""
        presentation_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:sldIdLst><p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId1"/></p:sldIdLst>
</p:presentation>"""
        presentation_rels_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide2.xml"/>
</Relationships>"""

        with tempfile.TemporaryDirectory() as tmpdir:
            deck_path = os.path.join(tmpdir, "lecture.pptx")
            materials_dir = os.path.join(tmpdir, "generated", "raw_materials")
            with zipfile.ZipFile(deck_path, "w", zipfile.ZIP_DEFLATED) as package:
                package.writestr("ppt/slides/slide1.xml", slide_xml)
                package.writestr("ppt/slides/slide2.xml", orientation_slide_xml)
                package.writestr("ppt/slides/_rels/slide1.xml.rels", rels_xml)
                package.writestr("ppt/presentation.xml", presentation_xml)
                package.writestr(
                    "ppt/_rels/presentation.xml.rels", presentation_rels_xml
                )
                package.writestr("ppt/notesSlides/notesSlide1.xml", notes_xml)
                package.writestr("ppt/slideLayouts/slideLayout1.xml", layout_xml)
                package.writestr("ppt/charts/chart1.xml", chart_xml)
                package.writestr(
                    "ppt/media/image1.png",
                    base64.b64decode(_minimal_png_base64()),
                )

            result = prepare_slide_materials(
                deck_path,
                materials_dir,
                target_audience="Developers new to async programming",
                author_voice="Patient and conversational",
            )

            self.assertEqual(result["slide_count"], 2)
            self.assertEqual(result["included_slide_count"], 1)
            self.assertEqual(result["hidden_slide_count"], 1)
            self.assertEqual(result["extracted_figure_count"], 1)
            with open(result["manifest_path"], "r", encoding="utf-8") as stream:
                manifest = json.load(stream)
            self.assertEqual(manifest["slides"][0]["title"], "Course Orientation")
            self.assertTrue(manifest["slides"][0]["hidden"])
            self.assertFalse(manifest["slides"][0]["included_in_book"])
            self.assertEqual(manifest["slides"][1]["title"], "Async Foundations")
            self.assertEqual(
                manifest["slides"][1]["visible_text"][1],
                "Tasks are scheduled cooperatively with backpressure",
            )
            self.assertEqual(
                manifest["slides"][1]["chart_data"],
                ["Throughput — workers: (blank) = 10; 2 = 19"],
            )
            self.assertEqual(
                manifest["slides"][1]["speaker_notes"],
                "Compare a task switch with an OS thread switch.",
            )
            self.assertEqual(len(manifest["source_sha256"]), 64)
            self.assertTrue(
                os.path.exists(
                    os.path.join(materials_dir, manifest["preserved_source"])
                )
            )
            with open(result["proposal_path"], "r", encoding="utf-8") as stream:
                proposal = stream.read()
            self.assertIn("do not write a slide-by-slide transcript", proposal)
            self.assertIn("concrete analogies", proposal)
            self.assertNotIn("Course Orientation", proposal)
            with open(result["technical_notes_path"], "r", encoding="utf-8") as stream:
                notes = stream.read()
            self.assertIn("Tasks are scheduled cooperatively with backpressure", notes)
            self.assertIn("Compare a task switch", notes)
            self.assertIn("Hidden source slides excluded", notes)
            self.assertNotIn("How to use this course", notes)
            self.assertIn("figures/slide_002_visual_01.png", notes)

            with open(
                os.path.join(materials_dir, "figures", "info.json"),
                "r",
                encoding="utf-8",
            ) as stream:
                figure_info = json.load(stream)
            self.assertEqual(figure_info[0]["source_slide"], 2)
            self.assertEqual(figure_info[0]["generated_by"], "slide_ingestion")

    @unittest.skipUnless(
        importlib.util.find_spec("fitz"), "PyMuPDF is not installed"
    )
    def test_pdf_slide_ingestion_extracts_page_text_and_large_visual(self):
        import base64
        import fitz

        from utils.diagram_plot_utils import _minimal_png_base64
        from utils.slide_ingestion import prepare_slide_materials

        with tempfile.TemporaryDirectory() as tmpdir:
            deck_path = os.path.join(tmpdir, "lecture.pdf")
            document = fitz.open()
            page = document.new_page(width=800, height=450)
            page.insert_text((60, 60), "Event Loop Mental Model", fontsize=24)
            page.insert_text((60, 95), "One thread can coordinate many waiting tasks.")
            page.insert_image(
                fitz.Rect(60, 130, 500, 390),
                stream=base64.b64decode(_minimal_png_base64()),
            )
            vector_page = document.new_page(width=800, height=450)
            vector_page.insert_text((60, 60), "Vector-only request flow", fontsize=24)
            vector_page.draw_rect(fitz.Rect(60, 120, 220, 230))
            vector_page.draw_rect(fitz.Rect(320, 120, 480, 230))
            vector_page.draw_rect(fitz.Rect(580, 120, 740, 230))
            for offset in range(8):
                vector_page.draw_line(
                    fitz.Point(220 + offset, 175), fitz.Point(320 + offset, 175)
                )
            document.save(deck_path)
            document.close()

            result = prepare_slide_materials(
                deck_path, os.path.join(tmpdir, "generated", "raw_materials")
            )
            self.assertEqual(result["slide_count"], 2)
            self.assertEqual(result["extracted_figure_count"], 2)
            with open(result["manifest_path"], "r", encoding="utf-8") as stream:
                manifest = json.load(stream)
            self.assertEqual(manifest["source_type"], "pdf")
            self.assertIn(
                "Event Loop Mental Model", manifest["slides"][0]["visible_text"]
            )
            self.assertTrue(manifest["slides"][0]["figures"])
            self.assertTrue(manifest["slides"][1]["figures"])
            with open(
                os.path.join(tmpdir, "generated", "raw_materials", "figures", "info.json"),
                "r",
                encoding="utf-8",
            ) as stream:
                figure_info = json.load(stream)
            self.assertEqual(figure_info[1]["visual_kind"], "rendered_vector_slide")

    def test_pdf_slide_ingestion_reports_missing_pymupdf(self):
        from utils.slide_ingestion import _extract_pdf

        with patch.dict("sys.modules", {"pymupdf": None, "fitz": None}):
            with self.assertRaisesRegex(RuntimeError, "PyMuPDF is required"):
                _extract_pdf("missing.pdf", "unused-figures")

    def test_pdf_image_extraction_fast_path_and_cmyk_mask_order(self):
        from utils.slide_ingestion import _extract_pdf_image_bytes

        png_bytes = b"\x89PNG\r\n\x1a\nfixture"

        class FakeDocument:
            def __init__(self, colorspace):
                self.colorspace = colorspace

            def extract_image(self, _xref):
                return {
                    "image": png_bytes,
                    "colorspace": self.colorspace,
                    "cs-name": "DeviceRGB" if self.colorspace == 3 else "DeviceCMYK",
                }

        class ColorSpace:
            def __init__(self, components):
                self.n = components

        class FakePixmap:
            def __init__(self, components, payload):
                self.colorspace = ColorSpace(components)
                self.payload = payload

            def tobytes(self, _format):
                return self.payload

        class FastPathFitz:
            csRGB = object()

            @staticmethod
            def Pixmap(*_args):
                raise AssertionError("RGB fast path must not allocate a Pixmap")

        self.assertEqual(
            _extract_pdf_image_bytes(
                FakeDocument(3), FastPathFitz, (7, 0, 100, 100)
            ),
            png_bytes,
        )

        calls = []
        cmyk = FakePixmap(4, b"cmyk")
        rgb = FakePixmap(3, b"rgb")
        mask = FakePixmap(1, b"mask")
        combined = FakePixmap(3, b"combined")

        class MaskedFitz:
            csRGB = object()

            @staticmethod
            def Pixmap(*args):
                calls.append(args)
                if args == (document, 7):
                    return cmyk
                if args == (MaskedFitz.csRGB, cmyk):
                    return rgb
                if args == (document, 8):
                    return mask
                if args == (rgb, mask):
                    return combined
                raise AssertionError(f"Unexpected Pixmap call: {args}")

        document = FakeDocument(4)
        self.assertEqual(
            _extract_pdf_image_bytes(document, MaskedFitz, (7, 8, 100, 100)),
            b"combined",
        )
        self.assertEqual(calls[0], (document, 7))
        self.assertEqual(calls[1], (MaskedFitz.csRGB, cmyk))
        self.assertEqual(calls[2], (document, 8))
        self.assertEqual(calls[3], (rgb, mask))

    def test_pdf_slide_structure_code_tables_links_and_vector_filter(self):
        from types import SimpleNamespace
        from utils.slide_ingestion import (
            _build_notes,
            _detect_repeated_margin_texts,
            _extract_pdf_annotations,
            _extract_pdf_lines,
            _extract_pdf_links,
            _extract_pdf_tables,
            _has_meaningful_vector_diagram,
            _parse_pdf_page_text,
        )

        class FakePage:
            def __init__(self, page_num):
                self.page_num = page_num

            def get_text(self, mode="text"):
                if mode == "dict":
                    return {
                        "blocks": [
                            {
                                "type": 0,
                                "lines": [
                                    {
                                        "bbox": (40, 15, 300, 30),
                                        "spans": [
                                            {"text": "CS101 Async Systems", "size": 10.0, "font": "Helvetica", "flags": 0}
                                        ],
                                    },
                                    {
                                        "bbox": (40, 60, 500, 92),
                                        "spans": [
                                            {"text": f"Topic {self.page_num}: Structured Concurrency", "size": 24.0, "font": "Helvetica-Bold", "flags": 16}
                                        ],
                                    },
                                    {
                                        "bbox": (40, 130, 500, 146),
                                        "spans": [
                                            {"text": "TaskGroup bounds child lifetimes.", "size": 14.0, "font": "Helvetica", "flags": 0}
                                        ],
                                    },
                                    {
                                        "bbox": (60, 180, 320, 194),
                                        "spans": [
                                            {"text": "async with asyncio.TaskGroup() as tg:", "size": 12.0, "font": "Menlo", "flags": 8}
                                        ],
                                    },
                                    {
                                        "bbox": (88.8, 198, 320, 212),
                                        "spans": [
                                            {"text": "tg.create_task(fetch())", "size": 12.0, "font": "Menlo", "flags": 8}
                                        ],
                                    },
                                    {
                                        "bbox": (700, 415, 770, 430),
                                        "spans": [
                                            {"text": f"{self.page_num} / 3", "size": 9.0, "font": "Helvetica", "flags": 0}
                                        ],
                                    },
                                ],
                            }
                        ]
                    }
                return ""

            def find_tables(self):
                class FakeTable:
                    def extract(self):
                        return [["Tool", "Behavior"], ["gather", "Collects results"], ["TaskGroup", "Cancels siblings"]]

                return SimpleNamespace(tables=[FakeTable()])

            def annots(self):
                return [SimpleNamespace(info={"content": "Remind students about PEP 654."})]

            def get_links(self):
                return [
                    {"uri": "https://peps.python.org/pep-0654/"},
                    {"uri": "https://peps.python.org/pep-0654/"},
                    {"uri": "mailto:ignored@example.com"},
                ]

        pages = [FakePage(1), FakePage(2), FakePage(3)]
        pages_lines = [_extract_pdf_lines(p) for p in pages]
        repeated_margins = _detect_repeated_margin_texts(pages_lines, [450.0, 450.0, 450.0])
        self.assertIn("CS101 Async Systems", repeated_margins)

        title, visible_text, code_blocks = _parse_pdf_page_text(
            pages_lines[0], 450.0, 1, repeated_margins
        )
        self.assertEqual(title, "Topic 1: Structured Concurrency")
        self.assertNotIn("CS101 Async Systems", visible_text)
        self.assertNotIn("1 / 3", visible_text)
        self.assertEqual(len(code_blocks), 1)
        self.assertIn("async with asyncio.TaskGroup() as tg:\n    tg.create_task(fetch())", code_blocks[0])

        tables = _extract_pdf_tables(pages[0])
        self.assertEqual(len(tables), 1)
        self.assertIn("| Tool | Behavior |", tables[0])
        self.assertEqual(_extract_pdf_annotations(pages[0]), "Remind students about PEP 654.")
        self.assertEqual(_extract_pdf_links(pages[0]), ["https://peps.python.org/pep-0654/"])

        notes_md = _build_notes(
            [
                {
                    "slide_number": 1,
                    "source_locator": "page 1",
                    "title": title,
                    "included_in_book": True,
                    "visible_text": visible_text,
                    "code_blocks": code_blocks,
                    "tables": tables,
                    "links": ["https://peps.python.org/pep-0654/"],
                    "speaker_notes": "Remind students about PEP 654.",
                    "figures": [],
                }
            ]
        )
        self.assertIn("### Code snippets", notes_md)
        self.assertIn("    tg.create_task(fetch())", notes_md)
        self.assertIn("### Source links", notes_md)
        self.assertIn("https://peps.python.org/pep-0654/", notes_md)

        multiline_table = SimpleNamespace(
            extract=lambda: [["Column", "Meaning"], ["first\nline", "a | b"]]
        )
        pages[0].find_tables = lambda: SimpleNamespace(tables=[multiline_table])
        escaped_table = _extract_pdf_tables(pages[0])[0]
        self.assertIn("first<br>line", escaped_table)
        self.assertIn(r"a \| b", escaped_table)

        fenced_notes = _build_notes(
            [
                {
                    "slide_number": 1,
                    "source_locator": "page 1",
                    "title": "Fence safety",
                    "included_in_book": True,
                    "visible_text": [],
                    "code_blocks": ["print('```')"],
                    "figures": [],
                }
            ]
        )
        self.assertIn("````\nprint('```')\n````", fenced_notes)

        def make_rect(x0, y0, x1, y1):
            return SimpleNamespace(x0=x0, y0=y0, x1=x1, y1=y1)

        # Decorative theme chrome only -> should NOT trigger vector fallback
        theme_only_drawings = [
            {"rect": make_rect(0, 0, 800, 450), "items": [("re",)]},
            {"rect": make_rect(0, 0, 800, 40), "items": [("re",)] * 5},
            {"rect": make_rect(0, 410, 800, 450), "items": [("re",)] * 5},
            {"rect": make_rect(40, 100, 760, 102), "items": [("l",)]},
        ]
        self.assertFalse(
            _has_meaningful_vector_diagram(theme_only_drawings, 800.0, 450.0, visible_text)
        )

        # Real content-area architecture boxes & connectors -> SHOULD trigger vector fallback
        diagram_drawings = [
            {"rect": make_rect(80, 140, 220, 220), "items": [("re",), ("l",), ("l",)]},
            {"rect": make_rect(260, 140, 400, 220), "items": [("re",), ("l",), ("l",)]},
            {"rect": make_rect(440, 140, 580, 220), "items": [("re",), ("l",), ("l",)]},
            {"rect": make_rect(220, 175, 260, 185), "items": [("l",), ("l",)]},
        ]
        self.assertTrue(
            _has_meaningful_vector_diagram(diagram_drawings, 800.0, 450.0, visible_text)
        )

    def test_slide_ingestion_bounded_zip_reads_and_preflight_validation(self):
        from utils.path_security import (
            sanitize_slide_source_filename,
            validate_slide_output_workspace,
        )
        from utils.slide_ingestion import (
            _bounded_render_scale,
            _read_zip_member_bounded,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            archive_path = os.path.join(tmpdir, "bounded.zip")
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("large.bin", b"0123456789")
                archive.writestr("second.bin", b"abcdefghij")
            with zipfile.ZipFile(archive_path) as archive:
                with self.assertRaisesRegex(ValueError, "safety limit"):
                    _read_zip_member_bounded(archive, "large.bin", 5)
            with zipfile.ZipFile(archive_path) as archive, patch(
                "utils.slide_ingestion._MAX_ZIP_UNCOMPRESSED_BYTES", 15
            ):
                self.assertEqual(
                    _read_zip_member_bounded(archive, "large.bin", 10),
                    b"0123456789",
                )
                with self.assertRaisesRegex(ValueError, "cumulative safety limit"):
                    _read_zip_member_bounded(archive, "second.bin", 10)

            scale = _bounded_render_scale(100_000, 100_000)
            self.assertLessEqual(100_000 * scale, 4096)
            self.assertLessEqual((100_000 * scale) ** 2, 16 * 1024 * 1024)
            with self.assertRaisesRegex(ValueError, "too large"):
                _bounded_render_scale(100_000_000_000, 100_000_000_000)

            slide_path = os.path.join(tmpdir, "lecture.pptx")
            with open(slide_path, "wb") as stream:
                stream.write(b"PK\x03\x04")
            output_path = os.path.join(tmpdir, "output-file")
            with open(output_path, "w", encoding="utf-8") as stream:
                stream.write("not a directory")
            with self.assertRaisesRegex(ValueError, "not a directory"):
                validate_slide_output_workspace(slide_path, output_path)
            self.assertEqual(
                sanitize_slide_source_filename("../week03 async.pptx"),
                "week03_async.pptx",
            )




class TestReviewFixesAndSecurityHardening(unittest.TestCase):
    def test_finding1_cli_exits_nonzero_on_failure_and_passes_all_args(self):
        import book_writing_cli

        with tempfile.TemporaryDirectory() as tmpdir:
            raw_dir = _write_test_raw_materials(tmpdir)
            out_dir = os.path.join(tmpdir, "out_emit")

            # 1. --emit_workflow_only exits 0 and forwards all CLI options
            rc = book_writing_cli.main(
                [
                    "--raw_materials_dir",
                    raw_dir,
                    "--output_dir",
                    out_dir,
                    "--reflection_model_name",
                    "pro",
                    "--plotting_model_name",
                    "flash",
                    "--image_model_name",
                    "image-generator",
                    "--plotting_max_critic_rounds",
                    "4",
                    "--max_reflections",
                    "5",
                    "--emit_workflow_only",
                ]
            )
            self.assertEqual(rc, 0)
            payload_path = os.path.join(out_dir, "agy_run_workflow_payload.json")
            self.assertTrue(os.path.exists(payload_path))
            with open(payload_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            wf_args = payload["Args"]
            self.assertEqual(wf_args["reflection_model_name"], "pro")
            self.assertEqual(wf_args["plotting_model_name"], "flash")
            self.assertEqual(wf_args["image_model_name"], "image-generator")
            self.assertEqual(wf_args["plotting_max_critic_rounds"], 4)
            self.assertEqual(wf_args["max_reflections"], 5)
            self.assertEqual(wf_args["visual_density"], "high")
            self.assertEqual(payload["ScriptPath"], "workflows/book_orchestra_workflow.py")

            # 2. When no runner is available and --emit_workflow_only is NOT set, CLI exits 1
            out_fail = os.path.join(tmpdir, "out_fail")
            with (
                patch("utils.agent_runtime_utils.get_antigravity_agent_runner", return_value=None),
                patch("utils.agent_runtime_utils.enable_agy_cli_runner", return_value=False),
            ):
                with self.assertRaises(SystemExit) as cm:
                    book_writing_cli.main(
                        [
                            "--raw_materials_dir",
                            raw_dir,
                            "--output_dir",
                            out_fail,
                        ]
                    )
                self.assertEqual(cm.exception.code, 1)

            # 3. When unified engine fails, CLI exits 1
            out_fail2 = os.path.join(tmpdir, "out_fail2")
            with (
                patch("utils.agent_runtime_utils.get_antigravity_agent_runner", return_value=lambda *a, **k: "{}"),
                patch("methods.agy_workflow_runner.run_book_orchestra_sync", side_effect=RuntimeError("boom")),
            ):
                with self.assertRaises(SystemExit) as cm2:
                    book_writing_cli.main(
                        [
                            "--raw_materials_dir",
                            raw_dir,
                            "--output_dir",
                            out_fail2,
                        ]
                    )
                self.assertEqual(cm2.exception.code, 1)

    def test_finding2_plot_code_ast_and_subprocess_sandbox(self):
        from utils.diagram_plot_utils import (
            UnsafePlotCodeError,
            validate_plot_code_ast,
            execute_plot_code_worker,
        )

        # Malicious snippets (including NumPy & Matplotlib file I/O bypasses) must be rejected
        malicious_snippets = [
            "import os\nos.system('id')",
            "import subprocess\nsubprocess.Popen(['ls'])",
            "open('/etc/passwd').read()",
            "__import__('os').listdir('.')",
            "().__class__.__base__.__subclasses__()",
            "import matplotlib.pyplot as plt\nplt.savefig('/tmp/evil.png')",
            "import numpy as np\nnp.fromfile('/etc/passwd', dtype=np.uint8)",
            "import numpy as np\nnp.load('/tmp/evil.npy')",
            "import numpy as np\nnp.save('/tmp/evil.npy', np.zeros(4))",
            "import numpy as np\nnp.savetxt('/tmp/evil.txt', np.zeros(4))",
            "import numpy as np\nnp.zeros(4).tofile('/tmp/evil.bin')",
        ]
        for snippet in malicious_snippets:
            with self.assertRaises(UnsafePlotCodeError, msg=f"Snippet should fail AST check: {snippet}"):
                validate_plot_code_ast(snippet)
            res = execute_plot_code_worker(snippet)
            self.assertIsNone(res)

        # Valid matplotlib snippet should execute cleanly inside isolated subprocess
        valid_snippet = """
import matplotlib.pyplot as plt
import numpy as np

x = np.array([1, 2, 3, 4])
y = np.array([10, 20, 25, 30])
fig, ax = plt.subplots(figsize=(4, 3))
ax.plot(x, y, label='Throughput')
ax.legend()
"""
        tree = validate_plot_code_ast(valid_snippet)
        self.assertIsNotNone(tree)
        res = execute_plot_code_worker(valid_snippet)
        self.assertIsNotNone(res)
        self.assertTrue(len(res) > 100)

    def test_finding3_reference_verifier_cutoff_identifiers_and_bibtex_types(self):
        from utils.reference_verifier import (
            is_reference_before_cutoff,
            has_verifiable_identifier_or_grounding,
            infer_bibtex_entry_type,
            format_bibtex_entry,
        )

        # 1. Valid conference paper with DOI before cutoff
        c_paper = {
            "citation_key": "Kwon2023PagedAttention",
            "title": "Efficient Memory Management for Large Language Model Serving with PagedAttention",
            "authors": ["Woosuk Kwon", "Zhuohan Li"],
            "year": 2023,
            "venue": "ACM SOSP Conference",
            "doi": "10.1145/3600006.3613165",
            "entry_type": "inproceedings",
        }
        self.assertTrue(is_reference_before_cutoff(c_paper, "2026-11"))
        ok, src = has_verifiable_identifier_or_grounding(c_paper)
        self.assertTrue(ok)
        self.assertEqual(src, "doi:10.1145/3600006.3613165")
        self.assertEqual(infer_bibtex_entry_type(c_paper), "inproceedings")
        bib_paper = format_bibtex_entry(c_paper)
        self.assertIn("@inproceedings{Kwon2023PagedAttention,", bib_paper)
        self.assertIn("doi={10.1145/3600006.3613165}", bib_paper)

        # 2. Valid RFC standard -> @techreport
        c_rfc = {
            "citation_key": "Bishop2022HTTP3",
            "title": "RFC 9114: HTTP/3",
            "authors": ["Mike Bishop"],
            "year": 2022,
            "venue": "IETF",
            "rfc_number": "RFC 9114",
            "url": "https://www.rfc-editor.org/rfc/rfc9114",
        }
        self.assertTrue(is_reference_before_cutoff(c_rfc, "2026-11"))
        self.assertTrue(has_verifiable_identifier_or_grounding(c_rfc)[0])
        self.assertEqual(infer_bibtex_entry_type(c_rfc), "techreport")
        self.assertIn("@techreport{Bishop2022HTTP3,", format_bibtex_entry(c_rfc))

        # 3. Valid engineering book with ISBN -> @book
        c_book = {
            "citation_key": "Kleppmann2017DDIA",
            "title": "Designing Data-Intensive Applications",
            "authors": ["Martin Kleppmann"],
            "year": 2017,
            "venue": "O'Reilly Media",
            "isbn": "978-1449373320",
        }
        self.assertTrue(is_reference_before_cutoff(c_book, "2026-11"))
        self.assertTrue(has_verifiable_identifier_or_grounding(c_book)[0])
        self.assertEqual(infer_bibtex_entry_type(c_book), "book")
        bib_book = format_bibtex_entry(c_book)
        self.assertIn("@book{Kleppmann2017DDIA,", bib_book)
        self.assertIn("isbn={978-1449373320}", bib_book)

        # 4. Future reference after cutoff (2028 > 2026-11) -> MUST be rejected
        c_future = {
            "title": "Future Quantum GPU Interconnects",
            "authors": ["Jane Doe"],
            "year": 2028,
            "doi": "10.1145/9999999.9999999",
        }
        self.assertFalse(is_reference_before_cutoff(c_future, "2026-11"))

        # 5. Unverified hallucinated reference (no DOI/arXiv/RFC/ISBN/URL and not in source notes) -> MUST be rejected
        c_hallucinated = {
            "title": "Totally Hallucinated Paper With No Identifier",
            "authors": ["Imaginary Author"],
            "year": 2024,
            "venue": "FakeConf",
        }
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                c_hallucinated, grounding_text="AtlasGW builds on PagedAttention."
            )[0]
        )

        # 5b. Fake/reserved DOIs, fake/invalid URLs, invalid ISBN checksums, and author-surname-only matches MUST be rejected
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                {"title": "Fake DOI Record", "year": 2024, "doi": "10.9999/not-a-real-record"}
            )[0]
        )
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                {"title": "Fake URL Record", "year": 2024, "url": "https://fake.invalid.example/item"}
            )[0]
        )
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                {"title": "Bad ISBN Checksum Book", "year": 2020, "isbn": "978-1449373329"}
            )[0]
        )
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                {
                    "title": "Completely Unrelated Fake Title",
                    "year": 2023,
                    "doi": "10.1145/3600006.3613165",
                }
            )[0]
        )
        # Author surname ("Kleppmann") appearing in notes without the book's actual title must NOT pass
        self.assertFalse(
            has_verifiable_identifier_or_grounding(
                {
                    "title": "Invented Nonexistent Book By Kleppmann",
                    "authors": ["Martin Kleppmann"],
                    "year": 2024,
                },
                grounding_text="As Kleppmann discussed in distributed systems.",
            )[0]
        )


class TestProductionHardeningReview(unittest.TestCase):

    def test_2_workspace_overlap_and_marker_protection(self):
        from utils.path_security import prepare_safe_output_workspace

        with tempfile.TemporaryDirectory() as tmpdir:
            # Case A: input raw_materials lives inside output/raw_materials/book1 while output_dir=output
            out_dir = os.path.join(tmpdir, "output")
            nested_raw = os.path.join(out_dir, "raw_materials", "book1")
            os.makedirs(nested_raw, exist_ok=True)
            marker_file = os.path.join(nested_raw, "keep_me.md")
            with open(marker_file, "w", encoding="utf-8") as f:
                f.write("important proposal")

            with self.assertRaises(ValueError):
                prepare_safe_output_workspace(nested_raw, out_dir)
            # Source file MUST remain untouched!
            self.assertTrue(os.path.exists(marker_file))

            # Case B: unmanaged pre-existing output/raw_materials without BookOrchestra marker must NOT be deleted
            separate_raw = os.path.join(tmpdir, "raw_src")
            os.makedirs(separate_raw, exist_ok=True)
            with open(os.path.join(separate_raw, "book_proposal.md"), "w", encoding="utf-8") as f:
                f.write("new proposal")
            unmanaged_target = os.path.join(out_dir, "raw_materials")
            os.makedirs(unmanaged_target, exist_ok=True)
            with open(os.path.join(unmanaged_target, "user_owned.txt"), "w", encoding="utf-8") as f:
                f.write("do not wipe me")

            with self.assertRaises(ValueError):
                prepare_safe_output_workspace(separate_raw, out_dir)
            self.assertTrue(os.path.exists(os.path.join(unmanaged_target, "user_owned.txt")))

    def test_3_path_traversal_upload_and_image_agent_hardening(self):
        import base64
        from utils.path_security import (
            detect_media_format,
            resolve_safe_child_path,
            sanitize_slug,
            sanitize_upload_filename,
        )

        # Slug sanitization blocks ../../outside
        slug = sanitize_slug("../../etc/passwd")
        self.assertRegex(slug, r"^[a-z0-9_-]+$")
        self.assertNotIn("..", slug)
        self.assertNotIn("/", slug)

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                resolve_safe_child_path(tmpdir, "../../escape.jpg")

            safe_name, ext = sanitize_upload_filename("../../../evil/../diagram.png")
            self.assertTrue(safe_name.endswith(".png"))
            self.assertNotIn("..", safe_name)
            self.assertNotIn("/", safe_name)

        # Image magic bytes detection rejects fake HTML/text disguised as PNG
        self.assertIsNone(detect_media_format(b"not really a png file"))
        from utils.agent_runtime_utils import _fallback_diagram_png_base64

        valid_png = base64.b64decode(_fallback_diagram_png_base64(width=16, height=16))
        self.assertEqual(detect_media_format(valid_png), ".png")

    def test_4_ssrf_blocking_private_metadata_and_redirects(self):
        from utils.reference_verifier import (
            _SSRFGuardedRedirectHandler,
            is_safe_authoritative_url,
        )
        import urllib.error
        import urllib.request

        ssrf_targets = [
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/admin",
            "http://192.168.1.10/internal",
            "http://127.0.0.1:8080/",
            "http://[::1]/",
            "http://localhost/secret",
        ]
        for bad_url in ssrf_targets:
            self.assertFalse(
                is_safe_authoritative_url(bad_url),
                f"SSRF target must be rejected: {bad_url}",
            )

        # Redirect handler blocks redirect to link-local / private IP
        handler = _SSRFGuardedRedirectHandler()
        req = urllib.request.Request("https://arxiv.org/abs/2309.06180")
        with self.assertRaises(urllib.error.URLError):
            handler.redirect_request(
                req, None, 302, "Found", {}, "http://169.254.169.254/latest/meta-data/"
            )


    def test_visual_density_coverage_and_user_figure_catalog(self):
        import base64
        from methods.agy_workflow_runner import (
            _catalog_user_figures,
            _ensure_visual_coverage,
        )
        from utils.diagram_plot_utils import _minimal_png_base64

        outline = {
            "plotting_plan": [],
            "section_plan": [
                {
                    "section_title": "Concurrency Mental Models",
                    "learning_objectives": ["Distinguish task and stream lifecycles"],
                    "subsections": [
                        {"subsection_title": "Task creation"},
                        {"subsection_title": "Cancellation and cleanup"},
                    ],
                },
                {"section_title": "Appendix: Commands"},
            ],
        }
        enriched = _ensure_visual_coverage(outline, "high")
        self.assertEqual(len(enriched["plotting_plan"]), 2)
        self.assertTrue(
            all(
                item["chapter_title"] == "Concurrency Mental Models"
                and item["plot_type"] == "diagram"
                and item["pedagogical_purpose"]
                for item in enriched["plotting_plan"]
            )
        )

        with tempfile.TemporaryDirectory() as figures_dir:
            figure_name = "task-lifecycle.png"
            with open(os.path.join(figures_dir, figure_name), "wb") as image_file:
                image_file.write(base64.b64decode(_minimal_png_base64()))
            with open(
                os.path.join(figures_dir, "info.json"), "w", encoding="utf-8"
            ) as metadata_file:
                json.dump(
                    [
                        {
                            "name": figure_name,
                            "caption": "Task lifecycle and cancellation boundaries",
                            "chapter_title": "Concurrency Mental Models",
                        }
                    ],
                    metadata_file,
                )

            catalog = _catalog_user_figures(figures_dir)
            self.assertEqual(len(catalog), 1)
            self.assertEqual(catalog[0]["generated_by"], "user")
            self.assertEqual(catalog[0]["status"], "ready")
            self.assertEqual(
                catalog[0]["caption"], "Task lifecycle and cancellation boundaries"
            )


    def test_7_image_generator_contract_security_and_plot_fallback(self):
        from utils.diagram_plot_utils import (
            UnsafePlotCodeError,
            validate_plot_code_ast,
        )
        from utils.path_security import extract_safe_generated_image_bytes

        # 1. `from __future__ import annotations` is allowed; other __future__ or os imports blocked
        self.assertIsNotNone(
            validate_plot_code_ast(
                "from __future__ import annotations\nimport matplotlib.pyplot as plt\nplt.plot([1,2],[3,4])\n"
            )
        )
        with self.assertRaises(UnsafePlotCodeError):
            validate_plot_code_ast("from __future__ import braces\n")

        # 2. extract_safe_generated_image_bytes accepts trusted <brain_dir>/<uuid>/<file>.jpg
        #    and rejects arbitrary host paths, nested .system_generated, and escaping symlinks.
        fake_jpeg = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01" + (b"\x00" * 64)
        with tempfile.TemporaryDirectory() as tmpdir:
            figures_dir = os.path.join(tmpdir, "figures")
            brain_dir = os.path.join(tmpdir, "brain")
            conv_uuid = "3203d54d-f661-488c-8a84-269c35f139f9"
            conv_dir = os.path.join(brain_dir, conv_uuid)
            nested_dir = os.path.join(conv_dir, ".system_generated")
            outside_dir = os.path.join(tmpdir, "outside")
            for d in (figures_dir, conv_dir, nested_dir, outside_dir):
                os.makedirs(d, exist_ok=True)

            valid_brain_img = os.path.join(conv_dir, "diagram_12345.jpg")
            with open(valid_brain_img, "wb") as f:
                f.write(fake_jpeg)

            nested_img = os.path.join(nested_dir, "internal.jpg")
            with open(nested_img, "wb") as f:
                f.write(fake_jpeg)

            outside_img = os.path.join(outside_dir, "secret.jpg")
            with open(outside_img, "wb") as f:
                f.write(fake_jpeg)

            symlink_escape = os.path.join(conv_dir, "link.jpg")
            os.symlink(outside_img, symlink_escape)

            # Accepted: dict {"image_path": ...}
            data, fmt = extract_safe_generated_image_bytes(
                {"image_path": valid_brain_img, "error": ""},
                figures_dir=figures_dir,
                brain_dir=brain_dir,
            )
            self.assertEqual(data, fake_jpeg)
            self.assertEqual(fmt, ".jpg")

            # Accepted: prose + backticks (real image-generator output style)
            data2, fmt2 = extract_safe_generated_image_bytes(
                f"Generated diagram saved at `{valid_brain_img}` — crisp white background.",
                figures_dir=figures_dir,
                brain_dir=brain_dir,
            )
            self.assertEqual(data2, fake_jpeg)
            self.assertEqual(fmt2, ".jpg")

            # Rejected: outside host path, nested .system_generated, symlink escape, /etc/hosts
            for untrusted in (outside_img, nested_img, symlink_escape, "/etc/hosts"):
                bad_data, bad_fmt = extract_safe_generated_image_bytes(
                    {"image_path": untrusted},
                    figures_dir=figures_dir,
                    brain_dir=brain_dir,
                )
                self.assertIsNone(bad_data, f"Untrusted path must be rejected: {untrusted}")
                self.assertIsNone(bad_fmt)


class TestAsciiDocBookOrchestraWorkflow(unittest.TestCase):
    def test_asciidoc_templates_and_validators(self):
        from utils.asciidoc_utils import (
            audit_and_clean_adoc_citations,
            validate_asciidoc_syntax,
        )

        ok, issues = validate_asciidoc_syntax(
            "= Portable Book\nAuthor\n:doctype: book\n:sectnums:\n\n== Chapter 1\nText.\n"
        )
        self.assertTrue(ok, f"Portable AsciiDoc manuscript invalid: {issues}")

        # Catch unclosed block and leaked LaTeX
        bad_ok, bad_issues = validate_asciidoc_syntax(
            "= Title\n\n== Ch1\n\n[source,python]\n----\nprint(1)\n\\documentclass{book}\n"
        )
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_issues), 2)

        # Citation auditing preserves internal anchors, drops unverified, builds [bibliography]
        sample = (
            "= Book\n\n== Ch1\n[[sec-intro]]\n\n"
            "See <<sec-intro>>, <<Kwon2023>>, and <<Fake2099>>.\n"
        )
        cleaned, removed = audit_and_clean_adoc_citations(
            sample,
            {"Kwon2023"},
            {"Kwon2023": {"authors": ["Woosuk Kwon"], "year": 2023, "title": "vLLM", "venue": "SOSP"}},
        )
        self.assertEqual(removed, ["Fake2099"])
        self.assertIn("<<sec-intro>>", cleaned)
        self.assertIn("<<Kwon2023>>", cleaned)
        self.assertNotIn("<<Fake2099>>", cleaned)
        self.assertIn("[bibliography]", cleaned)
        self.assertIn("[[[Kwon2023]]]", cleaned)

    def test_direct_paper_workflow_injects_prerequisite_graph_and_provenance(self):
        import asyncio

        from methods.agy_workflow_runner import run_book_orchestra_workflow

        paper_pages = [
            """Reliable Attention
Abstract
We bound memory while preserving attention quality.
1 Introduction
Reliable attention systems must balance memory capacity, latency, and quality under
changing sequence lengths. This paper states explicit assumptions and evaluates them.
2 Method
y = attention(x)
(1)
3 Experiments
The evaluation compares bounded and unbounded caches with identical workloads.
4 Limitations
The workload is synthetic and the conclusions may not transfer to every deployment.
References
"""
        ]

        def fake_phase(_name):
            pass

        def fake_log(*_args):
            pass

        async def fake_agent(prompt, schema=None, role="", model="inherit", **_kwargs):
            if "Book Blueprint" in role:
                return {
                    "book_metadata": {"title": "Understanding Reliable Attention"},
                    "plotting_plan": [],
                    "intro_related_work_plan": {
                        "introduction_strategy": {"search_directions": []},
                        "related_work_strategy": {"subsections": []},
                    },
                    "section_plan": [
                        {
                            "section_title": "From Foundations to Reliable Attention",
                            "subsections": [],
                        }
                    ],
                }
            if isinstance(schema, dict) and "candidates" in schema.get("properties", {}):
                return {"section_name": "paper", "candidates": []}
            return "{}"

        async def fake_parallel(items, fn):
            return [await fn(item) for item in items]

        async def fake_pipeline(items, fn):
            return [await fn(item) for item in items]

        with tempfile.TemporaryDirectory() as tmpdir:
            paper_path = os.path.join(tmpdir, "paper.pdf")
            output_dir = os.path.join(tmpdir, "paper_book")
            with open(paper_path, "wb") as stream:
                stream.write(b"%PDF-1.7\nworkflow fixture")

            with (
                patch(
                    "utils.paper_ingestion._extract_pdf_pages",
                    return_value=paper_pages,
                ),
                patch(
                    "methods.agy_workflow_runner._run_asciidoc_authoring_and_qa",
                    new_callable=AsyncMock,
                    return_value={"status": "success"},
                ) as mocked_authoring,
            ):
                result = asyncio.run(
                    run_book_orchestra_workflow(
                        workflow_args={
                            "paper_file": paper_path,
                            "output_dir": output_dir,
                            "use_plotting": False,
                            "max_reflections": 0,
                        },
                        phase_fn=fake_phase,
                        log_fn=fake_log,
                        agent_fn=fake_agent,
                        parallel_fn=fake_parallel,
                        pipeline_fn=fake_pipeline,
                    )
                )

            self.assertEqual(result["status"], "success")
            call_args = mocked_authoring.await_args.kwargs
            self.assertEqual(call_args["source_input_type"], "research-paper")
            self.assertTrue(call_args["paper_source_manifest"])
            self.assertIn("Target-paper provenance", call_args["paper_source_context"])
            self.assertIn("prerequisite_graph", call_args["outline"])
            self.assertTrue(
                os.path.isfile(os.path.join(output_dir, "prerequisite_graph.json"))
            )
            with open(
                os.path.join(output_dir, "prerequisite_graph.json"),
                "r",
                encoding="utf-8",
            ) as stream:
                graph = json.load(stream)
            self.assertTrue(any(node["id"] == "target-paper" for node in graph["nodes"]))
            for artifact in (
                "claims_and_assumptions.json",
                "equation_prerequisites.json",
                "prior_work_lineage.json",
                "experiment_reproduction_plan.json",
            ):
                self.assertTrue(os.path.isfile(os.path.join(output_dir, artifact)))
            with open(
                os.path.join(output_dir, "prior_work_lineage.json"),
                "r",
                encoding="utf-8",
            ) as stream:
                lineage = json.load(stream)
            self.assertEqual(lineage["schema_version"], 2)
            self.assertIn("proposed_semantic_lineage", lineage)

    def test_antigravity_run_workflow_asciidoc_default_end_to_end(self):
        import asyncio
        from methods.agy_workflow_runner import run_book_orchestra_workflow
        from utils.asciidoc_utils import validate_asciidoc_syntax

        sample_adoc = (
            "= Distributed LLM Inference in Practice\n"
            "BookOrchestra Editorial Team\n"
            ":doctype: book\n"
            ":toc: left\n"
            ":sectnums:\n"
            ":stem: latexmath\n"
            ":imagesdir: figures\n\n"
            "[preface]\n"
            "== Preface\n\n"
            "A practical AsciiDoc-first systems engineering book.\n\n"
            "== Chapter 1: KV-Cache Memory Architecture\n"
            "[[ch-kv-cache]]\n\n"
            ".Chapter Learning Objectives\n"
            "****\n"
            "* Understand paged KV-cache memory fragmentation.\n"
            "****\n\n"
            "See <<Kwon2023EfficientMemory>> for PagedAttention design.\n\n"
            "[source,python]\n"
            "----\n"
            "def kv_bytes(tokens: int, layers: int) -> int:\n"
            "    return tokens * layers * 4096\n"
            "----\n\n"
            ".Active Output & Ultralearning Check\n"
            "****\n"
            "1. *Predict Before Running*: Estimate memory for 4096 tokens.\n"
            "****\n\n"
            "== Chapter 2: Continuous Batching & Backpressure\n"
            "[[ch-batching]]\n\n"
            "Refer back to <<ch-kv-cache>> for memory bounds.\n"
        )

        phases_visited = []

        def fake_phase(name):
            phases_visited.append(name)

        def fake_log(*_args):
            pass

        async def fake_agent(prompt, schema=None, role="", model="inherit", **_kwargs):
            if "Book Blueprint" in role or (isinstance(schema, dict) and "section_plan" in schema.get("properties", {})):
                return {
                    "book_metadata": {"title": "Distributed LLM Inference in Practice"},
                    "plotting_plan": [],
                    "intro_related_work_plan": {"section_title": "Preface"},
                    "section_plan": [
                        {
                            "section_title": "Chapter 1: KV-Cache Memory Architecture",
                            "subsections": [{"subsection_title": "PagedAttention", "citation_hints": ["Kwon (Efficient Memory Management)"]}],
                        }
                    ],
                }
            if isinstance(schema, dict) and "candidates" in schema.get("properties", {}):
                return {
                    "section_name": "Chapter 1",
                    "candidates": [
                        {
                            "title": "Efficient Memory Management for Large Language Model Serving with PagedAttention",
                            "year": 2023,
                            "authors": ["Woosuk Kwon", "Zhuohan Li"],
                            "venue": "SOSP",
                            "arxiv_id": "2309.06180",
                            "reason": "Core PagedAttention reference",
                            "summary": "Introduces PagedAttention for KV-cache management.",
                        }
                    ],
                }
            if isinstance(schema, dict) and "Overall" in schema.get("properties", {}):
                score = 8 if "(v0)" in role else 9
                return {
                    "Summary": "Solid AsciiDoc technical book.",
                    "Strengths": ["Clear mental models"],
                    "Weaknesses": ["Add one concrete sizing example"],
                    "Technical_Depth": score,
                    "Practical_Utility": score,
                    "Code_and_Architecture_Quality": score,
                    "Pedagogical_Clarity": score,
                    "Structural_Coherence": score,
                    "Editorial_Polish": score,
                    "Voice_Fidelity": score,
                    "Readability": score,
                    "Warmth": score,
                    "Questions": [],
                    "Limitations": [],
                    "Overall": score,
                    "Confidence": 4,
                    "Decision": "Accept",
                }
            if isinstance(schema, dict) and "asciidoc" in schema.get("properties", {}):
                return {
                    "worklog": {"addressed_weaknesses": ["Added sizing note"], "integrated_answers": [], "actions_taken": ["Expanded Ch1"]},
                    "asciidoc": sample_adoc + "\n[NOTE]\n====\nAdded sizing note.\n====\n",
                }
            return f"```asciidoc\n{sample_adoc}\n```"

        async def fake_parallel(items, fn):
            return [await fn(it) for it in items]

        async def fake_pipeline(items, fn):
            return [await fn(it) for it in items]

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "book_out_adoc")
            raw_dir = _write_test_raw_materials(tmpdir)
            # Intentionally omit `output_format` to prove AsciiDoc is the default!
            res = asyncio.run(
                run_book_orchestra_workflow(
                    workflow_args={
                        "raw_materials_dir": raw_dir,
                        "output_dir": out_dir,
                        "use_plotting": False,
                        "max_reflections": 1,
                    },
                    phase_fn=fake_phase,
                    log_fn=fake_log,
                    agent_fn=fake_agent,
                    parallel_fn=fake_parallel,
                    pipeline_fn=fake_pipeline,
                )
            )
            self.assertEqual(res["output_format"], "asciidoc")
            self.assertEqual(len(phases_visited), 4)
            self.assertTrue(os.path.isfile(res["final_book_adoc"]))
            # No Markdown export when writing AsciiDoc!
            self.assertFalse(os.path.exists(os.path.join(out_dir, "final_book.md")))
            with open(res["build_manifest"], "r", encoding="utf-8") as mf:
                manifest = json.load(mf)
            self.assertEqual(manifest["output_format"], "asciidoc")
            self.assertFalse(manifest["markdown_exported"])
            self.assertEqual(manifest["final_book_adoc"], "final_book.adoc")
            self.assertEqual(manifest["render_mode"], "external-asciidoc-typst")

            with open(res["final_book_adoc"], "r", encoding="utf-8") as af:
                ok, issues = validate_asciidoc_syntax(af.read())
            self.assertTrue(ok, issues)

            self.assertIsNone(res["final_book_html"])
            self.assertIsNone(res["final_book_pdf"])
            self.assertGreaterEqual(len(res["chapters"]), 2)
            self.assertTrue(all(p.endswith(".adoc") for p in res["chapters"]))


if __name__ == "__main__":
    unittest.main()
