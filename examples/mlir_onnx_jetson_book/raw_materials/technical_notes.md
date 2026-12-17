# Technical Reference Notes: MLIR ONNX-to-Jetson Optimization (sm_53 & sm_87)

## 1. Accurate Hardware Specifications (DO NOT CONFUSE sm_53 vs sm_87)

| Spec | Jetson Nano (Original) | Jetson Orin Nano (8GB) |
|---|---|---|
| GPU Architecture | NVIDIA Maxwell (2nd Gen) | NVIDIA Ampere |
| Compute Capability | `sm_53` (PTX ISA >= 4.2) | `sm_87` (PTX ISA >= 7.2 / 7.5+) |
| CUDA Cores | 128 (1 SM) | 1024 (8 SMs) |
| Tensor Cores | **None (0)** | **32 (3rd Gen Tensor Cores)** |
| INT8 `dp4a` / Tensor Core | **No hardware `dp4a`** (introduced in Pascal `sm_61`); INT8 requires unpacking to FP16/INT32 or software emulation | **Full INT8/FP16/TF32 Tensor Core** (`mma.sync.aligned.m16n8k16` FP16, `m16n8k32` INT8) |
| FP16 Native Compute | Supports FP16x2 (`hfma2` on Tegra X1 `sm_53`, ~2x FP32 throughput) | Native FP16 Tensor Core + FP16x2 CUDA Core |
| Shared Memory per SM | 64 KB (48 KB default per block) | Up to 164 KB configurable per SM (shared with L1) |
| Async Copy (`cp.async`) | **Not supported** (Ampere `sm_80+` feature) | **Supported** (`nvgpu.device_async_copy` → `cp.async.ca/cg`) |
| CPU Host | Quad-core ARM Cortex-A57 (ARMv8-A, 64-bit) | 6-core ARM Cortex-A78AE (ARMv8.2-A, 64-bit) |
| Memory & Bandwidth | 4 GB LPDDR4, 25.6 GB/s (Unified) | 8 GB LPDDR5, 68 GB/s (Unified) |
| Typical Power Envelope | 5W / 10W | 7W / 15W (or 25W Super mode) |

**CRITICAL ACCURACY RULES**:
1. Never claim Jetson Nano (`sm_53`) has Tensor Cores, `dp4a`, or `cp.async`.
2. Explicitly explain why FP16 (`f16` / `vector<2xf16>`) is the primary compute acceleration path on `sm_53`, while `nvgpu.mma.sync` + `cp.async` + INT8 Tensor Core unlock massive speedups on Orin Nano (`sm_87`).
3. Never fabricate fake measured millisecond timings on real Jetson hardware. When illustrating performance concepts, clearly label Roofline analytical models or educational micro-estimates as analytical/illustrative models, and provide real reproducible `nsys`/`ncu`/`tegrastats` measurement commands and scripts.

## 2. Target ONNX Models: MobileNetV2 & ResNet-18
- **ResNet-18**:
  - Standard 3x3 Conv2D (`linalg.conv_2d_nhwc_hwcf`), BatchNormalization (folded into Conv weights & bias during inference), ReLU, Residual `Add` (fused as producer-consumer elementwise), GlobalAveragePool, Gemm (FC).
  - Compute-bound on standard 3x3 convolutions (`C_in=64..512`, `C_out=64..512`) -> great fit for Implicit GEMM / `im2col` + tiled GEMM + Tensor Core `mma.sync` on `sm_87`.
- **MobileNetV2**:
  - Inverted Residual Bottleneck blocks:
    1. `1x1 Pointwise Conv` (Expand) -> essentially a **GEMM** (`(N*H*W, C_in) x (C_in, C_exp)`), compute-heavy, great for 2D block/thread tiling & Tensor Cores.
    2. `3x3 Depthwise Conv` (`groups = C`, `linalg.depthwise_conv_2d_nhwc_hwc`) -> **low Arithmetic Intensity (memory-bandwidth bound!)**, poor utilization on naive GEMM; requires register/shared-memory input halo tiling and aggressive fusion with preceding/following ReLU6 (`arith.minimumf`/`arith.maximumf`) to avoid DRAM round-trips.
    3. `1x1 Pointwise Conv` (Project) + optional Residual Add.
  - Perfect pedagogical contrast: MobileNetV2 forces the compiler engineer to solve BOTH compute-bound GEMM (`1x1`) AND memory-bound stencil (`3x3 depthwise`).

## 3. Authentic Pure-MLIR Lowering Pipeline

### Stage A: Frontend Ingestion & High-Level Normalization
- ONNX model (`mobilenetv2.onnx` / `resnet18.onnx`) inspected via Python `onnx` / `onnx.shape_inference`.
- Ingestion paths:
  - `onnx-mlir` (`onnx` dialect → `krnl` / `tosa` / `linalg`) or `torch-mlir` (`torch-mlir-opt` / `onnx_to_torch` → `tosa` / `linalg-on-tensors`).
- High-level passes:
  - BatchNorm folding into Conv2D weights/bias (constant folding at graph/ONNX/TOSA level).
  - Layout canonicalization: NCHW → NHWC (`linalg.conv_2d_nhwc_hwcf`, `linalg.depthwise_conv_2d_nhwc_hwc`) so channel dimension `C` is innermost contiguous for coalesced vector loads.
  - Elementwise fusion: `--linalg-fuse-elementwise-ops` merges `Conv + Bias + ReLU6` (`arith.maximumf` + `arith.minimumf`) into a single `linalg.generic` region or fused tile loop.

