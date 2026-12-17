# Slide-grounded technical notes: CMU 15-474/674 Neural Graphics (Lectures 01–14)

Source: 14 lecture slide decks (`NG_Lecture_01.pdf` – `NG_Lecture_14.pdf`) and `syllabus.pdf` from CMU 15-474/674 Neural Graphics (Fall 2026, Prof. Omid Dadfar).

**Language Requirement:** Write the ENTIRE book in natural, warm, beginner-friendly Korean (한국어), introducing English technical terms (BRDF, Ray Tracing, Radiance, NeRF, 3D Gaussian Splatting, Optical Flow, Compute Shader, Cooperative Vectors, Differentiable Rendering, Inverse Kinematics 등) with plain-Korean explanations and intuitive analogies.

**Pedagogical Contract:** Do NOT write a slide-by-slide transcript. Group lectures into logical Parts & Chapters, unpack compressed slide bullets into full causal explanations, define every prerequisite gently before using it, and include small worked Python/PyTorch/pseudocode examples.


---
## Lecture 01: Introduction (`NG_Lecture_01.pdf`, 52 content slides)

### [NG_Lecture_01.pdf p.1] Introduction

### [NG_Lecture_01.pdf p.2] • Course Introduction
- • Logistics
- • Graphics Pipeline Review
### [NG_Lecture_01.pdf p.3] Why does this course exist?

### [NG_Lecture_01.pdf p.4] Why Does This Course Exist?
- • To develop 3D 'AAA' games
- • Neural methods get you higher fidelity at real-time
- framerates (DLSS, neural denoising)
- Cyberpunk 2077: Phantom Liberty (2023) CD Projekt RED
### [NG_Lecture_01.pdf p.5] Why Does This Course Exist?
- • To develop 3D 'AAA' games
- • Neural methods get you higher fidelity at real-time
- framerates (DLSS, neural denoising)
- • To develop simple mobile games
- • Neural methods get you smaller assets and lighter
- compute (neural texture compression)
- Among Us (2018) Innersloth Games
### [NG_Lecture_01.pdf p.6] Why Does This Course Exist?
- • To develop 3D 'AAA' games
- • Neural methods get you higher fidelity at real-time
- framerates (DLSS, neural denoising)
- • To develop simple mobile games
- • Neural methods get you smaller assets and lighter
- compute (neural texture compression)
- • To develop film & virtual production
### [NG_Lecture_01.pdf p.7] Why Does This Course Exist?
- • To develop 3D 'AAA' games
- • Neural methods get you higher fidelity at real-time
- framerates (DLSS, neural denoising)
- • To develop simple mobile games
- • Neural methods get you smaller assets and lighter
- compute (neural texture compression)
- • To develop film & virtual production
### [NG_Lecture_01.pdf p.8] What This Course Is About

### [NG_Lecture_01.pdf p.9] What This Course Is NOT About
- • This is not an [Pytorch, Python, OpenGL] programming course
- • But we will analyze and critiquing these design of these systems
- • I expect you to know or pick up these systems as we go
- • Many excellent resources!
### [NG_Lecture_01.pdf p.10] • Course Introduction
- • Logistics
- • Graphics Pipeline Review
### [NG_Lecture_01.pdf p.11] Schedule

### [NG_Lecture_01.pdf p.13] • 20% Paper Discussion
- • 40% Assignments
- • 40% Self-Selected Final Project
### [NG_Lecture_01.pdf p.14] Group Paper Presentation
- • 10% Paper Discussion [Group]
- • Pick a paper as a class
- • Read before class
- • Spend lecture discussing paper
- • Must be present & participate for credit!
- • Not required to be an expert on the paper, but should have a good
- understanding of the higher ideas
### [NG_Lecture_01.pdf p.15] Individual Paper Presentation
- • 10% Paper Discussion [Individual]
- • Pick a paper individually
- • Read before class
- • Give a short presentation about the paper
- • Must be present for credit!
- • Not required to be an expert on the paper, but should have a good
- understanding of the higher ideas
### [NG_Lecture_01.pdf p.17] Project
- • 40% Self-Selected Final Project
- • Expected to take half the course
- • Groups of 1-3
- • Expected project size grows 1.75x for 2 people, and 2.25x for 3 people
- • Communication limits processor speedups just like it limits group efficiency
- • Must fit course scope of graphics + machine learning
- • We have a couple ideas if you are lost
- [p.18] Where This Course Lives
### [NG_Lecture_01.pdf p.20] On The Machine Learning End (10301)
- •
- Neural Networks / MLPs
- Gradient Descent & Backpropagation
- Optimizers (SGD, Adam)
- Overfitting / Regularization
- Automatic Differentiation
- CNNs / RNNs
- [p.21] What We Really Want From You
- [p.22] • Course Introduction
- [p.23] The 3D Rendering Problem
- [p.24] Real Time Graphics Pipeline Entities
- [p.25] Real Time Graphics Pipeline Operations
- [p.26] Real Time Graphics Pipeline Operations
- [p.27] Assembling Vertices
- [p.29] Vertex Shader
- [p.30] Vertex Shader
- [p.31] Vertex Shader
- [p.32] Geometry Shader
- [p.33] Geometry Shader (Clipping)
- [p.34] Change Of Space
- [p.35] Transform To Screen Coordinates
- [p.36] Fragment Shader
- [p.37] Texturing
- [p.38] Texturing
- [p.39] The Texture Pipeline
- [p.40] Texture Atlas
- [p.41] Frame-Buffer Operations
- [p.42] Stencil Test
- [p.43] Depth Test
- [p.44] Depth Test
- [p.45] Early occlusion-culling (“early Z”)
- [p.46] The 3D Graphics Pipeline
- [p.47] 3D Graphics Systems Stack
- [p.48] What about the hardware?
- [p.49] Graphics Processing Unit
- [p.51] Level of Abstraction
- [p.52] Support/Lack Of Support

---
## Lecture 02: Introduction: Algorithms (`NG_Lecture_02.pdf`, 40 content slides)

### [NG_Lecture_02.pdf p.1] Introduction: Algorithms

### [NG_Lecture_02.pdf p.2] • Learning Fundamentals
- • Neural Architectures
- • Generative Models
### [NG_Lecture_02.pdf p.4] Multi Layer Perceptron
- • Fully connected (dense) feed-forward neural networks
- where information flows strictly in one direction
- • Each layer resizes the data
- Learnable
- connections
- • Combines linear projections with non-linear activation
- functions to learn complex, non-linear mappings:
### [NG_Lecture_02.pdf p.5] Forward Propagation
- • Inference stage
- • Input data passes sequentially through the network's
- layers to generate a prediction
- • During training:
- • Loss Computation: The prediction is compared
- against the ground truth 𝑦 using a Loss Function 𝐿 to
- quantify the model's error.
### [NG_Lecture_02.pdf p.6] Backwards Propagation
- • Uses Chain Rule of calculus to compute the gradient of
- the loss function with respect to every weight and bias in
- the network
- 𝜕𝐿
- 𝜕𝐿 𝜕𝑎
- =
- ⋅
### [NG_Lecture_02.pdf p.7] Optimization
- • Backprop provides the gradient, the optimizer
- decides how to use it
- • Gradient Descent: step the weights opposite
- the gradient
- • Learning Rate: sets step size
- • Too high diverges, too low crawls
- • Momentum: accumulates past gradients
### [NG_Lecture_02.pdf p.8] Optimization
- 𝑔𝑡 = ∇𝜃 ℒ 𝜃𝑡
- SGD
- 𝜃𝑡+1 = 𝜃𝑡 − 𝜂 𝑔𝑡
- 𝑣𝑡 = 𝜇 𝑣𝑡−1 + 𝑔𝑡
- SGD w/ Momentum
- 𝜃𝑡+1 = 𝜃𝑡 − 𝜂 𝑣𝑡
- Adam
### [NG_Lecture_02.pdf p.9] Activation Functions
- • Without nonlinearity, stacked linear layers
- collapse to a single linear map
- • Activations insert nonlinearity between
- layers, letting networks fit complex functions
- • ReLU: max(0, x)
- • fast, sparse, the default for MLPs and CNNs
- • Sigmoid / Tanh: squashing functions, but prone
### [NG_Lecture_02.pdf p.10] Loss Functions
- • The loss defines what is “good”
- • The model optimizes exactly what you measure
- in your loss
- • L2 / MSE: smooth, penalizes large errors, tends to blur
- • L1 / MAE: sharper edges, more robust to outliers
- • Perceptual Losses (LPIPS, SSIM): match human
- perception, not per-pixel error
### [NG_Lecture_02.pdf p.11] Latent Space
- • When performing MLP operations, we are reducing the
- dimensionality of data
- • Raw data like a 512 x 512 image contains massive
- redundancy
- • A latent space strips away the noise and pixel-level
- details, retaining only the essential semantic features
- • Ex: shape, color, pose
### [NG_Lecture_02.pdf p.12] Autoencoder
- Loss function ensures that reconstructed data best matches input data
- Forces model to learn important features with a limited amount of data
- Backbone of neural compression algorithms
### [NG_Lecture_02.pdf p.13] Deep Neural Networks
- Can get pretty deep quickly…
### [NG_Lecture_02.pdf p.14] • Learning Fundamentals
- • Neural Architectures
- • Generative Models
### [NG_Lecture_02.pdf p.15] What about for images?
- A 200x200 RGB image has 200 x 200 x 3 = 120,000 inputs.
- Requires 120,0002 = 120million weights for first layer!
### [NG_Lecture_02.pdf p.16] Convolutional Neural Networks
- • Two geometric assumptions:
- • Spatial Locality: Pixels close to each other are highly
- correlated and form meaningful features (edges,
- textures).
- • Translation Invariance: An object (like a cat) retains
- the same meaning whether it appears in the top-left
- corner or the bottom-right corner.
- [p.17] Pooling Layers
- [p.18] CNN Architectures
- [p.19] CNN Architectures
- [p.20] CNN Architectures
- [p.21] Residual Layers
- [p.22] Residual Network
- [p.23] Autoencoder / U-Net
- [p.24] Recurrent Neural Networks
- [p.25] Recurrent Neural Networks
- [p.26] Self Attention
- [p.27] Self Attention
- [p.28] Self Attention
- [p.29] Multi-Head Attention
- [p.30] Multi-Head Attention
- [p.31] Q: How to ensure heads end up learning distinct mappings?
- [p.32] • Learning Fundamentals
- [p.33] Variational Autoencoders (VAEs)
- [p.34] Generative Adversarial Networks (GANs)
- [p.35] What about LLMs?
- [p.36] The Transformer
- [p.37] The Transformer
- [p.38] Positional Encoding
- [p.39] The Transformer
- [p.40] The Transformer
- [p.41] The ”Looping” Transformer

