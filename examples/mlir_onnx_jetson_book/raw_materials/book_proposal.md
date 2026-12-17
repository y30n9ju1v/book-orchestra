# 도서 기획안: MLIR로 ONNX 딥러닝 네트워크를 Jetson에 최적화하기

## 가제 및 부제
- **제목**: **MLIR로 ONNX 딥러닝 네트워크를 Jetson에 최적화하기**
- **부제**: *ONNX 그래프에서 TOSA·Linalg·Transform Dialect, GPU/NVVM Lowering, 그리고 Jetson Nano(sm_53) & Orin Nano(sm_87) 커스텀 커널까지*
- **집필 언어**: 한국어 (기술 용어·Dialect·연산·패스 이름은 영문 원어 병기)

## 책의 중심 논제 (Core Thesis)
> **현대 딥러닝 컴파일러의 본질은 "고수준 연산 그래프(ONNX)의 수학적 의미"를 잃지 않으면서, 타깃 하드웨어의 메모리 계층과 병렬 실행 모델에 맞게 다단계 중간 표현(Multi-Level IR)을 점진적으로 낮추는(Lowering) 과정이다.**

TensorRT나 ONNX Runtime은 훌륭한 추론 엔진이지만, 새로운 연산자가 등장하거나 비정형 퓨전·특수 양자화·하드웨어별 스케줄 제어가 필요할 때 "블랙박스"의 한계에 부딪힙니다. 이 책은 **MobileNetV2와 ResNet-18**이라는 두 대표 ONNX 비전 네트워크를 끝까지 관통하는 실전 사례로 삼아, **순수 MLIR 파이프라인**(`ONNX → TOSA / Linalg → Transform Dialect → One-Shot Bufferization → SCF / Vector / GPU / NVGPU → NVVM → PTX/CUBIN`)을 직접 설계·구축·프로파일링하는 방법을 단계별로 해부합니다.

특히 구형 **Jetson Nano (Maxwell `sm_53`, CUDA Core 중심·Tensor Core 부재·LPDDR4 25.6 GB/s)**를 기본 Lowering 경로로, 신형 **Jetson Orin Nano (Ampere `sm_87`, 3세대 Tensor Core·`mma.sync`·LPDDR5 68 GB/s)**를 Tensor Core 확장 경로로 나란히 대비함으로써, **"동일한 Linalg IR이 타깃 하드웨어 아키텍처에 따라 어떻게 전혀 다른 GPU/NVVM Lowering 전략으로 분기되는가"**를 선명하게 보여 줍니다.

## 대상 독자 및 사전 요구사항
- **대상 독자**: PyTorch/ONNX로 딥러닝 모델을 다뤄 보았고, C++·Python 및 기초 CUDA(스레드/블록/공유 메모리) 개념에 익숙한 중급~시니어 딥러닝·시스템·컴파일러·임베디드 AI 엔지니어.
- **사전 요구사항**:
  - PyTorch/ONNX 그래프 기본 개념 (Conv2D, Depthwise Conv, BatchNorm, MatMul)
  - C++/Python 코드 독해 및 Linux CLI / CMake 기본 경험
  - CUDA 스레드 계층(Grid/Block/Warp/Thread)과 글로벌/공유 메모리에 대한 기초 감각 (MLIR·LLVM 경험은 책 초반부터 차근차근 설명)

## 전체 구성 (4부 12장 + 부록 A·B)

### 1부: 기초 — 엣지 하드웨어 병목과 MLIR의 철학 (1--2장)
- **1장. 왜 MLIR인가: ONNX에서 엣지 GPU까지의 컴파일러 여정**
  - 기존 추론 엔진(ONNX Runtime, TensorRT)의 강점과 블랙박스 한계
  - 왜 단일 IR(LLVM IR)만으로는 딥러닝 최적화(타일링·퓨전·레이아웃)가 어려운가
  - Multi-Level IR 철학: Dialect, Operation, Region, SSA Value, Type, Attribute
  - 이 책의 종단간 대상: MobileNetV2 & ResNet-18 ONNX 모델 해부
