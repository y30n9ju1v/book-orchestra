# Book Proposal: 입문자를 위한 친절한 3D 비전 딥러닝 (Learning for 3D Vision)

## Working Title & Subtitle
**입문자를 위한 친절한 3D 비전 딥러닝**
*카메라 기하학과 3D 표현에서 단일·다중 시점 복원, NeRF·3DGS, 생성형 3D(SDS), 그리고 PointNet·메쉬 딥러닝까지*
*(Carnegie Mellon University 16-825 Learning for 3D Vision 강의 기반)*

## Language, Tone & Rigor Contract
- **Manuscript Language:** Korean (한국어). 모든 장 제목, 절 제목, 본문, 비유, 콜아웃 박스, 그림 캡션, 연습문제를 자연스럽고 친절한 한국어로 작성합니다. 핵심 영문 용어(Voxel, Point Cloud, Mesh, SDF, Occupancy, Intrinsics/Extrinsics, Chamfer Distance, Volume Rendering, NeRF, NeuS, 3DGS, SDS, PointNet, MeshCNN 등)는 처음 등장할 때 쉬운 한국어 풀이와 일상 비유를 함께 제시합니다.
- **Author Voice:** 입문자 옆에서 화이트보드에 그림을 그려 주듯 차근차근 설명하는 따뜻한 멘토 톤("~합니다", "~봅시다").
- **3-Step Depth Contract (친절함과 대학원급 깊이의 양립):**
  1. **직관적 설명 및 기초 전제:** 왜 기존 2D 비전이나 고전 기하 방식이 막히는지 비유와 구체적 사례로 풀어냅니다.
  2. **엄밀한 수식 유도:** 각 장마다 핵심 방정식(`equation`/`align`)을 생략하지 않고 전개하며 모든 기호의 물리적·기하학적 의미를 풀이합니다.
  3. **실행 가능한 PyTorch 코드:** 각 핵심 알고리즘을 짧은 PyTorch 스니펫으로 직접 구현하고 텐서 shape을 명시합니다.
- **Front-Matter Attribution & Reading Tracks:** 머리말에 **CMU 16-825 "Learning for 3D Vision"** 22개 강의 슬라이드 덱 기반 안내 및 비제휴 고지(CMU 공식 출판물이 아님), 그리고 **3단계 독서 경로(핵심 직관 / 코드 구현 / 심화 수학)**를 반드시 포함합니다.

## Target Audience & Prerequisites
- **Primary Audience:**
  - 2D 컴퓨터 비전이나 PyTorch 기초는 알지만 3D 기하·렌더링·3D 생성 모델이 낯선 입문자·학생·개발자
  - CMU 16-825 *Learning for 3D Vision* 강의 슬라이드를 혼자 공부하며 수식과 코드의 행간을 채우고 싶은 독자
- **Prerequisites:** 기초 파이썬/PyTorch 문법, 선형대수(벡터·행렬·회전)와 미분 기초. 카메라 투영과 3D 표현 기초는 1부에서 차근차근 다집니다.

## Proposed Book Structure (4 Parts, 12 Chapters + Appendix A)
1. **1부: 3D 비전의 기초 — 3D 표현과 카메라 기하학** (L01–L04)
   - **Chapter 1:** 3D 비전이란 무엇인가? — 2D 투영의 모호성과 3D 학습의 큰 그림 (L01)
   - **Chapter 2:** 3D 표현의 세계 — 복셀, 포인트 클라우드, 메쉬, 암시적 함수(SDF/Occupancy), 3D 회전 표현 (L02–L03)
   - **Chapter 3:** 카메라 기하학과 영상 형성 — 핀홀 카메라($K, [R|t]$), 동차 좌표, 미분 가능한 래스터화·광선 투사 (L04)
2. **2부: 단일 시점 3D 복원과 관절형 객체** (L05–L08)
   - **Chapter 4:** 단일 이미지 3D 복원(Single-View 3D) — 깊이·법선 추정, 복셀/포인트/메쉬 예측, Chamfer Distance와 EMD 손실 (L05–L06)
   - **Chapter 5:** 암시적 단일 시점 복원과 관절형 3D(Articulated 3D) — DeepSDF/Occupancy/PIFu, SMPL·LBS 스키닝, 비강체·관절 객체 복원 (L07b–L08)
3. **3부: 뉴럴 렌더링, 역렌더링, 그리고 동적·다중 시점 3D** (L09–L16)
   - **Chapter 6:** 볼륨 렌더링과 뉴럴 래디언스 필드(NeRF) — 연속/이산 볼륨 적분, 푸리에 위치 인코딩, 계층적 샘플링 (L09–L10)
   - **Chapter 7:** 암시적 표면 렌더링과 프리미티브 렌더링(3DGS) — VolSDF/NeuS(SDF→밀도 변환), 3D 가우시안 스플래팅(공분산 분해·EWA 야코비안 투영) (L11–L12)
   - **Chapter 8:** 재조명 가능한 3D(Relightable 3D)와 동적 4D 장면(Temporal 3D) — 렌더링 방정식·BRDF/조명 분리, 변형 필드·동적 NeRF/4DGS (L13–L14)
   - **Chapter 9:** 다중 시점 합성과 다중 시점 복원 — 에피폴라 기하학, Cost Volume/MVS, 피드포워드 다중 시점 합성·복원(DUSt3R 등) (L15–L16)
4. **4부: 생성형 3D와 3D 기하 딥러닝** (L17–L23)
   - **Chapter 10:** 3D 생성 모델과 단일 시점 생성형 3D — 3D 확산 모델, Score Distillation Sampling(SDS), DreamFusion·Zero-1-to-3·멀티뷰 확산 (L17–L18)
   - **Chapter 11:** 포인트 클라우드 딥러닝 — 순열 불변성, PointNet/PointNet++(FPS·Ball Query), DGCNN·Point Transformer (L19, L21)
   - **Chapter 12:** 메쉬 딥러닝과 3D 비전의 미래 — Half-edge 구조, MeshCNN·지오데식 합성곱·DiffusionNet, 3D 파운데이션 모델의 전망 (L22–L23)
5. **Appendix A (`\appendix`):** 원전 강의(`L01_Overview.pdf`–`L23_Conclusion.pdf`) → 본서 장·절 대응표 및 공통 PyTorch 3D 비전 실험 규약