---
## Lecture 03: Introduction: Architecture (`NG_Lecture_03.pdf`, 31 content slides)

### [NG_Lecture_03.pdf p.1] Introduction: Architecture

### [NG_Lecture_03.pdf p.2] • Graphics Architectures
- • ML Architectures
- • ML Frameworks
### [NG_Lecture_03.pdf p.3] Graphics Processing Unit
- • Developed to efficiently scale the 3D Graphics Pipeline
- • Every step was fixed function
- • General Purpose Graphics Processing Unit (GPGPU)
- • Allowed for customizable nodes known as shaders
- • What shaders do we have?
- • Vertex shader
- • Geometry shader
### [NG_Lecture_03.pdf p.4] Unified GPUs
- • Example: Apple M4 Pro
- • 10 high performance cores
- • 4 high efficiency (low power) cores
- • 20 core GPU
- • Fixed-function media engine for video encoding/decoding
- • Frees up CPU + GPU during rendering
- • Neural engine for more efficient machine learning tasks
### [NG_Lecture_03.pdf p.5] GPU Architecture

### [NG_Lecture_03.pdf p.6] GPU Architecture

### [NG_Lecture_03.pdf p.7] Compute Shaders
- • Also known as GPU Compute
- • The field of GPU hardware concerned with anything that is
- not computer graphics
- • Data science
- • Mathematics
- • Machine Learning
- • The GPU is good at doing a lot of dumb work
### [NG_Lecture_03.pdf p.8] CUDA
- • Designed by Ian Buck at NVIDIA, circa 2007
- • Alternative architecture definition for Tesla-class GPU
- hardware
- • Provided a “compute mode” interface
- • Tesla was the first “unified shading” GPU
- • All shaders had the same access and
- instruction set
### [NG_Lecture_03.pdf p.9] CUDA Programming Model
- • CUDA threads are grouped into thread blocks
- • Threads in a block are not independent. They can
- cooperate to process shared data
- • Threads communicate through __shared__ variables
- • Threads barrier via syncthreads()
- Lecture
- Lecture03
### [NG_Lecture_03.pdf p.10] CUDA Programming Model
- • Thread blocks (and the overall "grid" of blocks) can be
- organized in 1D, 2D, or 3D arrangements of threads
- • Convenience: many (CUDA programs operate on n-D
- grids)
- • Thread blocks (often) represent independent execution
- • Threads in a thread block executed simultaneously on same
- GPU core
### [NG_Lecture_03.pdf p.11] Memory Hierarchy
- • GPUs have a tiered memory system:
- • The smaller the faster
- • It’s faster to search for something in your room
- than your entire house
- • Memory wall: moving data often costs more than
- the math itself
- • Most neural graphics workloads are memorybound, not compute-bound
### [NG_Lecture_03.pdf p.12] Memory Hierarchy
- Level
- Typical size
- Bandwidth
- Latency
- Registers
- ~256 KB per SM
- ~tens of TB/s
### [NG_Lecture_03.pdf p.13] Latency Hiding
- • A single memory access can cost hundreds of cycles
- • GPUs hide this latency by keeping many warps in
- flight at once
- • While one warp waits on memory, the scheduler
- runs another
- • Occupancy: how many warps are active vs. the hardware
- maximum
### [NG_Lecture_03.pdf p.14] • Graphics Architectures
- • ML Architectures
- • ML Frameworks
### [NG_Lecture_03.pdf p.15] Apple Neural Engine
- •
- Highly scaling, 16-core coprocessor
- •
- Peak Throughput: Up to 38 TOPS
- •
- Fabrication Node: TSMC’s second-generation 3nm process
- •
- [p.16] Google TPU
- [p.17] Nvidia Blackwell
- [p.18] Tensor Cores
- [p.19] Numerical Precision
- [p.20] Quantization
### [NG_Lecture_03.pdf p.21] • Graphics Architectures
- • ML Architectures
- • ML Frameworks
- [p.22] Python
- [p.23] Numpy
- [p.24] Numpy
- [p.25] Neural Frameworks
- [p.26] Automatic Differentiation
- [p.27] PyTorch vs Tensorflow
- [p.28] Deployment
- [p.29] Open Neural Network Exchange (ONNX)
- [p.30] CoreML (Apple)
- [p.31] Neural Model Lifetime

---
## Lecture 04: Neural Texture Compression (`NG_Lecture_04.pdf`, 41 content slides)

### [NG_Lecture_04.pdf p.1] Neural Texture Compression

### [NG_Lecture_04.pdf p.2] • Texturing
- • Classic Texture Compression
- • Neural Texture Compression
### [NG_Lecture_04.pdf p.3] Texturing: Layered Materials

### [NG_Lecture_04.pdf p.4] Texturing: Normal Mapping
- Texture perturbs surface normal
- High-resolution surface geometry
### [NG_Lecture_04.pdf p.5] Texturing: Environment Mapping

### [NG_Lecture_04.pdf p.6] Texturing: Ambient Occlusion

### [NG_Lecture_04.pdf p.7] Texture Coordinates
- • Texture coordinates linearly interpolate over triangle
- • Each vertex has a coordinate (u, v) in texture space
- • Can use barycentric coordinates to interpolate texture coordinates anywhere on triangle
### [NG_Lecture_04.pdf p.8] Texture Coordinates

### [NG_Lecture_04.pdf p.9] Aliasing In Textures
- No prefiltering
- Texture prefiltering
### [NG_Lecture_04.pdf p.10] MipMap [L. Williams 83]
- Idea: prefilter texture data to remove high frequencies
### [NG_Lecture_04.pdf p.11] MipMap [L. Williams 83]
- • MipMap is a series of box filters, creating lower-resolution images at higher depths
- • Use the previous layer to compute the next layer
- • Stored as a single tiled image
- • Only 33.33333333…% more memory
### [NG_Lecture_04.pdf p.12] Computing Depth
- Idea: compute ratio of movement between screen and texture space
- • Small ratio -> magnification
- • Large ratio -> minification
### [NG_Lecture_04.pdf p.13] Trilinear Filtering

