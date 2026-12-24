# <div align="center">📚 BookOrchestra: Antigravity-Native Multi-Agent Orchestration for IT & Engineering Book Publishing</div>

**BookOrchestra** transforms the PaperOrchestra multi-agent academic writing pipeline into an **Antigravity-native IT, Software Engineering, Systems, and AI Engineering Book Authoring & Publishing Framework** designed around the perspectives of:

1. **Senior / Principal Software & Systems Engineers**: Enforces mental models, capacity math, production-grade code listings, honest architectural trade-offs (latency vs. throughput, consistency vs. availability, cost vs. reliability), and real outage post-mortem lessons.
2. **Professional Technical Publishers**: Enforces target-audience calibration, progressive chapter scaffolding, native AsciiDoc callouts, terminology consistency across chapters via a Continuity Ledger, modular chapter splits, and a **3-Persona Editorial & Technical Review Board**.

---

## 한국어 개요 (Antigravity Native `run_workflow` 아키텍처)

외부 `google-genai` / `openai` SDK 및 `.env` API 키(`GEMINI_API_KEY`, `VERTEX_AI_PROJECT`, `OPENAI_API_KEY`) 호출을 제거하고, **Antigravity 내장 `run_workflow` 엔진**(`phase`, `agent`, `parallel`, `pipeline`)으로 직접 동작하도록 개편했습니다.

### 핵심 특징
1. **외부 API 키 불필요 — Antigravity `run_workflow` 네이티브 실행**
   - [`workflows/book_orchestra_workflow.py`](workflows/book_orchestra_workflow.py) 및 [`methods/agy_workflow_runner.py`](methods/agy_workflow_runner.py): Antigravity의 `agent()`, `parallel()`, `pipeline()`, `phase()` 프리미티브를 사용해 현재 로그인된 Antigravity 세션 모델과 내장 도구(`research` 웹 검색, `image-generator` 다이어그램 생성)만으로 전체 집필·검수·조판 파이프라인을 실행합니다.
   - 워크스페이스 스킬 [`.agents/skills/book-orchestra/SKILL.md`](.agents/skills/book-orchestra/SKILL.md)가 등록되어 있어, Antigravity 채팅창에서 바로 기술 서적 집필을 요청하면 자동으로 `run_workflow`를 호출합니다.
   - [`utils/agent_runtime_utils.py`](utils/agent_runtime_utils.py): 외부 REST API 클라이언트(`google.genai`, `openai`)를 제거하고 Antigravity 에이전트 브리지(`set_antigravity_agent_runner`, `enable_agy_cli_runner`)로 대체했습니다.
2. **이중 블라인드 논문 제약 제거 → 엔지니어링 & 출판 무결성(`TECHNICAL_BOOK_INTEGRITY_PROMPT`) 적용**
   - [`utils/prompt_utils.py`](utils/prompt_utils.py): 익명성·8페이지 학회 제한 대신 **벤치마크/성능 수치의 원천 데이터 근거(Grounding)**, **실행 가능하고 에러 처리가 포함된 프로덕션 코드 작성**, **과장 없는 트레이드오프 및 장애 모드 분석**을 강제합니다.
3. **조판 관심사 분리**
   - BookOrchestra는 이식 가능한 AsciiDoc 원고와 메타데이터를 생성합니다. 글꼴, 여백, 본문 크기, 목차와 PDF 페이지 디자인은 downstream `asciidoc-typst` 템플릿이 담당합니다.
4. **4단계 `run_workflow` 멀티 에이전트 파이프라인**
   - **Phase 1 (`1. Book Blueprint & Architecture Plan`)**: `Book Blueprint Architect` 에이전트가 `book_metadata`, `terminology_glossary`, `plotting_plan`, `chapter_plan` 생성 (`outline.json`)
   - **Phase 2 (`2. Technical Ecosystem Research & Architecture Visuals`)**: `parallel()`로 `research` 에이전트들이 검증 식별자(DOI, arXiv ID, RFC, ISBN, URL)와 cutoff 날짜를 검증한 레퍼런스(`references.bib`, `citation_map.json`)를 병렬 수집해 Preface 및 1장 집필 + `image-generator` 및 AST/프로세스 샌드박스 격리된 `matplotlib` 플로터가 아키텍처 다이어그램/벤치마크 차트 병렬 생성
   - **Phase 3 (`3. Multi-Chapter Authoring & Continuity Ledger`)**: `book_continuity_ledger.json`으로 용어·라벨 일관성을 유지하며 전체 챕터 집필 및 모듈별 AsciiDoc 파일 분할 저장
   - **Phase 4 (`4. 3-Persona Editorial Review Board & AsciiDoc QA`)**: `parallel()`로 **Principal Systems Engineer**, **Executive Developmental Editor**, **Production & Copy Editor** 3인 편집위원회가 동시 감수 → Editor-in-Chief 메타 리뷰 및 원고 개선 → 표준 AsciiDoc 문법·구조 QA 후 `final_book.adoc`, `figures/`, 메타데이터 생성

