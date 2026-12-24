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

import argparse
import sys
import os
import tempfile
from datetime import datetime


def build_arg_parser(default_description: str = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=default_description
        or "CLI for generating a technical IT/engineering book using BookOrchestra."
    )

    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--raw_materials_dir",
        help="Directory containing raw book materials (book_proposal.md / idea_sparse.md and technical_notes.md / experimental_log.md).",
    )
    source_group.add_argument(
        "--slides_file",
        help="Lecture slides to turn into a friendly explanatory book (.pptx or slide .pdf).",
    )
    source_group.add_argument(
        "--codebase_dir",
        help="Local project/repository directory to turn into a code-grounded explanatory book.",
    )
    source_group.add_argument(
        "--paper_file",
        help="Research-paper PDF to turn into a prerequisite-first background and reading book.",
    )
    source_group.add_argument(
        "--paper_id",
        help="Modern arXiv identifier such as 'arXiv:2309.06180'; downloads the public PDF safely.",
    )
    parser.add_argument(
        "--paper_figure_license_manifest",
        default=None,
        help="Optional JSON approval manifest for explicitly licensed source figures.",
    )
    parser.add_argument(
        "--output_dir",
        default=None,
        help="Directory to output the generated book. If omitted, an automatic timestamped folder is created.",
    )
    parser.add_argument(
        "--proposal_filename",
        "--idea_filename",
        dest="proposal_filename",
        default="book_proposal.md",
        help="Filename of the book proposal/vision document within raw_materials. Falls back to idea_sparse.md / idea.md automatically.",
    )
    parser.add_argument(
        "--technical_notes_filename",
        "--experimental_log_filename",
        dest="technical_notes_filename",
        default="technical_notes.md",
        help="Filename of the technical notes / benchmarks / code specs document within raw_materials. Falls back to experimental_log.md automatically.",
    )
    parser.add_argument(
        "--target_audience",
        default="Senior Software & Systems Engineers",
        help="Target reader persona for calibration (e.g., 'Senior Software & Systems Engineers', 'Staff Platform Architects').",
    )
    parser.add_argument(
        "--book_style",
        default="Practical Architecture & Production Engineering",
        help="Editorial and pedagogical style (e.g., 'Practical Architecture & Production Engineering', 'Project-Based Hands-On', 'Deep Systems Reference').",
    )
    parser.add_argument(
        "--author_voice",
        default=(
            "Derive and preserve the proposal's own voice; use a warm, exploratory, "
            "reader-facing engineering narrative with concrete examples and varied pacing."
        ),
        help="Binding prose voice contract. The proposal remains the primary source of truth.",
    )
    parser.add_argument(
        "--writer_model_name",
        default="inherit",
        help="Antigravity model tier for blueprint and chapter writing agents ('inherit', 'pro', 'flash', 'flash_lite'; default: 'inherit', best with Gemini 4 Neon).",
    )
    parser.add_argument(
        "--reflection_model_name",
        default="pro",
        help="Antigravity model tier for the 3-Persona Editorial Review Board and refinement agents (default: 'pro').",
    )
    parser.add_argument(
        "--research_cutoff",
        default=None,
        help="Year-Month cutoff date for technical reference research (e.g., 2026-11). Defaults to current Year-Month.",
    )
    parser.add_argument(
        "--use_plotting",
        type=lambda x: (str(x).lower() in ["true", "1", "yes"]),
        default=True,
        help="Enable Technical Illustration & Benchmark Plotting agent workflow (default: True).",
    )
    parser.add_argument(
        "--visual_density",
        choices=("minimal", "balanced", "high"),
        default="high",
        help="Teaching-visual coverage: minimal, balanced (>=1 per substantive chapter), or high (>=2; default).",
    )
    parser.add_argument(
        "--plotting_model_name",
        default="flash",
        help="Antigravity model tier for the technical diagram & plotting agent (default: 'flash').",
    )
    parser.add_argument(
        "--image_model_name",
        default="image-generator",
        help="Antigravity subagent or model for architecture diagrams.",
    )
    parser.add_argument(
        "--plotting_max_critic_rounds",
        type=int,
        default=3,
        help="Maximum rounds of visual QA critic self-correction.",
    )
    parser.add_argument(
        "--max_reflections",
        type=int,
        default=2,
        help="Maximum number of 3-Persona Editorial Review Board refinement rounds.",
    )
    parser.add_argument(
        "--strict_asciidoc",
        action="store_true",
        help="Require the final AsciiDoc manuscript syntax quality gate to pass.",
    )
    parser.add_argument(
        "--emit_workflow_only",
        action="store_true",
        help="Write the Antigravity run_workflow payload JSON to output_dir and exit.",
    )
    return parser