### [NG_Lecture_04.pdf p.14] Sponza
- Rendering
- Texture coordinates (u, v)
- Depth coordinate (d)
- Textures used:
### [NG_Lecture_04.pdf p.15] Texture Sampling Operation
- 1.
- 2.
- 3.
- 4.
- 5.
- 6.
- 7.
### [NG_Lecture_04.pdf p.16] Texture Sampling Operation
- 1.
- 2.
- 3.
- 4.
- 5.
- 6.
- 7.
### [NG_Lecture_04.pdf p.17] Memory Implications Of Texturing
- • Texture data footprint
- • Modern game scenes = many large textures
- • GBs of texture data in a scene (uncompressed 2K x 2K RGB is 12MB)
- • Texture bandwidth
- • 8 texels per tri-linear fetch
- • Modern GPU: billions of fragments/sec
- • A performant graphics system needs:
### [NG_Lecture_04.pdf p.18] • Texturing
- • Classic Texture Compression
- • Neural Texture Compression
### [NG_Lecture_04.pdf p.19] Texture Compression
- • Goal: reduce bandwidth requirements of texture access
- • Texture is read-only data
- • Compression can be performed off-line
- • Compression algorithms can take significant time
- • Decompression must be fast!
- • Lossless – reconstruction of original image possible
- • Lossy – reconstruction of original image impossible
### [NG_Lecture_04.pdf p.20] Indexed Colors
- • Idea: encode pixels as indices into a color dictionary
- • Lossless if small number of unique colors
- • Example: 8 colors
- • 3 bits per texel
- • 8 colors at 24 bits a color (RGB)
- • Total: 3n + 192 bits
- • What is the compression ratio?
### [NG_Lecture_04.pdf p.21] Per-Block Palette
- • Block-based compression scheme on NxN texel blocks
- • Many unique colors across an entire image
- • Can approximate all values in any NxN (for small N) texel region
- using only a few unique colors
- • Example: 4x4 block palette with 4 colors
- • 12 bytes for palette ([4 colors] x [24 bits per RGB])
- • 4 bytes for indices ([2 bits per texel] x [4x4 block])
- [p.22] S3TC
### [NG_Lecture_04.pdf p.23] S3TC
- Original
- Compressed
- Doesn’t always work
- Q: What colors 𝐶0 and 𝐶1 were chosen?
- [p.24] • Texturing
- [p.25] Latent Texture Features
- [p.26] Training Latent Features
- [p.27] Extra Level of Details
- [p.28] Extra Level of Details
- [p.29] A Case For Specialized Hardware
- [p.30] Block-Based Neural Compression
- [p.31] Backpropagating Texture Data
- [p.32] Texture Comparison
- [p.33] Quantization
- [p.34] Compressing Latent Features
- [p.35] Quantization-Aware Training
- [p.36] Modern API Implementations
- [p.37] Modern API Implementations
- [p.38] Nvidia RTX NTC SDK
- [p.39] Cooperative Vectors
- [p.40] Cooperative Vectors
- [p.41] Neural Texture Compression (2025) Nvidia

---
## Lecture 05: Neural Denoising (`NG_Lecture_05.pdf`, 59 content slides)

### [NG_Lecture_05.pdf p.1] Neural Denoising

### [NG_Lecture_05.pdf p.2] • Anti-Aliasing
- • Variance Reduction
- • Neural Super Sampling
### [NG_Lecture_05.pdf p.3] What is good sampling in rasterization?

### [NG_Lecture_05.pdf p.4] Aliasing
- • Undersampling high frequency signals results in aliasing
- • “Jaggies” in a single image
- • “loss of details” in shapes smaller than a pixel
- • Aliasing effects occur due to fact that renderers:
- • Casts a single ray per pixel
- • Casts the rays in a regular pattern
### [NG_Lecture_05.pdf p.5] Sampling
- • A “well-distributed” sampling technique should:
- • Distribute points evenly over the unit square
- • Minimizes clumps and gaps
- • Guarantee that points are no closer than some
- minimum distance
- • If enough samples are used, most techniques provide
- similar results
### [NG_Lecture_05.pdf p.6] Supersampling
- Idea: take more samples
### [NG_Lecture_05.pdf p.7] Resample To Display’s Pixel Rate
- Use box filter to average results
### [NG_Lecture_05.pdf p.8] Resampled Results
- This is known as anti-aliasing
### [NG_Lecture_05.pdf p.9] How do we take good samples?

### [NG_Lecture_05.pdf p.10] Uniform Sampling
- • Place samples uniformly apart in grid fashion
- • [ + ] Easy to compute
- • [ - ] We still have jagged edges, just at higher resolutions
- • [ - ] More samples needed
- • [ - ] Does not fix moiré pattern
### [NG_Lecture_05.pdf p.11] Random Sampling
- • Place samples randomly
- • [ + ] Easy to compute
- • [ - ] Introduces noise, noticeable at low resolutions
- • [ - ] Lack of distance between samples
### [NG_Lecture_05.pdf p.12] Jittered Sampling
- • Divide into N x N grid, place a sample randomly per grid cell
- • [ + ] Easy to compute
- • [ + ] A more constrained version of random sampling
- • [ - ] Ensures distance between samples, but not enough!
### [NG_Lecture_05.pdf p.13] N-Rooks Sampling
- • All samples start on the diagonal, randomly shuffle (x, y) coordinates
- until rooks condition satisfied
- • [ + ] Provides good sample sparsity
- • [ - ] Expensive to compute
- • [ - ] Possibility of not terminating
### [NG_Lecture_05.pdf p.14] Multi-Jittered Sampling
- • Jittering + n-rook sampling
- • [ + ] Provides good sample sparsity
- • [ + ] Easier to satisfy rook condition
- • [ - ] Expensive to compute
### [NG_Lecture_05.pdf p.15] Hammersley Sampling
- • Sample according to a fixed, well formed distribution
- • [ + ] Can pre-compute results
- • [ + ] Evenly distributed in 2D space
- • [ - ] No randomness in results
### [NG_Lecture_05.pdf p.16] Low-Discrepancy Sampling
- • In general, number of samples should be
- proportional to area
- • Discrepancy measures deviation from this ideal
- # of samples in 𝑺
- discrepancy of sample
- points 𝑿 in a region 𝑺
- area of 𝑺
### [NG_Lecture_05.pdf p.17] Low-Discrepancy Sampling
- • A uniform grid has the lowest discrepancy
- • Low-discrepancy patterns can still exhibit poor behavior
- • Want patterns to be anisotropic (no preferred direction)
### [NG_Lecture_05.pdf p.18] Blue Noise
- [ “blue noise” ]
- • Monkey retina exhibits blue noise pattern [Yellott 1983]
- • No preferred directions (anisotropic)
### [NG_Lecture_05.pdf p.19] How do we decide to take multiple samples?

- [p.20] Types of Anti-Aliasing
- [p.21] Types of Anti-Aliasing
- [p.22] Types of Anti-Aliasing
- [p.23] Types of Anti-Aliasing
- [p.25] What About Animations/Games?
- [p.26] Anti-Aliasing Toolbox
- [p.27] • Anti-Aliasing
- [p.28] We talked about good sampling in rasterization…
- [p.29] Continuous Vs. Discrete
- [p.30] Sampling Rays
- [p.31] Number Of Ray Samples
- [p.32] Number Of Ray Samples
- [p.33] Number Of Ray Bounces
- [p.34] Number Of Ray Bounces
- [p.35] • Anti-Aliasing
- [p.36] Denoising
- [p.37] Why Denoising?
- [p.38] Checkerboard Rendering
- [p.39] Going from 1080p -> 4K is 4x the amount of (brute force) work
- [p.40] Deep Learning Super Sampling
- [p.41] DLSS v1.0
- [p.42] DLSS v1.0
- [p.43] DLSS v2.0
- [p.44] DLSS Comparisons
- [p.45] DLSS Comparisons
- [p.46] DLSS Comparisons
- [p.47] DLSS Integration
- [p.48] DLSS Integration
- [p.49] DLSS v3.0
- [p.50] DLSS v3.0
- [p.51] DLSS v3.0
- [p.52] DLSS v3.0
- [p.53] DLSS v3.5
- [p.54] DLSS v4.0
- [p.55] DLSS v4.0
- [p.56] DLSS Benchmarks
- [p.57] DLSS Benchmarks
- [p.58] DLSS v5.0
- [p.59] DLSS v5.0 Backlash
- [p.60] DLSS Integration