---

## How to Run in Antigravity (Zero External API Keys)

### 1. Directly in Antigravity Chat / `run_workflow`
Ask Antigravity in chat:
> *"Run BookOrchestra workflow on `/path/to/raw_materials` and produce a portable AsciiDoc manuscript."*

Or invoke `run_workflow` with:
- **`ScriptPath`**: `workflows/book_orchestra_workflow.py`
- **`Args`**:
  ```json
  {
    "raw_materials_dir": "/path/to/raw_materials",
    "output_dir": "./book_output_agy",
    "target_audience": "Senior Backend, Platform, and ML Systems Engineers",
    "book_style": "Practical Architecture & Production Engineering",
    "author_voice": "Warm, exploratory, reader-facing, and rich in concrete examples",
    "use_plotting": true,
    "visual_density": "high",
    "max_reflections": 2
  }
  ```

  `visual_density`는 `minimal`, `balanced`, `high` 중 하나입니다. 기본값 `high`는 서문·부록을 제외한 각 장에 최소 2개의 학습용 개념도/흐름도를 계획합니다. 정량 그래프는 `technical_notes.md`에 실제 수치가 있을 때만 만들며, 생성에 실패한 자리표시자 이미지는 원고에 포함하지 않습니다. `raw_materials/figures/`에 넣은 PNG/JPEG/PDF는 자동으로 등록되어 집필 에이전트가 활용합니다.

  **권장 모델 및 역할별 자동 티어 분배:**
  대화창 모델을 **Gemini 4 Neon (Medium)**으로 선택해 두고 워크플로우를 실행하면, 역할별 기본 설정(`writer_model_name="inherit"`, `reflection_model_name="pro"`, `plotting_model_name="flash"`)에 따라 아래와 같이 자동 분배됩니다.
  - **집필 & 청사진** (`writer_model_name="inherit"`): **Gemini 4 Neon**으로 도서 청사진, 서문/1장, 전체 본문 집필을 수행합니다.
  - **병렬 리서치 & 플로팅** (`research` / `plotting_model_name="flash"`): 경량 고속 티어로 병렬 참고문헌 탐색과 차트 코드 생성·시각 QA 루프를 빠르게 처리합니다.
  - **편집위원회 리뷰 & 퇴고·조판 QA** (`reflection_model_name="pro"`): **Pro** 티어로 3인 편집위원회 비평, 퇴고, 최종 조판 QA를 수행합니다.

### 2. Generate a `run_workflow` Payload from CLI
```bash
python3 book_writing_cli.py \
  --raw_materials_dir /path/to/raw_materials \
  --output_dir ./book_output_llm_systems \
  --emit_workflow_only
```

### 3. Turn Lecture Slides into a Friendly Explanatory Book

PPTX와 슬라이드 PDF를 바로 입력할 수 있습니다. PPTX에서는 보이는 텍스트, 발표자 노트,
표, 차트의 캐시 값과 재사용 가능한 이미지를 추출합니다. PDF에서는 페이지 텍스트와 의미
있는 크기의 래스터 이미지를 추출하고, 독립 이미지가 없는 벡터 중심 페이지는 제한된
해상도의 학습용 이미지로 보존합니다. 숨김 PPTX 슬라이드는 원본 추적 정보에는 남기지만
책 집필 입력에서는 제외합니다. 원본 파일과 SHA-256, 슬라이드별 출처 위치는
`raw_materials/source_slides/`와 `raw_materials/slide_source_manifest.json`에 보존됩니다.

```bash
python3 book_writing_cli.py \
  --slides_file ./lecture/async-programming.pptx \
  --output_dir ./book_output_async_course \
  --target_audience "처음 비동기 프로그래밍을 배우는 개발자" \
  --book_style "친절한 개념 설명과 작은 예제가 풍부한 강의형 교재" \
  --author_voice "독자 옆에서 차근차근 설명하는 따뜻하고 정확한 멘토" \
  --visual_density high
```