def main(argv=None):
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.research_cutoff or str(args.research_cutoff).strip().lower() in (
        "current",
        "auto",
        "latest",
        "none",
        "null",
    ):
        args.research_cutoff = datetime.now().strftime("%Y-%m")

    if args.raw_materials_dir and not os.path.exists(args.raw_materials_dir):
        print(
            f"Error: Raw materials directory '{args.raw_materials_dir}' does not exist."
        )
        sys.exit(1)
    if args.slides_file and not os.path.isfile(args.slides_file):
        print(f"Error: Slides file '{args.slides_file}' does not exist.")
        sys.exit(1)
    if args.codebase_dir and not os.path.isdir(args.codebase_dir):
        print(f"Error: Codebase directory '{args.codebase_dir}' does not exist.")
        sys.exit(1)
    if args.paper_file and not os.path.isfile(args.paper_file):
        print(f"Error: Paper file '{args.paper_file}' does not exist.")
        sys.exit(1)
    if args.paper_figure_license_manifest and not (args.paper_file or args.paper_id):
        print(
            "Error: --paper_figure_license_manifest requires --paper_file or --paper_id.",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.output_dir:
        base_dir = args.output_dir
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_dir = f"./book_output_{timestamp}"

    from utils.path_security import (
        prepare_safe_output_workspace,
        validate_codebase_output_workspace,
        validate_paper_output_workspace,
        validate_slide_output_workspace,
    )

    raw_materials_dir = args.raw_materials_dir
    if args.paper_file or args.paper_id:
        from utils.paper_ingestion import prepare_paper_materials
        from utils.paper_analysis import download_arxiv_pdf

        download_workspace = None
        try:
            paper_path = args.paper_file
            if args.paper_id:
                download_workspace = tempfile.TemporaryDirectory(
                    prefix="book_orchestra_arxiv_"
                )
                paper_path = str(
                    download_arxiv_pdf(
                        args.paper_id,
                        os.path.join(download_workspace.name, "paper.pdf"),
                    )
                )
            validate_paper_output_workspace(paper_path, base_dir)
            paper_result = prepare_paper_materials(
                paper_path,
                os.path.join(base_dir, "raw_materials"),
                target_audience=args.target_audience,
                book_style=args.book_style,
                author_voice=args.author_voice,
                paper_identifier=args.paper_id,
                figure_license_manifest=args.paper_figure_license_manifest,
            )
            raw_materials_dir = paper_result["raw_materials_dir"]
            print(
                "📄 Prepared paper-grounded source materials "
                f"({paper_result['page_count']} pages, "
                f"{paper_result['section_count']} section locators, "
                f"{paper_result['equation_count']} numbered equations)."
            )
        except (OSError, RuntimeError, ValueError) as err:
            print(f"❌ Could not ingest research paper: {err}", file=sys.stderr)
            sys.exit(1)
        finally:
            if download_workspace is not None:
                download_workspace.cleanup()
    elif args.slides_file:
        from utils.slide_ingestion import prepare_slide_materials

        try:
            validate_slide_output_workspace(args.slides_file, base_dir)
            slide_result = prepare_slide_materials(
                args.slides_file,
                os.path.join(base_dir, "raw_materials"),
                target_audience=args.target_audience,
                book_style=args.book_style,
                author_voice=args.author_voice,
            )
            raw_materials_dir = slide_result["raw_materials_dir"]
            print(
                "📚 Prepared slide-grounded source materials "
                f"({slide_result['included_slide_count']} included slides/pages, "
                f"{slide_result['hidden_slide_count']} hidden, "
                f"{slide_result['extracted_figure_count']} reusable visuals)."
            )
        except (OSError, RuntimeError, ValueError) as err:
            print(f"❌ Could not ingest lecture slides: {err}", file=sys.stderr)
            sys.exit(1)
    elif args.codebase_dir:
        from utils.codebase_ingestion import prepare_codebase_materials

        try:
            validate_codebase_output_workspace(args.codebase_dir, base_dir)
            codebase_result = prepare_codebase_materials(
                args.codebase_dir,
                os.path.join(base_dir, "raw_materials"),
                target_audience=args.target_audience,
                book_style=args.book_style,
                author_voice=args.author_voice,
            )
            raw_materials_dir = codebase_result["raw_materials_dir"]
            print(
                "💻 Prepared codebase-grounded source materials "
                f"({codebase_result['included_file_count']} evidence files, "
                f"{codebase_result['redaction_count']} secret-like values redacted)."
            )
        except (OSError, RuntimeError, ValueError) as err:
            print(f"❌ Could not ingest codebase: {err}", file=sys.stderr)
            sys.exit(1)

    try:
        (
            _,
            resolved_base,
            _,
            _,
        ) = prepare_safe_output_workspace(
            raw_materials_dir=raw_materials_dir,
            output_dir=base_dir,
        )
        base_dir = str(resolved_base)
    except ValueError as err:
        print(f"❌ Unsafe workspace path configuration: {err}", file=sys.stderr)
        sys.exit(1)

    import json
    from utils.agent_runtime_utils import (
        enable_agy_cli_runner,
        get_antigravity_agent_runner,
    )

    repo_root = os.path.dirname(os.path.abspath(__file__))
    workflow_script = "workflows/book_orchestra_workflow.py"
    workflow_payload = {
        "ScriptPath": workflow_script,
        "Cwd": repo_root,
        "Description": "Run BookOrchestra multi-agent technical book publishing pipeline",
        "Args": {
            "raw_materials_dir": raw_materials_dir,
            "output_dir": base_dir,
            "proposal_filename": args.proposal_filename,
            "technical_notes_filename": args.technical_notes_filename,
            "target_audience": args.target_audience,
            "book_style": args.book_style,
            "author_voice": args.author_voice,
            "use_plotting": args.use_plotting,
            "visual_density": args.visual_density,
            "max_reflections": args.max_reflections,
            "research_cutoff": args.research_cutoff,
            "strict_asciidoc": args.strict_asciidoc,
            "model": args.writer_model_name,
            "writer_model_name": args.writer_model_name,
            "reflection_model_name": args.reflection_model_name,
            "plotting_model_name": args.plotting_model_name,
            "image_model_name": args.image_model_name,
            "plotting_max_critic_rounds": args.plotting_max_critic_rounds,
        },
    }
    payload_path = os.path.join(base_dir, "agy_run_workflow_payload.json")
    with open(payload_path, "w", encoding="utf-8") as f:
        json.dump(workflow_payload, f, indent=2, ensure_ascii=False)

    if args.emit_workflow_only:
        print(
            f"✅ Antigravity run_workflow payload written to: {payload_path}\n"
            f"Run inside Antigravity without external API keys using `run_workflow`:\n"
            f"{json.dumps(workflow_payload, indent=2, ensure_ascii=False)}"
        )
        return 0

    if get_antigravity_agent_runner() is None:
        if enable_agy_cli_runner(workspace_dir=repo_root):
            print("🔌 Connected to local Antigravity CLI (`agy --print`) runner.")
        else:
            print(
                f"❌ Error: No in-process Antigravity runner or `agy` CLI binary found.\n"
                f"A `run_workflow` payload has been written to: {payload_path}\n"
                f"To execute natively inside Antigravity chat, invoke `run_workflow` with `workflows/book_orchestra_workflow.py`, "
                f"or pass `--emit_workflow_only` if you only want to generate the payload.",
                file=sys.stderr,
            )
            sys.exit(1)

    if not args.use_plotting:
        has_figures = False
        figures_dir = os.path.join(raw_materials_dir, "figures")
        if os.path.exists(figures_dir):
            for f in os.listdir(figures_dir):
                if f.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
                    has_figures = True
                    break

        if not has_figures:
            print("\n" + "=" * 80)
            print(
                f"ℹ️ INFO: No pre-supplied figures detected in {figures_dir}."
            )
            print(
                "Running without --use_plotting; chapters will rely on tables, code listings, and callout boxes unless you enable --use_plotting true."
            )
            print("=" * 80 + "\n")

    from methods.agy_workflow_runner import run_book_orchestra_sync

    print(
        f"🚀 Starting BookOrchestra AsciiDoc pipeline (use_plotting={args.use_plotting}, visual_density={args.visual_density}, strict_asciidoc={args.strict_asciidoc}) in {base_dir}"
    )
    try:
        result = run_book_orchestra_sync(workflow_payload["Args"])
    except Exception as exc:
        print(f"❌ Book generation failed: {exc}", file=sys.stderr)
        sys.exit(1)

    final_adoc = result.get("final_book_adoc") if isinstance(result, dict) else None
    if not final_adoc or not os.path.isfile(final_adoc) or os.path.getsize(final_adoc) == 0:
        print(
            f"❌ Book generation failed (final_book.adoc was not exported). Output dir: {base_dir}",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.strict_asciidoc and not result.get("is_publication_grade", False):
        print(
            "❌ Strict AsciiDoc quality gate failed.",
            file=sys.stderr,
        )
        sys.exit(1)

    return 0


if __name__ == "__main__":
    main()