---
## Lecture 06: Neural Interpolation (`NG_Lecture_06.pdf`, 35 content slides)

### [NG_Lecture_06.pdf p.1] Neural Interpolation

### [NG_Lecture_06.pdf p.2] • Optical Flow
- • Frame Interpolation
- • Latent Interpolation
### [NG_Lecture_06.pdf p.3] Optical Flow
- • Determine 2D screen-space velocity of visible objects in image
- • Computed between two images A and B
- Optical Flow SDK (2019) NVIDIA
### [NG_Lecture_06.pdf p.4] Optical Flow
- • James J. Gibson's foundational 1947 diagrams of optical
- flow fields
- • Visual perception research for WWII aviation
- • (a) Flyby over the landing field: Shows the optical flow
- pattern experienced by a pilot flying straight over a flat
- runway
- • (b) Landing: Shows the expanding flow field during a
### [NG_Lecture_06.pdf p.5] Optical Flow Video Interpolation
- • Can use optical flow to ‘push’ pixels
- • Optical flow can be computed bidirectionally
- • AtoB(x,y)
- • vector mapping where pixels in A land up in B
- • BtoA(x,y)
- • vector mapping where pixels in B land up in A
- • AtoB(x,y) is not equal to BtoA(x,y)
### [NG_Lecture_06.pdf p.6] Occlusion
- • Objects visible in one frame but not another
- • Highlights importance of bidirectional optical flow
- • Given a network to compute the optical flow from A-to-B,
- compute A-to-B and B-to-A in parallel
- • Simply swap order of inputs
- G. Zhang (2011)
### [NG_Lecture_06.pdf p.7] Major Assumption: ”Brightness Consistency"
- • The appearance of a scene surface point that is visible in both images A
- and B is the same in both images
- • Visible by Tailor expansion
### [NG_Lecture_06.pdf p.8] Major Assumption: ”Nearby Motion"
- • Gradient-constraint equation is insufficient to solve for motion
- • One equation, two unknowns: (∆x, ∆y)
- • Now we have an over-constrained system
- • Compute least squares solution
### [NG_Lecture_06.pdf p.9] Weighted Least Squares
- • Compute weighted least squares solution by minimizing:
- • (𝑥𝑖 , 𝑦𝑖 ) are pixels in region around (𝑥, 𝑦)
- • Weighting function w weights error contribution based on distance
- between (𝑥𝑖 , 𝑦𝑖 ) and (𝑥, 𝑦)
- • Gaussian fall-off
### [NG_Lecture_06.pdf p.10] Solve For Motion
- • Precompute partial derivatives Ix, Iy, It, from original images A and B
- • For each pixel (x,y): evaluate A0, B0, C0, A1, B1, C1, then solve for (∆x, ∆y) at (x,y)
### [NG_Lecture_06.pdf p.11] • Optical Flow
- • Frame Interpolation
- • Latent Interpolation
### [NG_Lecture_06.pdf p.12] Review: DLSS
- create optical
- flow map
- consume map to
- interpolate frames
### [NG_Lecture_06.pdf p.13] Upsampling Optical Flow
- D. Sun (2018)
- • Use this original flow field to compute higher order residuals
- • Useful for estimating non-linear motion
### [NG_Lecture_06.pdf p.14] Context-Aware Interpolation
- • Use classification unit to compute per-pixel context
- • Perform warping on images and contexts
- • Learn interpolation network to consider contexts when warping
- S. Niklaus (2018)
### [NG_Lecture_06.pdf p.15] Learning Optical Flow
- • K1 and K2 capture motion and resampling information
- • Spatially adaptive convolutions merge kernels together and apply
- warping to produce final interpolation
- x
- S. Niklaus (2020)
### [NG_Lecture_06.pdf p.16] Learning Optical Flow
- • Idea: jointly perform motion
- estimation and motion compensation
- in a single step
- • convolve input frames with
- spatially-varying kernels
- S. Niklaus (2020)
- [p.17] Issue: What if an object field moves faster than the
- [p.18] Video Restoration Transformer
- [p.19] Video Restoration Transformer
- [p.20] Video Restoration Transformer
- [p.21] • Optical Flow
- [p.22] Core "philosophical" shift:
- [p.23] Latent Diffusion Model for Video Frame Interpolation
- [p.24] Latent Diffusion Model for Video Frame Interpolation
- [p.25] Latent Diffusion Model for Video Frame Interpolation
- [p.26] Latent Diffusion Model for Video Frame Interpolation
- [p.27] Video Restoration Transformer
- [p.28] Enhanced Diffusion for High-quality Large-motion VFI
- [p.29] Enhanced Diffusion for High-quality Large-motion VFI
- [p.30] Enhanced Diffusion for High-quality Large-motion VFI
- [p.31] Scalable Diffusion Models with Transformers
- [p.32] Paradigm Shifts
- [p.33] Paradigm Shifts
- [p.34] Paradigm Shifts
- [p.35] Paradigm Shifts

---
## Lecture 07: Neural Shading (`NG_Lecture_07.pdf`, 34 content slides)

### [NG_Lecture_07.pdf p.1] Neural Shading

### [NG_Lecture_07.pdf p.2] • Compute Shaders
- • Hardware Neural Shading
- • Slang
### [NG_Lecture_07.pdf p.3] What Is A Shader?
- • In its most basic form, a shader is a piece of GPU code
- • Doesn’t even matter what the code does
- • Q: So then why call it a Shader?
- • Introduced by Pixar’s RenderMan in 1988
- • Name given to code that could shade a pixel
- • As GPUs became more programmable, shaders were
- so commonly run on the high-throughput
### [NG_Lecture_07.pdf p.4] Design Questions
- • Design issue: programmer convenience vs. application scope
- • Should we adopt a high-level (graphics specific) or low
- level (general/flexible) abstraction?
- • Ex: Should graphics concepts such as materials and
- lights be first class primitives?
- ShaderToy
- • Design issue: preserve high performance
### [NG_Lecture_07.pdf p.5] High Level: Shade Trees
- Diffuse
- Reflectance
- Albedo
- Texture
- Specular
- Reflectance
- Specular
### [NG_Lecture_07.pdf p.6] Low Level: Shading Languages
- • Goal: support description of a diverse set of materials and
- lighting conditions
- • Idea: allow application to extend graphics pipeline by
- providing a programmatic definition of shading function logic
- • Impractical for rendering system to constrain application to
- use a single parametric model for surface definitions, lighting,
- and shading
### [NG_Lecture_07.pdf p.7] Early graphics API’s
- • Parameterized materials and lighting
- • Prior to programmable shaders
- •
- glLight(light_id, parameter_id, parameter_value)
- • 10 parameters (e.g., ambient/diffuse/specular color, position, direction, attenuation coefficient)
- •
- glMaterial(face, parameter_id, parameter_value)
### [NG_Lecture_07.pdf p.8] Types of Shading Languages
- DirectX ---> HLSL
- Metal ---> Metal Performance Shaders
- OpenGL ---> GLSL
- WebGL ---> GLSL
- Vulkan ---> SPIR-V, GLSL & HLSL
- RenderMan ---> RSL
- Dota 2 (2013) IceFrog
### [NG_Lecture_07.pdf p.9] Imperative Programming Abstraction
- • Dictate the exact sequence of operations
- to change a system's state
- • Graphics pipeline is a state machine
- • Packages repetitive or complex machine
- logic into reusable commands
- // Uniform data
- sampler mySampler;
### [NG_Lecture_07.pdf p.10] Compute Shaders
- • Any GPU compute that is not computer graphics
- • Data science
- • Mathematics
- • The GPU is good at doing a lot of dumb work
- • Compute shaders provide a low-level abstraction
- that reflects the capabilities of hardware for
- general-purpose programming
### [NG_Lecture_07.pdf p.11] Dispatching Threads
- • Specify how to map instructions to hardware
- • CPU dispatches a grid of Thread Groups where
- each group contains a grid of individual Threads
- • Can specify the layout in 1D, 2D, or 3D purely
- for data mapping convenience
- • 3D layout: [numthreads(64, 1, 1)]
- • All data mapped to x index only
### [NG_Lecture_07.pdf p.12] Dispatching Threads
- • Specify how to map instructions to hardware
- • CPU dispatches a grid of Thread Groups where
- each group contains a grid of individual Threads
- • Can specify the layout in 1D, 2D, or 3D purely
- for data mapping convenience
- • 3D layout: [numthreads(64, 1, 1)]
- • All data mapped to x index only
- [p.13] CUDA
### [NG_Lecture_07.pdf p.14] CUDA
- CUDA (2022) NVIDIA
- [p.15] CUDA’s Popularity
- [p.16] • Compute Shaders
- [p.17] Paradigm Shift
- [p.18] DirectX
- [p.19] Metal
- [p.20] Vulkan
- [p.21] Tiled Matrix Multiplication
- [p.22] Tiled Matrix Multiplication
- [p.23] • Compute Shaders
- [p.24] Slang
- [p.25] Automatic Differentiation
- [p.26] Automatic Differentiation
- [p.27] PyTorch Vs Slang
- [p.28] Python Integration
- [p.29] Portability
- [p.30] Compiling To Metal
- [p.31] Compiling To Metal
- [p.32] Compiling To Metal
- [p.33] Advanced Example
- [p.34] Slang is a compiler.