`--slides_file`과 `--raw_materials_dir`은 둘 중 하나만 사용합니다. 변환기는 슬라이드 한 장을
책의 한 절로 기계적으로 옮기지 않고, 인접한 슬라이드를 주제별 장으로 묶도록 집필 에이전트에
지시합니다. 불릿 사이의 전제와 인과관계는 풀어 쓰되, 원본에 없는 수치·주장·발표자 의도는
만들지 않습니다.

### 4. Turn a Codebase into an Explanatory Book

로컬 프로젝트 또는 별도로 clone한 저장소를 정적 분석하여 아키텍처와 주요 실행 흐름을
설명하는 책을 만들 수 있습니다. 수집 단계에서는 프로젝트 코드를 실행하지 않습니다. `.git`,
의존성, 빌드 산출물, 바이너리, 비밀 파일과 심볼릭 링크를 제외하고 문서·설정·소스·테스트 중
대표 파일을 선택합니다. 비밀값으로 보이는 리터럴은 `<REDACTED>`로 치환하며, 원본 해시와
경로·언어·심볼 정보를 `codebase_source_manifest.json`에 기록합니다.

```bash
python3 book_writing_cli.py \
  --codebase_dir /path/to/local/repository \
  --output_dir ./book_output_codebase \
  --target_audience "이 프로젝트를 처음 유지보수하는 개발자" \
  --book_style "아키텍처에서 실제 요청 흐름으로 내려가는 코드 워크스루" \
  --author_voice "근거 경로를 제시하며 친절하게 설명하는 시니어 개발자"
```

`--codebase_dir`, `--slides_file`, `--paper_file`, `--paper_id`, `--raw_materials_dir`은 상호 배타적입니다. 다른 저장소를
다룰 때는 자동 clone 대신 사용자가 검토한 로컬 checkout을 입력합니다. 출판 전에는 해당
저장소의 라이선스와 소스 인용 조건을 확인해야 합니다.

### 5. Turn a Research Paper into a Prerequisite-First Background Book

텍스트를 추출할 수 있는 연구 논문 PDF를 입력하면 단순 요약이 아니라, 독자가 원 논문을
직접 읽고 수식을 유도하며 구현과 실험을 비판할 수 있도록 준비하는 배경 교재를 만듭니다.

```bash
python3 book_writing_cli.py \
  --paper_file ./papers/target-paper.pdf \
  --output_dir ./book_output_target_paper \
  --target_audience "이 분야를 처음 공부하는 ML 엔지니어와 대학원생" \
  --book_style "선수 지식 → 수식 유도 → 최소 구현 → 실험 비평 → 원 논문 재독해" \
  --author_voice "친절하지만 근거와 가정을 엄격히 구분하는 연구 멘토"
```

로컬 PDF 대신 현대식 arXiv ID도 사용할 수 있습니다.

```bash
python3 book_writing_cli.py \
  --paper_id arXiv:2309.06180 \
  --output_dir ./book_output_target_paper
```

`--paper_id`는 `arxiv.org`의 공개 PDF만 제한적으로 내려받고, 리다이렉트 호스트·100 MiB
크기 제한·PDF 시그니처를 검증합니다. 구형 `hep-th/9901001` 형식 ID와 임의 URL은 받지
않습니다.

논문 모드는 다음 자료를 자동으로 만듭니다.

- `paper_source_manifest.json`: 원본 SHA-256, 페이지별 텍스트 해시·발췌,
  절·수식·그림/표 캡션 locator, DOI/arXiv ID
- `prerequisite_graph_seed.json`: 분야 기초 → 수학·표기 → 선행 연구 → 핵심 방법 →
  실험 문해력 → 원 논문 재독해로 이어지는 선수 지식 DAG 초안
- `claims_and_assumptions.json`: 핵심 주장과 전제를 locator와 함께 분리한 검토 자료
- `equation_prerequisites.json`: 각 번호 수식에 필요한 선수 지식과 선행 수식
- `prior_work_lineage_seed.json`: 원 논문 참고문헌에서 시작하는 계보 초안. 조사 단계에서
  검증된 문헌으로 `prior_work_lineage.json`을 다시 작성
- `experiment_map.json`: 원 논문의 실험과 독자가 수행할 최소 재현 실험을 분리한 계획
- `book_proposal.md`: 논문을 대체하지 않고 원 논문 독해를 최종 목표로 삼는 집필 계약
- `technical_notes.md`: 페이지 경계를 보존한 추출 텍스트와 구조 locator map
- `source_paper/`: 해시로 추적 가능한 원본 PDF 보존 사본