### Stage B: Schedule Transformation via Transform Dialect
- Keep payload IR (`linalg.*`) clean and separate from schedule IR (`transform.named_sequence`).
- Key Transform Dialect ops (LLVM/MLIR 18–20 conventions):
  - `transform.structured.match ops{["linalg.matmul"]}` / `linalg.conv_2d_nhwc_hwcf`
  - `transform.structured.tile_using_forall` (maps outer tiles to `gpu.block<y>`, `gpu.block<x>` and inner tiles to `gpu.thread<y>`, `gpu.thread<x>`)
  - `transform.structured.fuse_into_containing_op` (fuses producer/consumer elementwise or activation ops directly inside tile loops)
  - `transform.structured.pad` (pads non-divisible tile boundaries for clean vectorization)
  - `transform.structured.vectorize_children_and_apply_patterns` (lowers inner tile ops to `vector.transfer_read`, `vector.contract`, `vector.transfer_write`)
- Run with: `mlir-opt input.mlir --transform-interpreter --canonicalize --cse`

### Stage C: Bufferization & Memory Hierarchy Optimization
- `--one-shot-bufferize="bufferize-function-boundaries allow-return-allocs-from-loops"` converts value-semantic `tensor<...>` to memory-semantic `memref<...>`.
- `--buffer-deallocation-pipeline` or host/device memory management (`gpu.alloc` / `gpu.memcpy` / `gpu.dealloc`).
- Shared memory promotion: `memref<... , #gpu.address_space<workgroup>>` (address space 3 in NVVM) with padding (e.g., `+ 4` or `+ 8` elements on inner stride) to prevent 32-bank shared memory bank conflicts.

### Stage D: Target-Specific GPU/NVVM Lowering (`sm_53` vs `sm_87`)
- Common GPU mapping:
  - `--gpu-map-parallel-loops` / `--convert-forall-to-gpu`
  - `--gpu-kernel-outlining` (splits host `func.func` and device `gpu.module`)
  - `--lower-affine --convert-scf-to-cf`
- **Jetson Nano (`sm_53`) path**:
  - Vector lowering via SIMT thread-level vectorization (`vector.contract` → outer product / FMA / `vector<2xf16>`).
  - `--nvvm-attach-target="chip=sm_53 features=+ptx65 O=3"` (or compatible CUDA toolkit PTX version for JetPack 4.x CUDA 10.2 / modern cross-compile `ptxas`). Note JetPack 4.6.x on original Jetson Nano ships with CUDA 10.2 (PTX 6.5), so targeting `sm_53` requires matching PTX ISA version to the target driver!
  - `--convert-gpu-to-nvvm --reconcile-unrealized-casts --gpu-to-llvm --gpu-module-to-binary="format=isa"` (or `format=fatbin`).
- **Jetson Orin Nano (`sm_87`) path**:
  - JetPack 5.x/6.x ships with CUDA 11.4 / 12.2+ (PTX 7.5–8.x).
  - Tensor Core path: `vector.contract` → `nvgpu.mma.sync` (`m16n8k16` FP16, `m16n8k32` INT8) + `nvgpu.device_async_copy` (`cp.async`) + software pipelining (`scf.for` multi-stage shared memory double/triple buffering).
  - `--nvvm-attach-target="chip=sm_87 features=+ptx80 O=3"` → `--convert-nvgpu-to-nvvm --convert-gpu-to-nvvm --gpu-module-to-binary="format=fatbin"`.

### Stage E: Host Runtime, Cross-Compilation, and Verification
- Host LLVM IR lowering: `--convert-func-to-llvm --convert-memref-to-llvm --reconcile-unrealized-casts` → `mlir-translate --mlir-to-llvmir` → `llc -mtriple=aarch64-linux-gnu -mcpu=cortex-a57` (Nano) or `-mcpu=cortex-a78ae` (Orin Nano).
- Link against `libmlir_cuda_runtime.so` (or custom thin CUDA Driver API wrapper using `cuModuleLoadData` / `cuLaunchKernel`).
- Numerical verification harness: compare MLIR compiled output tensor against ONNX Runtime FP32 reference (`np.max(np.abs(a - b))`, `np.allclose`, cosine similarity).
- Profiling tools:
  - `ptxas -v --gpu-name=sm_53` / `sm_87` (registers per thread, spill stores/loads, shared memory bytes)
  - `tegrastats` (GPU/EMC utilization, memory bandwidth, thermal throttling)
  - `nsys profile` (timeline, host-device launch overhead, H2D/D2H copy bottlenecks)
  - `ncu --set full` (Roofline chart, Achieved Occupancy, Warp Stall reasons, L1/L2/DRAM hit rates — note `ncu` supports Turing/Ampere `sm_75+` including Orin Nano `sm_87`, whereas Maxwell `sm_53` uses legacy `nvprof` / Nsight Systems!).

## 4. Pedagogical & Code Quality Standards
- Every chapter should open with a clear concrete problem (e.g., "Why did our naive Conv2D run at only 8% of peak bandwidth on Jetson Nano?") and build intuition before syntax.
- Include executable/compilable Python scripts (ONNX inspection, Roofline calculation, BN folding, numerical verification, MLIR IR generation) and authentic MLIR IR (`.mlir`), TableGen (`.td`), and C++ snippets.
- Every Python code listing must be syntactically valid Python 3.10+.
- Clearly label MLIR IR listings with `language=C` or plain listings (avoiding unescaped Unicode inside `lstlisting` or ensuring clean formatting) and verify all LaTeX compiles cleanly with zero undefined refs/citations and clean figures.
- Include rich visual diagrams (Matplotlib Roofline plots for `sm_53` vs `sm_87`, MLIR multi-level lowering pipeline architecture, 2D tiling & shared memory bank layout, `im2col` vs direct depthwise halo, software pipelining `cp.async` timeline).