---
## Lecture 08: Inverse Rendering (`NG_Lecture_08.pdf`, 34 content slides)

### [NG_Lecture_08.pdf p.1] Inverse Rendering

### [NG_Lecture_08.pdf p.2] • Forward Rendering
- • Inverse Rendering
- • Neural Sampling & Radiance Caching
### [NG_Lecture_08.pdf p.3] The Rendering Equation
- Radiance from point x’ to point x
- Visibility from point x’ to point x [1 if visible, 0 else]
- Radiance emitted from point x’ to point x
- Reflected energy [BRDF]
### [NG_Lecture_08.pdf p.4] The Rendering Equation [Reflectance]
- Radiance from point x’ to point x
- Visibility from point x’ to point x [1 if visible, 0 else]
- Radiance emitted from point x’ to point x
- Reflected energy [BRDF]
### [NG_Lecture_08.pdf p.5] Reflectance Functions
- Ideal Specular
- • Perfect mirror
- Ideal Diffuse
- • Uniform in all directions
- Glossy Specular
- • Majority of light in reflected direction
- Retroreflective
### [NG_Lecture_08.pdf p.6] There’s A Lot Of Materials

### [NG_Lecture_08.pdf p.7] The Rendering Equation [Lights]
- Radiance from point x’ to point x
- Visibility from point x’ to point x [1 if visible, 0 else]
- Radiance emitted from point x’ to point x
- Reflected energy [BRDF]
### [NG_Lecture_08.pdf p.8] Types of Lights
- • Lights treated as regular objects in most 3D
- applications
- • Apply transforms
- • Group
- • Animate
- • Problem: Rendering is a function of the
- number of lights used
### [NG_Lecture_08.pdf p.9] The Rendering Equation [Visibility]
- Radiance from point x’ to point x
- Visibility from point x’ to point x [1 if visible, 0 else]
- Radiance emitted from point x’ to point x
- Reflected energy [BRDF]
### [NG_Lecture_08.pdf p.10] Shadow Rays
- • Produces ‘hard’ shadows
- • Test if light source reaches point by tracing
- ray from point to light.
- • If no scene geometry hit, then visibility
- set to 1
- • Else 0
- • No extra code on programmer’s part
### [NG_Lecture_08.pdf p.11] Ambient Occlusion
- Light
- • Produces ‘soft’ shadows
- • Lights contribute different samples based on
- coverage
- • Doesn’t this look like a texture?
- • Yes! We can bake it into one as a precomputation.
- • Useful for video games. Bake
### [NG_Lecture_08.pdf p.12] The Rendering Equation [Illumination]
- Radiance from point x’ to point x
- Visibility from point x’ to point x [1 if visible, 0 else]
- Radiance emitted from point x’ to point x
- Reflected energy [BRDF]
### [NG_Lecture_08.pdf p.13] Direct VS Indirect Illumination
- • Direct Illumination: Direct path from emitter
- to point
- • Indirect Illumination: Multi-bounce path
- from emitter to point
- • We use the term ‘bounce’ to describe how
- many piecewise linear rays we can stich
- together to form a path
### [NG_Lecture_08.pdf p.14] Direct VS Indirect Illumination
- • Direct Illumination gives you efficiency
- • Very easy to render
- • Fairly straightforward in complexity
- • Comparable to rasterization in difficulty
- • Amendable to ray packeting
- • Easy to make real-time
- • Indirect (Global) Illumination gives you quality
### [NG_Lecture_08.pdf p.15] • Forward Rendering
- • Inverse Rendering
- • Neural Sampling & Radiance Caching
### [NG_Lecture_08.pdf p.16] Inverse Rendering
- • Forward rendering:
- • Input: 3D meshes, materials, light sources,
- camera parameters
- • Output: computes pixels on a screen
- • Inverse rendering:
- • Input: 2D images or video of the real world
- • Output: 3D meshes, materials, light sources,
- [p.17] Inverse Rendering
- [p.18] Inverse Rendering
- [p.19] Inverse Rendering
- [p.20] Initial Guess
- [p.21] Difficulties With Inverse Rendering
- [p.22] Difficulties With Inverse Rendering
- [p.23] Inverse Rendering Architecture
- [p.24] Multi-View Inverse Rendering
- [p.25] • Forward Rendering
- [p.26] When rendering,
- [p.27] Neural Importance Sampling
- [p.28] Neural Radiance Caching
- [p.29] Neural Radiance Caching
- [p.30] Neural Radiance Caching
- [p.31] Multi-Resolution Hash Grids
- [p.32] Multi-Resolution Hash Grids
- [p.33] Multi-Resolution Hash Grids
- [p.34] On-Device ML

---
## Lecture 09: Gaussian Splats (`NG_Lecture_09.pdf`, 40 content slides)

### [NG_Lecture_09.pdf p.1] Gaussian Splats

### [NG_Lecture_09.pdf p.2] • Rasterization
- • Gaussians
- • Gaussian Splats
### [NG_Lecture_09.pdf p.3] The Graphics Pipeline

### [NG_Lecture_09.pdf p.4] Perspective Projection
- (1,1,1)
- y
- z
- [ world coordinates ]
- x
- (-1,-1,-1)
- [ view coordinates ]
### [NG_Lecture_09.pdf p.5] Rasterization
- • Problem: displays don’t know what a triangle is or
- how to display one
- • But they do know how to display pixels!
- • Goal: convert draw instructions (shapes) into an
- buffer of pixels
- • SVG Example:
- color
### [NG_Lecture_09.pdf p.6] Rasterization
- For Each Triangle:
- For Each Pixel:
- If Pixel In Triangle:
- Pixel Color = Triangle Color
- c
- b
- a
### [NG_Lecture_09.pdf p.7] • Rasterization
- • Gaussians
- • Gaussian Splats
### [NG_Lecture_09.pdf p.8] Rasterization
- For Each Triangle:
- For Each Pixel:
- If Pixel In Triangle:
- Pixel Color = Triangle Color
- For Each Gaussian:
- For Each Pixel:
- If Pixel In Gaussian:
### [NG_Lecture_09.pdf p.9] Rasterization
- For Each Triangle:
- For Each Pixel:
- If Pixel In Triangle:
- Pixel Color = Triangle Color
- For Each Gaussian:
- For Each Pixel:
- If Pixel In Gaussian:
### [NG_Lecture_09.pdf p.10] 3D Gaussians
- 3D Gaussian Splatting Introduction (2024) Learn OpenCV
- A 3D gaussian is like an ellipsoid
- Stores RGBA data
### [NG_Lecture_09.pdf p.11] 3D Gaussians
- A Comprehensive Overview of Gaussian Splatting (2023) Kate Yurkova
- Parameterized by origin 𝜇, covariance Σ, density 𝜎, and color 𝑐
### [NG_Lecture_09.pdf p.12] Alpha Blending
- • Alpha of gaussian changes depending on how
- far sample is from gaussian center
- • Need a way to alpha blend gaussians together
- EWA Volume Splatting (2002) M. Zwicker et al.
### [NG_Lecture_09.pdf p.13] Non-Premultiplied Alpha
- • Goal: Composite image 𝐵 with alpha 𝛼𝐵 over
- image 𝐴 with alpha 𝛼𝐴
- 𝐴
- 𝐵
- 𝐴 = (𝐴𝑟 , 𝐴𝑔 , 𝐴𝑏 )
- 𝐵 = (𝐵𝑟 , 𝐵𝑔 , 𝐵𝑏 )
- B over A
### [NG_Lecture_09.pdf p.14] Premultiplied Alpha
- • Goal: Composite image 𝐵 with alpha 𝛼𝐵 over
- image 𝐴 with alpha 𝛼𝐴
- 𝐵
- 𝐴′ = (𝛼𝐴 𝐴𝑟 , 𝛼𝐴 𝐴𝑔 , 𝛼𝐴 𝐴𝑏 , 𝛼𝐴 )
- 𝐵′ = (𝛼𝐵 𝐵𝑟 , 𝛼𝐵 𝐵𝑔 , 𝛼𝐵 𝐵𝑏 , 𝛼𝐵 )
- • Composite RGBA:
- 𝐶 ′ = 𝐵′ + (1 − 𝛼𝐵 )𝐴′
### [NG_Lecture_09.pdf p.15] Alpha Blending
- Differentiable Surface Splatting for Point-based Geometry Processing (2019) W. Yifan et al.
- Final color of pixel (𝑥, 𝑦) alpha blends all gaussian splats with each of their contributions at (𝑥, 𝑦)
### [NG_Lecture_09.pdf p.16] • Rasterization
- • Gaussians
- • Gaussian Splats
### [NG_Lecture_09.pdf p.17] Original Paper
- One of the 1st authors goes to CMU!
### [NG_Lecture_09.pdf p.18] Algorithm
- 3D Gaussian Splatting (2023) B. Kerbl et al.
### [NG_Lecture_09.pdf p.19] Algorithm
- 3D Gaussian Splatting (2023) B. Kerbl et al.
### [NG_Lecture_09.pdf p.20] SfM Step 1: Find Matching Images
- • Goal: find pairs of "matching" images containing views of the same object
- • Step 1: compute feature points for all images
- • SIFT keypoint descriptors: 128-elements
- • Step 2: for each pair of images (I, J), determine if a match exists:
- • Find potentially matching keypoints (similar descriptors)
- • Verify matching keypoints
- • Estimate a fundamental matrix (3x3 matrix, rank 2) for the image pair
### [NG_Lecture_09.pdf p.21] Geometric Verification In 2D

