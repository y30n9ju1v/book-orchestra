# Book Proposal: 입문자를 위한 친절한 뉴럴 그래픽스 (Neural Graphics)

## Working Title & Subtitle
**입문자를 위한 친절한 뉴럴 그래픽스**
*컴퓨터 그래픽스와 머신러닝의 만남: 뉴럴 텍스처, 디노이징, 프레임 보간, 셰이딩부터 NeRF, 3D Gaussian Splatting, 캐릭터 애니메이션과 프로덕션 파이프라인까지*

## Language & Tone Contract
- **Manuscript Language:** Korean (한국어). 모든 장 제목, 절 제목, 본문 설명, 비유, 콜아웃 박스, 그림 캡션, 연습문제를 자연스럽고 친절한 한국어로 작성합니다. 전문 영문 용어(BRDF, Ray Tracing, Rasterization, Compute Shader, NeRF, 3D Gaussian Splatting, Optical Flow, Inverse Rendering, Inverse Kinematics 등)는 처음 등장할 때 쉬운 한국어 풀이와 일상 비유를 함께 제시합니다.
- **Author Voice:** 입문자 옆에서 그림을 그려 주듯 차근차근 설명하는 따뜻한 멘토 톤("~합니다", "~봅시다"). 수식이나 논문 용어를 갑자기 던지지 않고, **왜 기존 그래픽스 방식에 한계가 생겼는지 → 어떤 직관으로 신경망을 도입했는지 → 실제로 GPU/파이프라인에서 어떻게 돌아가는지**의 순서로 친절하게 풀어 씁니다.
- **Code & Worked Examples:** 개념 이해를 돕는 짧고 명확한 Python/PyTorch/의사코드 스니펫과 손으로 따라갈 수 있는 작은 수치 예제를 적재적소에 배치합니다.

## Target Audience & Prerequisites
- **Primary Audience:**
  - 컴퓨터 그래픽스(게임 엔진, 셰이더, 렌더링)는 조금 알지만 머신러닝/딥러닝이 그래픽스에 어떻게 쓰이는지 처음 배우는 입문자
  - 반대로 PyTorch/머신러닝은 접해 보았지만 렌더링, 광선 추적, 3D 표현(NeRF, Gaussian Splatting)이 낯선 개발자·학생
  - 최신 실시간 뉴럴 그래픽스(DLSS, 뉴럴 텍스처 압축, 뉴럴 셰이딩, AI 캐릭터 제어, 영화/게임 프로덕션)의 큰 그림을 체계적으로 잡고 싶은 주니어~중급 엔지니어
- **Prerequisites:** 기초 파이썬 문법과 고등학교~대학 1학년 수준의 벡터·행렬 직관. 그래픽스(래스터화, 광선 추적)와 딥러닝(MLP, 손실 함수, 역전파) 기초는 1부에서 친절하게 짚고 넘어갑니다.

## Core Pedagogical Thesis
현대 컴퓨터 그래픽스는 "모든 물리 법칙과 3D 자산을 수작업·고정 수식으로 계산하던 시대"에서 **"전통 그래픽스 파이프라인의 병목(메모리, 노이즈, 프레임 속도, 복잡한 재질·애니메이션, 역문제)을 작은 신경망과 미분 가능한 표현으로 보완·가속하는 뉴럴 그래픽스(Neural Graphics) 시대"**로 넘어가고 있습니다.
이 책은 CMU 15-474/674 *Neural Graphics* 14개 강의를 바탕으로, 슬라이드의 압축된 핵심 개념을 **입문자가 혼자 읽고도 완전히 이해할 수 있는 4부 10장 구성의 친절한 교재**로 풀어냅니다.

## Proposed Book Structure (4 Parts, 10 Cohesive Chapters)
1. **1부: 뉴럴 그래픽스의 기초 — 알고리즘과 하드웨어 토대** (Lectures 01–03)
   - **Chapter 1:** 뉴럴 그래픽스란 무엇인가? — 전통 그래픽스 파이프라인의 한계와 머신러닝이 들어서는 지점 (Lecture 01)
   - **Chapter 2:** 입문자를 위한 핵심 알고리즘과 하드웨어 아키텍처 — 학습 기초, MLP/CNN/Transformer/오토인코더, 그리고 GPU 그래픽스 파이프라인과 Tensor Core/ML 가속기 (Lectures 02–03)
2. **2부: 실시간 렌더링 파이프라인의 신경망 가속** (Lectures 04–07)
   - **Chapter 3:** 뉴럴 텍스처 압축(Neural Texture Compression) — 텍스처링과 고전 압축(BCn/ASTC)의 한계, 신경망 기반 압축과 랜덤 액세스 디코딩 (Lecture 04)
   - **Chapter 4:** 뉴럴 디노이징과 초해상도(Neural Denoising) — 에일리어싱, 몬테카를로 분산 감소, 시공간 필터링과 학습 기반 디노이저 (Lecture 05)
   - **Chapter 5:** 뉴럴 프레임 보간(Neural Interpolation) — 옵티컬 플로우(Optical Flow), 모션 벡터, 중간 프레임 생성과 아티팩트 억제 (Lecture 06)
   - **Chapter 6:** 뉴럴 셰이딩(Neural Shading) — 컴퓨트 셰이더, 하드웨어 뉴럴 셰이딩(Cooperative Vectors 등), 실시간 프레임 예산 안에서의 추론 (Lecture 07)
3. **3부: 3D 장면 표현, 역렌더링, 그리고 재질** (Lectures 08–11)
   - **Chapter 7:** 역렌더링(Inverse Rendering)과 미분 가능한 렌더링 — 순방향 렌더링에서 역문제로, 빛·기하·재질의 모호성과 미분 가능 파이프라인 (Lecture 08)
   - **Chapter 8:** 뉴럴 래디언스 필드(NeRF)와 3D 가우시안 스플래팅(3DGS) — 이미지 기반 렌더링, 볼륨 렌더링, NeRF에서 실시간 래스터화 기반 3D Gaussian Splatting으로의 진화 (Lectures 09–10)
   - **Chapter 9:** 뉴럴 머티리얼(Neural Materials) — 물리 기반 BRDF의 한계와 복잡한 직물·다층 재질을 표현하는 신경망 재질 모델 (Lecture 11)
4. **4부: 움직이는 세계와 실전 프로덕션** (Lectures 12–14)
   - **Chapter 10:** 캐릭터 애니메이션, 게임 AI 플레이어, 그리고 뉴럴 프로덕션 — 역기구학(IK)과 뉴럴 포징(Lecture 12), 고전·강화학습 기반 게임 에이전트(Lecture 13), 영화·게임 스튜디오의 뉴럴 프로덕션 파이프라인(Lecture 14)

## Grounding & Integrity Rules
- 강의 슬라이드에 등장한 개념, 아키텍처, 비교 기준, 논문 흐름을 충실히 따릅니다.
- 입문자를 위한 직관적 비유와 작은 이해 확인 예제(worked examples)는 적극 추가하되, 원본 슬라이드에 없는 가짜 벤치마크 수치나 출처 없는 주장은 절대 지어내지 않습니다.
- 슬라이드 번호를 본문에 기계적으로 나열하지 말고, 하나의 완성된 입문서처럼 자연스럽게 장과 절을 연결합니다.
