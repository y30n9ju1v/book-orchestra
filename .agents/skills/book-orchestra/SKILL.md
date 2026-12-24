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
    "raw_materials_dir": "/path/to/raw_materials",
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

For a research paper, pass either `"paper_file": "path/to/target-paper.pdf"` or a modern identifier such as `"paper_id": "arXiv:2309.06180"`. Use this mode for a prerequisite-first background book, not `slides_file`. It preserves the source PDF and SHA-256; page/section/equation/caption locators; theorem, algorithm, reference, claim, and assumption evidence; DOI/arXiv identifiers; and structured prerequisite, lineage, and experiment artifacts. The generated book must contain 6–10 main chapters and progress from narrowly relevant foundations through prior work, method reconstruction, implementation, experiment criticism, and a locator-keyed rereading of the original paper. Paper mode adds a fourth Research Reproducibility & Paper-Reading Reviewer to the normal three-person board and applies a final paper-book contract quality gate. Do not reuse source figures unless a human supplies `paper_figure_license_manifest` with an explicit page/image index, license, attribution, and `redistribution_confirmed: true`; otherwise create original educational diagrams.

## Recommended Model & Agent Tier Routing
- **Coordinator / Parent Chat**: **Gemini 4 Neon** (Medium effort) — best suited for deep analysis, complex coding, and multi-agent workflow orchestration.
- **Role-based tiers (`Args` defaults)**:
  - `writer_model_name: "inherit"` (Blueprint, Preface/Ch1, Full Book Authoring — runs on Gemini 4 Neon)
  - `reflection_model_name: "pro"` (3-Persona Editorial Review Board, Meta-Review, Revision, Typesetting QA)
  - `plotting_model_name: "flash"` (Matplotlib chart generation & Visual QA critic loop — fast/efficient Hydrogen/Flash tier)
  - Parallel Reference Discovery (`type_name="research"`) automatically uses `"flash"` when `writer_model_name` is `"inherit"`.

BookOrchestra emits portable AsciiDoc and deliberately does not own PDF typography or page-layout templates. Render the resulting manuscript with the downstream `asciidoc-typst` template.

## Ultralearning & Active Output Contract
Every BookOrchestra book pairs explanation with learn-by-doing practice inspired by *Ultralearning*:
- **Metalearning**: Preface includes a chapter-by-chapter map distinguishing concepts to understand, references to look up, and core procedures to build by hand.
- **Directness, Drill, Feedback, Retrieval & Experimentation**: Each chapter includes 1–2 `.Active Output & Ultralearning Check` sidebars (`**** ... ****`) combining a hands-on `TODO` mini-mission (with automated `assert`/visual feedback), a focused Bug-Hunt drill on the chapter's #1 bottleneck, a Predict/Closed-Book Retrieval prompt, and an open-ended variation experiment backed by concise self-check answers or an Appendix answer key.

## Generated Outputs in `output_dir`
### Output
AsciiDoc itself is human-readable plain text and a single source of truth, so no separate `final_book.md` export is needed:
- `final_book.adoc`: Full canonical AsciiDoc book manuscript (with `figures/` in `output_dir`)
- `asciidoc_writeup/chapters/ch01_*.adoc`, `ch02_*.adoc`, ...: Modular per-chapter AsciiDoc files
- `build_manifest.json`: Manuscript metadata recording `final_book_adoc`, source provenance, figures, and the external `asciidoc-typst` rendering handoff
- `book_continuity_ledger.json`, `outline.json`, `content_refinement_workdir/peer_reviews/`: Continuity ledger, blueprint, and 3-Persona Editorial Review Board JSON assessments
- `raw_materials/paper_source_manifest.json`: Target-paper page/section/equation and scholarly-element provenance
- `raw_materials/prerequisite_graph_seed.json`: Seed DAG refined into the paper-reading blueprint
- `prerequisite_graph.json`: Refined prerequisite DAG emitted beside `outline.json`
- `claims_and_assumptions.json`, `equation_prerequisites.json`: Locator-keyed reasoning prerequisites
- `prior_work_lineage.json`: Verified literature nodes plus explicitly non-verified semantic proposals
- `experiment_reproduction_plan.json`: Original experiments separated from reader reproduction work