- [p.22] SfM Step 2 : Organize Matches Into Tracks
- [p.23] SfM Step 3: Structure From Motion
- [p.24] Algorithm
- [p.25] Radiance Fields
- [p.26] Radiance Fields
- [p.27] Algorithm
- [p.28] Soft Rasterization
- [p.29] Soft Rasterization
- [p.30] Soft Rasterization of Volumes
- [p.31] Tiled Rendering
- [p.32] Algorithm
- [p.33] Adaptive Density Control
- [p.34] Adaptive Density Control
- [p.35] 3D Gaussian Scene
- [p.36] Anisotropic Materials
- [p.37] Spherical Harmonics
- [p.38] What is the neural network for training like?
- [p.39] Training & Testing
- [p.40] NERF vs Splats

---
## Lecture 10: Neural Radiance Fields (`NG_Lecture_10.pdf`, 47 content slides)

### [NG_Lecture_10.pdf p.1] Neural Radiance Fields

### [NG_Lecture_10.pdf p.2] • Image-Based Rendering
- • Volumetric Rendering
- • Neural Radiance Fields
### [NG_Lecture_10.pdf p.3] This Course So Far
- • Rendering synthesizes an image from a 3D scene
- • Scene includes:
- • Cameras
- • Geometry
- • Lights
- • Materials
- • Today: synthesizie an image from existing images
### [NG_Lecture_10.pdf p.4] Source Image

### [NG_Lecture_10.pdf p.5] Novel View?

### [NG_Lecture_10.pdf p.6] The Problem
- • Consider image resampling
- • When constructing a novel viewpoint, want to
- resample data from other views
- • Sometimes the color buffer is not enough
- • Sometimes a single image is not enough
### [NG_Lecture_10.pdf p.7] Synthesizing New Images
- • If scene lies approximately on a plane, affine
- transform of image from view 1 yields accurate
- image of scene from view 2
- • This is just texture mapping
- • Q: What assumptions have I made about the scene?
### [NG_Lecture_10.pdf p.8] Review: Anisotropic BRDFs
- • Reflectance is also a function of incident angle
- • Ex: brushed metal coating
- • Want to capture view-dependent BRDFs in our renderer
### [NG_Lecture_10.pdf p.9] Non-Planar Scene
- • Synthesis of novel scene views with correct perspective
- requires non-affine transformation of original image
- • Color buffer + depth buffer
- • Can get for free in rasterization
- • Q: What about camera images?
- • Process of computing novel view:
- • Compute non-affine transformation from View 1 to 2
### [NG_Lecture_10.pdf p.10] Artifact: Under-Sampled Source

### [NG_Lecture_10.pdf p.11] Artifact: Disocclusion
- Disocclusion: the recovery of occluded objects
### [NG_Lecture_10.pdf p.12] Artifact: Disocclusion
- Chen and Williams (1993)
- Chaurasia et al. (2011)
### [NG_Lecture_10.pdf p.13] How do we fix this problem?
- (No, not with AI)
### [NG_Lecture_10.pdf p.14] View Interpolation
- • Answer: take more samples!
- • Combine results from closest preexisting views
- • How do we combine results?
- • 1) We know the calibration of
- View 1 and 3
- • 2) We don’t know the
- calibration of View 1 and 3
### [NG_Lecture_10.pdf p.15] View Interpolation
- • Answer: take more samples!
- • Combine results from closest preexisting views
- • How do we combine results?
- • 1) We know the calibration of
- View 1 and 3
- • 2) We don’t know the
- calibration of View 1 and 3
### [NG_Lecture_10.pdf p.16] Calibration Known
- • Compute transformation matrix from View 1 to 3
- • Inverse gets transform from View 3 to 1
- • Apply 1to3 transformation on 1’s samples
- • Now all samples are in View 3’s space
### [NG_Lecture_10.pdf p.17] View Interpolation
- • Answer: take more samples!
- • Combine results from closest preexisting views
- • How do we combine results?
- • 1) We know the calibration of
- View 1 and 3
- • 2) We don’t know the
- calibration of View 1 and 3
### [NG_Lecture_10.pdf p.18] Motion Vectors
- • Mobile devices have access to accelerometer to capture
- displacement between frames
- • How panoramas are stitched together
- • Q: What if we don’t have hardware motion detection?
- • Optical Flow
- • We will revisit this in a future lecture
- • For now we will assume access to an accelerometer
### [NG_Lecture_10.pdf p.19] Google Street View

### [NG_Lecture_10.pdf p.20] Google Street View

### [NG_Lecture_10.pdf p.21] Microsoft Photosynth

- [p.22] • Image-Based Rendering
- [p.23] Explicit Rendering
- [p.24] Implicit Rendering
- [p.25] Volumetric Rendering
- [p.26] Volumetric Rendering
- [p.27] Volumetric Rendering
- [p.28] • Image-Based Rendering
- [p.29] Radiance
- [p.30] Radiance Fields
- [p.31] Neural Radiance Fields
- [p.32] Neural Radiance Fields
- [p.33] Neural Radiance Fields
- [p.34] Neural Radiance Fields
- [p.35] Neural Radiance Fields
- [p.36] Neural Radiance Fields
- [p.37] Neural Radiance Fields
- [p.38] View-Dependent Appearances
- [p.39] View-Dependent Appearances
- [p.40] Hierarchical Sampling
- [p.41] Hierarchical Sampling
- [p.42] Neural Radiance Field vs Volumetric Rendering
- [p.43] Extra Features
- [p.44] NeRF In The Wild
- [p.45] Image Databases
- [p.46] Removing Transient Features
- [p.47] Removing Transient Features

---
## Lecture 11: Neural Materials (`NG_Lecture_11.pdf`, 33 content slides)

### [NG_Lecture_11.pdf p.1] Neural Materials