- **2장. Jetson 아키텍처 해부: Nano(sm_53) vs. Orin Nano(sm_87)와 Roofline 모델**
  - Jetson Nano(Maxwell `sm_53`, 128 CUDA Cores, 25.6 GB/s, Tensor Core 없음) vs. Jetson Orin Nano(Ampere `sm_87`, 1024 CUDA Cores + 32 Tensor Cores, 68 GB/s)
  - ARM64 호스트(Cortex-A57 vs. Cortex-A78AE) + 통합 메모리(Unified Memory) 특성
  - Arithmetic Intensity와 Roofline 모델로 보는 Conv2D, 1x1 Pointwise GEMM, Depthwise Conv의 병목 차이
  - `sm_53` SIMT 최적화와 `sm_87` Tensor Core(`mma.sync`) 최적화의 설계 분기점

### 2부: 프론트엔드와 고수준 그래프 최적화 (3--5장)
- **3장. ONNX 그래프 해부와 MLIR 프론트엔드 진입 (ONNX → TOSA / Linalg)**
  - ResNet-18(표준 3x3 Conv + Residual Add)과 MobileNetV2(Inverted Residual: 1x1 Expand → 3x3 Depthwise → 1x1 Project)의 ONNX 연산자 구조
  - `onnx-mlir` / `torch-mlir`를 통한 ONNX → TOSA / Linalg 변환 경로 이해
  - 레이아웃 변환(NCHW vs. NHWC)이 메모리 접근 패턴과 벡터화에 미치는 영향
  - 정적 Shape 추론과 동적 Shape 처리 전략
- **4장. TOSA와 Linalg Dialect: 구조적 텐서 연산과 대수적 퓨전**
  - TOSA(Tensor Operator Set Architecture)의 역할: 정규화·양자화 친화적 중간 계층
  - Linalg Dialect의 핵심: `linalg.generic`, Indexing Maps(Affine Map), Iterator Types(`parallel` vs. `reduction`)
  - Conv2D + BatchNorm 폴딩(Constant Folding)과 Elementwise(ReLU6/Clamp, Residual Add) 퓨전
  - `linalg.conv_2d_nhwc_hwcf` 및 `linalg.depthwise_conv_2d_nhwc_hwc`의 구조 해부
- **5장. TableGen(ODS)과 DRR로 나만의 커스텀 Dialect·패스 작성하기**
  - MLIR 컴파일러 확장 구조: TableGen ODS(Operation Definition Specification)
  - DRR(Declarative Rewrite Rules)과 C++ `RewritePattern`으로 커스텀 퓨전 패스 구현 (예: `Conv + Bias + ReLU6` 또는 `Bias + SiLU/HardSwish` 패턴 매칭)
  - 패스 파이프라인 구성과 `mlir-opt` + `FileCheck` 기반 컴파일러 단위 테스트 작성법

### 3부: 스케줄링, 메모리, 그리고 GPU/NVVM Lowering (6--9장)
- **6장. Transform Dialect 마스터하기: Tiling, Fusion, Padding, Vectorization**
  - 왜 C++ 패스 하드코딩 대신 **Transform Dialect**로 스케줄을 선언적으로 제어하는가
  - `transform.structured.tile_using_for` / `tile_using_forall`로 2단계 타일링(Block-level + Thread-level)
  - Producer-Consumer 타일 퓨전(`transform.structured.fuse_into_containing_op`)으로 중간 텐서의 DRAM 왕복 제거
  - 경계 패딩(Padding), `im2col` 변환 대 직접 타일링(Direct Tiled Conv2D) 트레이드오프
- **7장. Tensor에서 MemRef로: One-Shot Bufferization과 공유 메모리 최적화**
  - 값 의미론(Tensor SSA)에서 메모리 의미론(MemRef)으로의 전환: `one-shot-bufferize`
  - 인플레이스 버퍼 재사용, 별칭(Alias) 분석, 불필요한 `memref.copy` 제거
  - GPU 공유 메모리(Shared Memory, address space 3) 승격(`promote`)과 뱅크 충돌(Bank Conflict) 회피 패딩
  - 메모리 코얼레싱(Coalescing)과 레지스터 압력(Register Spilling) 균형 잡기