워크플로는 청사진 단계에서 선수 지식 DAG를 정제하고, 각 장에 인출·유도·실패 진단·구현
문제를 배치합니다. 마지막 장은 주장–실험 근거 대응표와 페이지·절·수식 번호를 이용한 원
논문 재독해 가이드가 됩니다. 일반 3인 편집위원회에 연구 재현성·논문 독해 검수자를 추가해
수식 전제, 기준선 공정성, ablation, 재현 한계와 locator 정확성도 별도로 심사합니다.
원 논문의 그림은 라이선스를 사람이 확인하기 전에는 복사하지
않으며, 기본적으로 독자적인 교육용 도식을 생성합니다. 스캔 PDF는 먼저 OCR이 필요합니다.

특정 원본 그림을 재사용하려면 사람이 라이선스와 재배포 가능성을 확인한 뒤 다음과 같은
JSON을 `--paper_figure_license_manifest`로 명시해야 합니다. `page`와 `image_index`는 모두
1부터 시작하며, 승인되지 않은 그림은 추출하지 않습니다.

```json
{
  "schema_version": 1,
  "figures": [{
    "page": 3,
    "image_index": 1,
    "figure_label": "architecture",
    "approved_for_reuse": true,
    "license": "CC BY 4.0",
    "attribution": "Authors, paper title, 2025",
    "redistribution_confirmed": true
  }]
}
```

`--paper_file`, `--paper_id`, `--codebase_dir`, `--slides_file`, `--raw_materials_dir`은 서로 배타적입니다.

---

## Generated Outputs
Inside `output_dir`:
- `final_book.adoc`: Portable source manuscript for downstream `asciidoc-typst` rendering
- `asciidoc_writeup/chapters/ch01_*.adoc`, `ch02_*.adoc`, ...: Modular chapter files
- `build_manifest.json`: Build metadata, source provenance, quality-gate results, and renderer detection
- `book_continuity_ledger.json`: Tracked glossary terms, chapter titles, code listings, and cross-reference labels
- `raw_materials/slide_source_manifest.json`: Slide/page-level provenance, original source hash, notes, and extracted-visual map when `--slides_file` is used
- `raw_materials/codebase_source_manifest.json`: Selected path/symbol/hash provenance and redaction metadata when `--codebase_dir` is used
- `raw_materials/paper_source_manifest.json`: Page/section/equation provenance and source hash when a paper source is used
- `raw_materials/prerequisite_graph_seed.json`: Paper-specific prerequisite dependency graph seed
- `raw_materials/source_paper/`: Preserved target-paper PDF for provenance, not automatic figure reuse
- `prerequisite_graph.json`: Blueprint agent's refined prerequisite DAG for the target paper
- `claims_and_assumptions.json`, `equation_prerequisites.json`: Structured claim/assumption and equation-level prerequisite maps
- `prior_work_lineage.json`: Verified literature nodes, conservative relations, and the blueprint's proposed semantic lineage
- `experiment_reproduction_plan.json`: Original-paper experiments separated from reader reproduction exercises
- `raw_materials/source_code/`: Secret-redacted snapshot of the selected codebase evidence files
- `outline.json`: Complete Book Blueprint & TOC
- `literature_agent_output/citation_map.json` & `references.bib`: Verified references
- `content_refinement_workdir/peer_reviews/`: 3-person board evaluations, plus a fourth reproducibility reviewer in paper mode

---

## Project Structure

- `workflows/book_orchestra_workflow.py` & `workflows/workflow.json`: Primary Antigravity `run_workflow` script and argument schema
- `.agents/skills/book-orchestra/SKILL.md`: Workspace skill auto-discovered by Antigravity
- `methods/agy_workflow_runner.py`: Core async workflow orchestration runner for `run_workflow` primitives
- `methods/`: Modular agent classes (`agents/`) and publisher prompts (`prompts/`)
- `autoraters/`: 3-Persona Editorial Review Board (`agent_review.py`)
- `utils/`: Antigravity agent bridge, diagram/plot helpers, source ingestion, AsciiDoc, and PDF text utilities
- `tests/`: Automated unit & end-to-end workflow tests (`test_book_orchestra.py`)

Keep original lecture PDFs and external source repositories outside this project, and pass their paths directly to the CLI or workflow. Commit only material whose license permits redistribution.