### [NG_Lecture_11.pdf p.2] • Neural Material Motivation
- • Neural Materials
- • Neural Training
### [NG_Lecture_11.pdf p.3] Neural Materials
- [ Reference ]
- [ Neural ]
- Aren’t we just outputting the same image?
- Lecture
- Lecture11
- 07||Neural
- Compute
### [NG_Lecture_11.pdf p.4] What use cases can you imagine for neural materials?
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
- Mode GPU
### [NG_Lecture_11.pdf p.5] Neural Material Benefits
- • Eliminating Shimmer: Bypasses traditional texture aliasing, highfrequency noise, and shimmering artifacts on distant geometry
- • Uses continuous signals that never produce aliasing artifacts
- • Zero Seam Lines: Bypasses explicit texture pyramids (mipmaps),
- removing trilinear blending artifacts and hard transitions entirely
- • Memory Savings: Modern PBR pipelines require massive 4K/8K
- texture arrays (albedos, roughness, normals, etc) that strain
- memory bandwidth
### [NG_Lecture_11.pdf p.6] Neural Material Benefits
- • Beyond Analytical BRDFs: Standard microfacet equations
- struggle to model complex real-world materials like car
- paint, velvet, or pearlescent surfaces
- • Limit to what humans can quantify
- • Neural approach captures complex, highly non-linear
- anisotropic reflections
- • Artifact Repair: On unseen regions, neural network learns
### [NG_Lecture_11.pdf p.7] Neural Material Today
- • The industry moving toward RTX Neural Shading
- • Nvidia’s RTX Neural Shading SDK and the Slang shader
- language enable compiling neural decoders right inside
- real-time path tracers (Vulkan/DirectX)
- • Baking Ultra-Complex Graphs: Games use neural materials
- to "bake" incredibly complex, deeply layered material
- graphs that would traditionally be far too expensive to
### [NG_Lecture_11.pdf p.8] Neural Material Today
- • Mobile hardware: Neural appearance models help mobile
- chips execute ray-traced shadows and heavy lighting
- environments without draining battery or tanking frame
- rates
- • Increasingly popular on mobile arm chips
- • Inverse Global Illumination: Neural radiometric priors help
- separate the real-world ambient lighting from the object’s
### [NG_Lecture_11.pdf p.9] • Neural Material Motivation
- • Neural Materials
- • Neural Training
### [NG_Lecture_11.pdf p.10] Neural Materials
- Neural Shading (2026) NVIDIA
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
- Mode GPU
### [NG_Lecture_11.pdf p.11] Neural Materials
- Neural Shading (2026) NVIDIA
- Neural materials are neural network graphs that have the same API as a standard BRDF
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
### [NG_Lecture_11.pdf p.12] Neural Materials
- Neural Shading (2026) NVIDIA
- Neural materials are neural network graphs that have the same API as a standard BRDF
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
### [NG_Lecture_11.pdf p.13] Neural Materials
- public struct Decoder
- {
- LinearLayer<4 + 6, 32> layer0;
- LinearLayer<32, 32>
- layer1;
- LinearLayer<32, 3>
- layer2;
- [p.14] Neural Materials
- [p.15] Neural Materials
### [NG_Lecture_11.pdf p.16] Neural Materials
- Neural Shading (2026) NVIDIA
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
- Mode GPU
### [NG_Lecture_11.pdf p.17] Neural Materials
- Neural Shading (2026) NVIDIA
- Lecture
- Lecture11
- 07||Neural
- Compute
- Materials
- Mode GPU
- [p.18] Neural Materials
- [p.19] • Neural Material Motivation
- [p.20] Let’s train a neural material to use in place of MipMaps
- [p.21] Review: MipMaps
- [p.22] Review: MipMaps
- [p.23] Multi-Param Mip Maps
- [p.24] Displaying Textures in Slang
- [p.25] Displaying Textures in Slang
- [p.26] Computing Loss
- [p.27] Computing Loss
- [p.28] Computing Gradients
- [p.29] Learning Mip Maps
- [p.30] Learning Mip Maps
- [p.31] Learning Mip Maps
- [p.32] Learning Mip Maps
- [p.33] World of Neural Materials

---
## Lecture 12: Character Animation (`NG_Lecture_12.pdf`, 35 content slides)

### [NG_Lecture_12.pdf p.1] Character Animation

### [NG_Lecture_12.pdf p.2] • Inverse Kinematics
- • Neural Posing
- • Neural Motion Curves
### [NG_Lecture_12.pdf p.3] Character Animation
- • Configuration of a character is the
- configuration of all their individual joints
- • Keyframes save poses of characters
- • Goal: use splines to interpolate between
- poses of a character
- • Natural splines
- • Hermite splines
### [NG_Lecture_12.pdf p.4] Motion Capture
- • Just take videos of real life poses
- • Map to character model
- • Data can get very messy
- • Same idea as capturing a point cloud
- •
- [ + ] Easy to understand
- [ + ] Capture real-life poses
### [NG_Lecture_12.pdf p.5] The Human Rig
- • Many systems well-described by a kinematic chain
- • Collection of rigid bodies, connected by joints
- • Joints have various behaviors
- • Ball (shoulder)
- • Piston (neck)
- • Hinge (elbow)
- • Joints have constraints (e.g., range of angles)
### [NG_Lecture_12.pdf p.6] Character Rigging
- • Character rigging is a separate job from character modeling
- and character animation
- • Focuses on:
- • Optimal joint placement
- • Joint angle extent
- • Joint hierarchy
- • Not all human rigs are the same!
### [NG_Lecture_12.pdf p.7] How do we animate a rig?

### [NG_Lecture_12.pdf p.8] Forward Kinematics
- • Consider moving the hand 𝑐2
- • Rotate shoulder (moves 𝑐1 and 𝑐2 )
- • Then rotate elbow (moves 𝑐2 )
- • Elbow position 𝑝1 computed as:
- • Can also be written as:
- • New hand position 𝑝2 computed as:
### [NG_Lecture_12.pdf p.9] Forward Kinematics
- •
- [ + ] Computationally efficient
- [ + ] Easy interface to work with
- [ + ] Explicit control over every joint
- [ - ] Produces rigid animations
- [ - ] Hard to model real-world motions
- [ - ] Requires more keyframes
### [NG_Lecture_12.pdf p.10] Inverse Kinematics
- • Identify a bone on the rig 𝑖 and a handle ℎ that it should
- reach for
- • Can try to satisfy multiple targets (𝑖, ℎ)
- • Loss function 𝑓 𝑞 for rig configuration 𝑞 is:
- 𝑓 𝑞 = ෍ 𝑝𝑖 𝑞 − ℎ 2
- (𝑖,ℎ)
- • Where 𝑝𝑖 𝑞 is the position of the end of bone 𝑖
### [NG_Lecture_12.pdf p.11] Inverse Kinematic Gradient
- • How do we apply the gradient?
- • Iterate through each joint 𝑗 and apply ∇𝑓𝑗
- • Make sure to clear all gradients after each step!
- 𝜃𝑗 = 𝜃𝑗 − 𝜏 ∇𝑓𝑗
- my
- optimizer
- • Recompute the loss function
### [NG_Lecture_12.pdf p.12] • Inverse Kinematics
- • Neural Posing
- • Neural Motion Curves
### [NG_Lecture_12.pdf p.13] Learning IK
- • Forward Kinematic Limitations: Manual editing of highdimensional bone rotation matrices is hard for animators
- • Inverse Kinematics Limitations: IK rely on rigid geometric
- chains, often producing robotic or unnatural body poses
- when pushed beyond normal equilibrium
- • Goal of Generative Motion Rigs (GMR):
- • Generative model trained on motion capture data
- • Unlike IK, learns to output realistic motion from
### [NG_Lecture_12.pdf p.14] Dynamic Motions
- • Given a single set of sparse constraints for a specific point
- in time, solves for the full-body skeleton pose
- • Exact same API as standard IK
- • Traditional IK results in stiff, awkward results that prioritize
- minimizing distance to constraints
- • ProtoRes trained on large MoCap datasets, meaning it
- learned how humans actually move
- [p.15] ProtoRes
- [p.16] ProtoRes
- [p.17] ProtoRes
- [p.18] ProtoRes
- [p.19] ProtoRes
- [p.20] ProtoRes
- [p.21] Hierarchical IK
- [p.22] Skeletal Transformer
- [p.23] Skeletal Transformer
- [p.24] Skeletal Transformer
- [p.25] • Inverse Kinematics
- [p.26] Motion In-Between
- [p.27] Motion In-Between
- [p.28] Motion In-Between
- [p.29] Motion In-Between
- [p.30] Motion In-Between
- [p.31] Problem: data is still dense and hard for animators to work with
- [p.32] Neural Motion Curves
- [p.33] Neural Motion Curves
- [p.34] Neural Motion Curves
- [p.35] Neural Motion Curves

---
## Lecture 13: Learning To Play (`NG_Lecture_13.pdf`, 39 content slides)

### [NG_Lecture_13.pdf p.1] Learning To Play

### [NG_Lecture_13.pdf p.2] • Classical Players
- • Learning-Based Players
- • Generalized Players
### [NG_Lecture_13.pdf p.3] Challenges in AI
- • Can AI be difficult for players while still being fair
- • Should have just about the same knowledge as human players when making decisions
- • Should obey the same rules of the game/not exploit side effects
- • Should be able for humans to form predictions and counter AI moves
- • Can AI work cooperatively in team battles
- • Should reward AI for assists, even if it means hurting individual goals
- • Should break AI responses into local and global goals/rewards
### [NG_Lecture_13.pdf p.4] PacMan Ghosts
- • AI need to take actions to minimize Manhattan
- distance to target
- • Red: move to where PacMan is
- • PacMan’s location
- • Pink: move to where PacMan is going
- • Four tiles straight ahead of where
- PacMan is facing
### [NG_Lecture_13.pdf p.5] PathFinding In Video Games
- • Games are Finite-State Machines (FSM)
- • States are the board configuration
- • Actions take you to new states
- • A* Path Search became popular for simple state machines
- • Compute a broad estimate of the cost from one state
- to the goal
- • Specify costs between nodes
### [NG_Lecture_13.pdf p.6] Behavior Trees
- • Illustrate possible actions as a tree
- • Current state tells AI what path to take down the tree
- • Leaves at the bottom are a sequence of actions the AI will then take
- • First used in Halo 2 (2004)
- • More practical for open world games with millions of more decisions
- • Types of Nodes:
- • Selector: read in property of current state, decide on path
### [NG_Lecture_13.pdf p.7] Finite State Machines vs. Behavior Trees
- • Finite State Machines (FSM):
- • [ + ] easy search algorithm
- • [ - ] large in memory
- • [ - ] scales heavily with game complexity
- • [ - ] difficult to write
- • Behavior Trees:
- • [ + ] easy search algorithm
### [NG_Lecture_13.pdf p.8] Fairness In AI
- • The AI can always be made harder
- • Give them more knowledge of the state
- • Give them faster reflexes
- • Computers can think faster than humans
- • AI deployed in video games put at a reasonable difficulty
- • AI will not spawn if enough AI already on screen
- • AI will not all attack at once, but will submit attacks to a queue
### [NG_Lecture_13.pdf p.9] An AI ’Director’
- • AI can monitor the decisions you
- make during games
- • Can adjust gameplay difficulty
- • Can change story
- • Can break 4th wall
- • Yields a different
- gameplay experience
### [NG_Lecture_13.pdf p.10] Terrifying AI
- • AI can simulate fear and decide on ”when” the most
- optimal time for scare is
- • Most of it is left to RNG, but…
- • The length of the jingle playing before
- jumpscare is correlated to player movements
- • Players that “play dead” typically live
- longer
### [NG_Lecture_13.pdf p.11] Building Worlds With AI
- • Dungeon exploration games pre-design and
- program rooms which act as nodes
- • AI is left to pick rooms and connect them to
- make dungeon levels
- • Boosts replayability: no two gameplay
- experiences are the same
- • AI does not pick rooms at random
- [p.12] Building Worlds With AI
### [NG_Lecture_13.pdf p.13] What About Minecraft
- Only from the first page of Google…
- [p.14] Video Game Training Data
- [p.15] • Classical Players
- [p.16] AI Adoption
- [p.17] MarI/O
- [p.18] Review: Unsupervised Learning
- [p.19] Review: Supervised Learning
- [p.20] Review: Reinforcement Learning
- [p.21] Racing’s New Legend
- [p.22] Racing’s New Legend
- [p.23] Racing’s New Legend
- [p.24] Racing’s New Legend
- [p.25] • Classical Players
- [p.26] Historically, AI agents were narrow, game-specific specialists
- [p.27] The Old Paradigm
- [p.28] The New Paradigm
- [p.29] The New Paradigm
- [p.30] How do we train this architecture?
- [p.31] SIMA
- [p.32] SIMA
- [p.33] SIMA
- [p.34] SIMA 2
- [p.35] SIMA 2
- [p.36] SIMA 2
- [p.37] SIMA 2
- [p.38] SIMA 2
- [p.39] SIMA 2

---
## Lecture 14: Neural Production (`NG_Lecture_14.pdf`, 31 content slides)

### [NG_Lecture_14.pdf p.1] Neural Production

### [NG_Lecture_14.pdf p.2] • Render-Time Acceleration
- • Asset & Material Intelligence
- • Pipeline Efficiency
### [NG_Lecture_14.pdf p.3] RenderMan
- • RenderMan’s path-tracing engine calculates realistic
- lighting by shooting millions of random light paths per
- pixel
- • Complex shots requires 2,000 to 4,000+ spp
- • 24+ CPU hours on render farm
- [ 4spp + denoised ]
- [ 4spp ]
### [NG_Lecture_14.pdf p.4] Kernel Predicting Network
- • For each pixel 𝑝, the neural network outputs a
- local 𝐾×𝐾 reconstruction kernel
- • A a set of normalized blending weights
- • Filtered pixel color is calculated as a
- weighted linear combination of neighboring
- noisy pixels
- • Model preserves high-frequency details since
### [NG_Lecture_14.pdf p.5] Multi-Channel Auxiliary Inputs
- • Inputs are partially converged Monte Carlo
- channels along with noise-free geometric
- channels straight from the renderer
- • More informative compared to just
- raw RGB
- • Color AOVs: Separated Diffuse and Specular
- components
### [NG_Lecture_14.pdf p.6] Variance Pass
- • A Variance Pass is a secondary grayscale image
- generated alongside the main render:
- Variance =
- 𝑁
- 𝑐𝑖 − 𝜇 2
- 𝑖=1
- • 𝑐𝑖 is the color returned by sample 𝑖
### [NG_Lecture_14.pdf p.7] Cross-Frame Denoising
- • Denoising individual frames independently causes
- flickering artifacts
- • Cross-Frame Mode: process a sliding temporal
- window of K=5 using optical flow vectors to align
- features across time
- • Motion Vector AOVs used to align frames
- • Optical flow vectors for free
### [NG_Lecture_14.pdf p.8] Production Impact
- • 5x - 10x Rendering Speedups:
- • Instead of requiring thousands of samples, artists can
- render with only 64–128spp
- • The ML denoiser cleans up high variance, producing a
- frame indistinguishable from a 4,000spp
- • Fast Reviews:
- • Directors and lighting supervisors can review "daily"
### [NG_Lecture_14.pdf p.9] Denoising only works if we have meaningful paths that can converge
- What if we have trouble finding quality paths?
### [NG_Lecture_14.pdf p.10] A common example…

### [NG_Lecture_14.pdf p.11] Review: Neural Importance Sampling
- • As path tracer runs, sampled light trajectories
- are fed to a lightweight MLP in an online
- learning loop
- • Learns a spatial-directional PDF
- proportional to luminance of ray:
- 𝑝𝜃 𝜔𝑖 ∣ 𝑥 ∝ 𝐿𝑖 𝑥, 𝜔𝑖
- • Use importance sampling with learned
### [NG_Lecture_14.pdf p.12] Multiple Importance Sampling
- • Prevent fireflies or bias caused by neural network
- approximation errors:
- 𝑝guided 𝝎 𝑘
- 𝑤guided 𝝎 =
- 𝑝guided 𝝎 𝑘 + 𝑝bsdf 𝝎 𝑘
- • Combine neural guiding distributions with traditional
- material BSDF sampling using Multiple Importance
### [NG_Lecture_14.pdf p.13] Learnable Branching and Termination
- • Russian Roulette: Probabilistically
- terminates low-contribution paths to save
- computational cycles
- • Path Splitting: Branches a single ray into
- multiple secondary rays at high-variance
- events to lower local variance
- Zootopia 2 (2025) Disney
### [NG_Lecture_14.pdf p.14] • Render-Time Acceleration
- • Asset & Material Intelligence
- • Pipeline Efficiency
- [p.15] Neural Materials
- [p.16] Neural Materials
- [p.17] Neural Level Of Detail
- [p.18] Real-Time Feedback
- [p.19] Comparison
- [p.20] Volumetric Neural Style Transfer
- [p.21] • Render-Time Acceleration
- [p.22] Rotoscoping
- [p.23] Rotoscoping
- [p.24] Preview Upscaling
- [p.25] Preview Upscaling
- [p.26] Neural Proxies
- [p.27] Neural Proxies
- [p.28] Motion Capture Cleanup
- [p.29] Motion Capture Cleanup
- [p.30] Semantic Asset Search
- [p.31] Semantic Asset Search