- **8장. Jetson Nano(sm_53) 기본 경로: Linalg → SCF → GPU → NVVM → PTX**
  - `gpu.launch` 매핑: `scf.forall` → `gpu.block_id` / `gpu.thread_id`
  - `sm_53` Maxwell 아키텍처에 맞춘 SIMT 커널 Lowering (`convert-gpu-to-nvvm`, `nvvm-attach-target{chip=sm_53}`)
  - `gpu-module-to-binary`로 PTX 및 CUBIN 생성, `ptxas` 레지스터·공유 메모리 리소스 리포트 해석
  - MobileNetV2 Depthwise Conv2D + Pointwise 1x1 GEMM 커널의 `sm_53` 튜닝 실전
- **9장. Jetson Orin Nano(sm_87) 확장 경로: Vector·NVGPU·Tensor Core(`mma.sync`) Lowering**
  - Ampere `sm_87`의 3세대 Tensor Core와 `mma.sync.aligned.m16n8k16` 명령어 구조
  - `vector.contract` → `nvgpu.mma.sync` → `nvvm.mma.sync` Lowering 파이프라인
  - 소프트웨어 파이프라이닝과 비동기 복사(`cp.async`, `nvgpu.device_async_copy`)로 글로벌 메모리 지연 은닉
  - 동일 ResNet-18 1x1/3x3 Conv(Implicit GEMM)에 대한 `sm_53` vs. `sm_87` 생성 PTX 및 Roofline 효율 비교

### 4부: 양자화, 엣지 런타임, 프로파일링, 그리고 종단간 프로젝트 (10--12장)
- **10장. 엣지 추론을 위한 양자화(FP16 / INT8) Lowering과 정확도 검증**
  - Quant Dialect(`!quant.uniform<i8:f32, scale:zp>`)와 TOSA `tosa.rescale` 의미론
  - Per-Tensor vs. Per-Channel 양자화, INT8 `dp4a`(`sm_53` 제약 vs. `sm_61+`/`sm_87` `mma.sync` INT8 지원 차이!)
  - Jetson Nano(`sm_53`에서 FP16 native 2x 처리량 `hfma2` vs. INT8 에뮬레이션 한계)와 Orin Nano(`sm_87` INT8 Tensor Core)의 정직한 하드웨어 선택 기준
  - ONNX Runtime 기준 출력과의 수치 오차(Max Abs Error, Cosine Similarity, Top-1 정확도) 검증 자동화
- **11장. 크로스 컴파일, ARM64 호스트 런타임, 그리고 Nsight 프로파일링**
  - x86_64 호스트에서 ARM64 + CUDA(`aarch64-linux-gnu` + `sm_53`/`sm_87`) 크로스 컴파일 파이프라인
  - MLIR CUDA Runtime Wrapper(`libmlir_cuda_runtime.so`)와 경량 C++ 추론 드라이버 작성
  - `tegrastats`, NVIDIA Nsight Systems(`nsys`), Nsight Compute(`ncu`)로 커널 점유율(Occupancy), 메모리 대역폭, Warp Stall 원인 진단
  - ONNX Runtime / TensorRT 대비 성능 격차 분석 및 실무 적용 판단 기준
- **12장. 종단간 캡스톤: MobileNetV2 ONNX → MLIR → Jetson Nano & Orin Nano 최적화 파이프라인**
  - 1--11장을 하나로 묶은 실행 가능한 Python/MLIR 컴파일러 드라이버와 C++/CUDA 실행 하네스
  - 단계별 최적화 프로그레션 (Naive Lowering → BN/ReLU6 퓨전 → 2D Tiling → Shared Memory Promotion → FP16/Tensor Core)
  - 엣지 AI 컴파일러의 다음 지평: IREE, Triton, MLIR-Transform 자동 탐색(Auto-tuning)

### 부록
- **부록 A**: MLIR 핵심 Dialect·Pass·`mlir-opt` 명령어 치트시트 및 `sm_53` vs `sm_87` 하드웨어 스펙 비교표
- **부록 B**: 주요 연습 문제 해답 가이드 및 컴파일러 디버깅 체크리스트 (`--mlir-print-ir-after-all`, `FileCheck`, `ptxas -v`)
