# Slide-grounded technical notes: CMU 16-825 Learning for 3D Vision (22 Lecture Decks)

Source: 22 lecture slide decks (`L01_Overview.pdf` – `L23_Conclusion.pdf`) from Carnegie Mellon University 16-825 Learning for 3D Vision.

**Language Requirement:** Write the ENTIRE book in natural, warm, mentor-guided Korean (한국어), keeping standard English 3D vision terms (Voxel, Point Cloud, Mesh, SDF, Occupancy Network, Camera Intrinsics/Extrinsics, Differentiable Rendering, Volume Rendering, NeRF, 3D Gaussian Splatting, SDS, Score Distillation, PointNet, PointNet++, DGCNN, MeshCNN 등) alongside intuitive Korean explanations.

**Pedagogical & Mathematical Rigor Contract:** Combine beginner-friendly intuition & prerequisites with graduate-level mathematical derivations (`equation`/`align` with every symbol defined) and runnable PyTorch implementations in a 3-step rhythm: [직관적 설명 및 기초 전제 → 엄밀한 수식 유도 → 실행 가능한 PyTorch 코드].


---
## Deck 01: `L01_Overview.pdf` — CMU 16-825, Fall 2026 (66 content slides)

### [L01_Overview.pdf p.1] CMU 16-825, Fall 2026
- Instructor: Shubham Tulsiani
### [L01_Overview.pdf p.2] Welcome!

### [L01_Overview.pdf p.3] Research Goal:
- Perception of Spatial and Physical
- Representations of the world.
- (useful for robotics and graphics)
- Shubham Tulsiani
### [L01_Overview.pdf p.4] My eastward journey
- 2500 cm
- 2500 miles
### [L01_Overview.pdf p.5] Sensor Input
- Spatial inference
- (How the world is)
- World Representations
- Modeling dynamics and physics
- (How does the world change)
- Interactive Agents
### [L01_Overview.pdf p.6] Thrust I: Learning Multi-view Geometry
- Camera and geometry prediction
- (e.g. Cameras as Rays, Di usionSfM)
- Joint reconstruction and pose
- estimation (e.g. SparseAGS)
- Ongoing e orts and Future Directions:
- 1. Scalable visual geometry learning
### [L01_Overview.pdf p.7] Thrust II: Generative 3D and 4D Modeling
- Generating objects and Scenes (e.g.
- AutoSDF, SceneFactor)
- Generative view Synthesis (e.g.
- SparseFusion, MVDFusion, UpFusion)
- Ongoing e orts and Future Directions:
- 1. Text/Video to 4D via spatiotemporal view synthesis
### [L01_Overview.pdf p.8] Thrust III: Re-lighting and Re-simulation
- Di usion models for relighting (e.g. LightSwitch,
- MaterialFusion)
- Inferring Physical Properties from Videos (e.g.
- UniPhy)
- Ongoing e orts and Future Directions:
- 1. Improving physical plausibility in video generation
### [L01_Overview.pdf p.9] Thrust IV: Perceiving and Performing Interactions
- Modeling Human-object Interactions (e.g. GHOP,
- Di HOI, A ordanceDi usion)
- Ongoing e orts and Future Directions:
- 1. Real2Sim from generic interaction videos
- ff
- 2. Learning dexterous manipulation for complex tasks
### [L01_Overview.pdf p.10] TAs

### [L01_Overview.pdf p.11] Joel Julin
- • 2nd Year PhD advised by Laszlo
- Jeni
- • Research Interests:
- • 3D/4D reconstruction
- • Spatial reasoning in MLLMs
- • Physical scene understanding
### [L01_Overview.pdf p.14] Qitao Zhao
- About Me:
- I’m a second-year PhD student at CMU RI, advised by Shubham Tulsiani (instructor).
- Research Interests:
- I’m broadly interested in visual representation learning. I’ve worked on camera pose
- estimation and 3D reconstruction, and recently started on some non-3D projects.
- SparseAGS: Jointly inferring
- [p.15] Qitao Zhao
### [L01_Overview.pdf p.16] Harshil Bhatia
- > Hello!
- > Second Year masters student in Computer Vision
- > Work on Vision Language Action Models!
- > Email: harshilb@andrew.cmu.edu
- > OH: Wednesday - 5:00 - 6:00 PM.
### [L01_Overview.pdf p.17] Administrivia

- [p.18] Enrollment
- [p.19] Prerequisites
- [p.20] Lecture 1: Overview
- [p.21] 3D, 3D Everywhere…
- [p.22] 3D, 3D Everywhere…
- [p.23] 3D, 3D Everywhere…
- [p.24] 3D, 3D Everywhere…
- [p.25] 3D, 3D Everywhere…
- [p.26] 3D, 3D Everywhere…
- [p.27] 3D, 3D Everywhere…
- [p.28] 3D, 3D Everywhere…
- [p.29] Why the focus on 3D?
- [p.31] Image credits: Noah Snavely
- [p.32] Image credits: Noah Snavely
- [p.33] Image credits: LSD-SLAM: Large-Scale Direct Monocular SLAM. Engel et. al
- [p.34] Image credits: DynamicFusion: Reconstruction and Tracking of Non-rigid Scenes in Real-Time. Newcombe et. al
- [p.35] Why the focus on Learning?
- [p.45] Input

---
## Deck 02: `L02_3D_Representations.pdf` — CMU 16-825, Fall 2026 (69 content slides)

### [L02_3D_Representations.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L02_3D_Representations.pdf p.2] Administrivia
- • Assignment 0
- - Due on Tuesday
- - Everyone should have folders on AFS already (create piazza post or email Qitao if not)
- • AWS Credits (see piazza post)
- - Create an AWS account
- - Share your 12-digit AWS ID with us by Sep 1st
### [L02_3D_Representations.pdf p.3] Lecture 2: Representations for 3D

### [L02_3D_Representations.pdf p.4] A reminder to ask questions!

### [L02_3D_Representations.pdf p.5] Life is nice in 2D-land…
- Unified representation across
- applications, tools, and sensors
### [L02_3D_Representations.pdf p.6] Meanwhile in 3D-land…
- and many more …
### [L02_3D_Representations.pdf p.7] Meanwhile in 3D-land…
- But what is the best representation ?!
- well, depends ..
- Acquisition vs Editing vs Animation vs
- Prediction vs Processing vs Optimization …
- and many more …
### [L02_3D_Representations.pdf p.8] Meanwhile in 3D-land…
- Goals:
- Understand representations computationally
- (what do they look like in code?)
- Limitations and Benefits
- and many more …
- Conversions across representations (next
### [L02_3D_Representations.pdf p.9] Depth Maps
- Common modality across sensors
### [L02_3D_Representations.pdf p.10] Depth Maps
- Image credits: Paul Bourke
- An image that represents how
- far each pixel p is
### [L02_3D_Representations.pdf p.11] Depth Maps
- Image credits: Paul Bourke
- The ‘standard’ image
- processing tools can be used
### [L02_3D_Representations.pdf p.12] Depth Maps and Normal Maps
- Can extend to capture other surface
- properties e.g. surface normals
### [L02_3D_Representations.pdf p.13] Depth Maps — Representing the Visible
- Does not capture the ‘full’ 3D
- structure
- ‘2.5D’ representations — properties
- associated to image pixels
- can we develop more ‘complete’ 3D
- representations?
### [L02_3D_Representations.pdf p.14] Point Clouds

### [L02_3D_Representations.pdf p.15] Point Clouds
- O en acquired in an image-like
- manner from sensors but can be
- useful to ‘forget’ this
- e.g. point clouds from multiple views
- can make a single point cloud
- ft
### [L02_3D_Representations.pdf p.16] Point Clouds

### [L02_3D_Representations.pdf p.17] Point Clouds
- x1,y1,z1
- .
- ft
- Unordered set of points
- O en represented as a NX3 array,
- but ordering does not matter
- [p.18] Oriented Point Clouds
### [L02_3D_Representations.pdf p.19] Point Clouds
- No explicit ‘connectivity’ information
- Unordered set of points
- [p.20] Point Clouds
- [p.21] Meshes
- [p.22] Meshes
- [p.23] Meshes
- [p.24] Meshes
- [p.25] Triangular Meshes
- [p.26] Triangular Meshes
- [p.27] Triangular Meshes
- [p.28] Triangular Meshes
- [p.29] Triangular Meshes
- [p.30] Triangular Meshes
- [p.31] Triangular Meshes
- [p.32] Parametric Surfaces (in 2D)
- [p.33] :
- [p.34] :
- [p.35] Parametric Surfaces
- [p.36] Parametric Surfaces
- [p.37] Parametric Surfaces
- [p.38] Parametric Surfaces
- [p.39] Surface Representations
- [p.40] Surface Representations
- [p.41] Voxelized 3D
- [p.42] Voxelized 3D
- [p.43] Voxelized 3D
- [p.44] Implicit Surfaces
- [p.45] Implicit Surfaces
- [p.46] Implicit Surfaces

---
## Deck 03: `L03_3D_Representations_II.pdf` — CMU 16-825, Fall 2026 (59 content slides)

### [L03_3D_Representations_II.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L03_3D_Representations_II.pdf p.2] Administrivia
- • Assignment 0 due today
- - 10pts
- • AWS account information due today
- - Please submit if you need compute credits
- • Assignment 1 out today
- - 90pts (+ bonus)
### [L03_3D_Representations_II.pdf p.3] Lecture 3: Representations for 3D
- (Continued)
### [L03_3D_Representations_II.pdf p.4] A reminder to ask questions!
- Image credits: Jorge Cham, “We have No Idea”
### [L03_3D_Representations_II.pdf p.5] Boundary Representations
- for Shapes
- Volumetric Representations
- for Shapes
### [L03_3D_Representations_II.pdf p.6] Today’s goals:
- Computational methods for conversions
- Boundary
- Representations
- across representations
- for Shapes
- Analytical vs Approximate Solutions
### [L03_3D_Representations_II.pdf p.7] Differentiable Transformations
- Transformation
- Parameters
- (e.g. weights of a NN)
- Parameters
- (e.g. 3D coordinates of points)
### [L03_3D_Representations_II.pdf p.8] Differentiable Transformations
- Transformation
- Input
- (e.g. Image)
- Loss
- Parameters
- ff
### [L03_3D_Representations_II.pdf p.9] Approximating Continuous from Discrete
- Given values in a discrete (regular) grid, can we predict f(p) for arbitrary points?
### [L03_3D_Representations_II.pdf p.10] Approximating Continuous from Discrete
- Linear Interpolation (1D)
- Given values in a discrete (regular) grid, can we predict f(p) for arbitrary points?
### [L03_3D_Representations_II.pdf p.11] Approximating Continuous from Discrete
- Bilinear Interpolation
- Trilinear Interpolation
- We can approximate continuous values in a cell based on values at boundary
- ff
- (di erentiable operation w.r.t. the values at grid vertices)
### [L03_3D_Representations_II.pdf p.12] Approximating Continuous from Discrete
- Given values in a discrete (regular) grid, can we predict f(p) for arbitrary points?
- We can approximate continuous values in each cell
### [L03_3D_Representations_II.pdf p.13] Approximating Continuous from Discrete
- Given values in a discrete (regular) grid, can we predict f(p) for arbitrary points?
- Accuracy improves with grid resolution
### [L03_3D_Representations_II.pdf p.14] From Continuous to Discrete
- Evaluate f for all points in the grid!
### [L03_3D_Representations_II.pdf p.15] From Continuous to Discrete
- Evaluate f for all points in the grid
### [L03_3D_Representations_II.pdf p.16] From Continuous to Discrete
- Evaluate f for all points in the grid
- [p.17] From Continuous to Discrete
- [p.18] Sampling
- [p.19] Sampling
- [p.20] From Continuous to Discrete
- [p.21] From Continuous to Discrete
- [p.22] From Continuous to Discrete
- [p.23] Sampling
- [p.24] Sampling Points on a Triangle Mesh
- [p.25] Sampling Points on a Triangle Mesh
- [p.26] Sampling Points on a Triangle Mesh
- [p.27] Sampling Points on a Triangle Mesh
- [p.28] Sampling Points on a Triangle Mesh
- [p.29] Farthest Point Sampling on a Triangle Mesh
- [p.30] Farthest Point Sampling on a Triangle Mesh
- [p.31] Sampling
- [p.32] So far: conversion within surface or volume representations
- [p.33] Volumes to Surface

---
## Deck 04: `L04_Image_Formation.pdf` — CMU 16-825, Fall 2026 (68 content slides)

### [L04_Image_Formation.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L04_Image_Formation.pdf p.2] Administrivia
- • Assignment 1 out today
- - 90pts (+ bonus)
- - Due on Tue in ~2 weeks
- • Quiz 1 today
- - Closed book/laptop
- - Will need: a) pen/pencil, b) phone with gradescope app or a scanning app
### [L04_Image_Formation.pdf p.3] Lecture 4: Image Formation

### [L04_Image_Formation.pdf p.4] A reminder to ask questions!

### [L04_Image_Formation.pdf p.5] Lecture 3: Representations for 3D
- (Continued)
### [L04_Image_Formation.pdf p.6] Recap: Poisson Reconstruction
- Oriented point clouds to meshes via implicit functions
- Image courtesy: Open3D
### [L04_Image_Formation.pdf p.7] Points to Meshes via Implicit Functions
- What about un-oriented point clouds?
- 1) Optimize over the surface normals (using a di erentiable Poisson solver)
- 2) Learn a regularized neural implicit function
- ff
- 3) Active research area - add your solution here!
### [L04_Image_Formation.pdf p.8] 1 , while
- appN
- encouraging
- unit 1 norm
- compute parameters ✓ of an MLP f (x; ✓), where f :
- Lior Yariv 1 Niv
- Haim 1 Matan Atzmon
### [L04_Image_Formation.pdf p.9] 3D Representations: Transformations
- Sampling
- Discretization
- Sampling
- Per-cell Linear
- Approximation
### [L04_Image_Formation.pdf p.10] 3D Representations: Transformations
- Sampling
- Recon
- st
- ruction
- / Impli
- cit Neu
### [L04_Image_Formation.pdf p.11] Lecture 4: Image Formation

### [L04_Image_Formation.pdf p.12] Image Formation (for Surface-based 3D)
- cameras, materials, and
- lighting
### [L04_Image_Formation.pdf p.13] Image Formation — Geometry and Physics
- Geometry — where does a 3D point
- map in an image?
- Image credits: https://learn.unity.com/tutorial/introduction-to-lighting-and-rendering
- Physics — what is the appearance at a
- pixel?
### [L04_Image_Formation.pdf p.14] Image Formation — Geometry and Physics
- Goals:
- Mapping 3D points to 2D (review of
- projection and camera transformation)
- Computational models for material and
- lighting, and how to use them for rendering
- Geometry — where does a 3D point
### [L04_Image_Formation.pdf p.15] Image Formation — Geometry
- Projection — associating rays to points
- in a plane
- Where does a 3D point map in an
- image?
- Camera Transformation — from world
- to camera coordinates
### [L04_Image_Formation.pdf p.16] Let’s make a Camera!
- Idea 1: Put piece of film in front of an object
- Slide credit: Steve Seitz
- Add a barrier to block most rays.
- [p.17] Camera Obscura
- [p.18] Camera Obscura (Dark Room)
- [p.19] Pinhole Projection Model
- [p.20] Pinhole Projection Model
- [p.21] Perspective Projection
- [p.22] Perspective Projection
- [p.23] Homogenous Coordinates (Projective Space)
- [p.24] Homogenous Coordinates (Projective Space)
- [p.25] Projection Matrix
- [p.26] image plane
- [p.27] More General Case: Arbitrary Image Centre
- [p.28] Decomposing the Projection Matrix
- [p.29] In practice: Decoupling Projection from Image Size
- [p.30] In practice: Decoupling Intrinsics from Image Size
- [p.31] Exercise: (Horizontal) Field of view = 60 degrees
- [p.32] Exercise: Cropping an Image
- [p.35] 𝑿

---
## Deck 05: `L05_Sv3D.pdf` — CMU 16-825, Fall 2026 (71 content slides)

### [L05_Sv3D.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L05_Sv3D.pdf p.2] Administrivia
- • Assignment 1 out
- - Due on Tue next week
- • Quiz 2 on Thursday
- - Gradescope submissions only (please make sure you can login)
### [L05_Sv3D.pdf p.3] Lecture 05: Image formation +
- Single-view 3D (Depth Prediction)
### [L05_Sv3D.pdf p.4] A reminder to ask questions!

### [L05_Sv3D.pdf p.5] Image Formation — Geometry and Physics
- Geometry — where does a 3D point
- map in an image?
- Image credits: https://learn.unity.com/tutorial/introduction-to-lighting-and-rendering
- Physics — what is the appearance at a
- pixel?
### [L05_Sv3D.pdf p.6] Background: Radiance
- Field Radiance
- Surface Radiance
- Definition: The field radiance (luminance) at a
- point in space in a given direction is the power
- Definition: The radiance (luminance) is the power
- per unit solid angle per unit area perpendicular
### [L05_Sv3D.pdf p.7] What does a Pixel measure?

### [L05_Sv3D.pdf p.8] What does a Pixel measure?
- Computer Vision: Algorithms and Applications (September 30, 2021 draft)
- n^
- v^i
- n^
- ^vr
- d^y
### [L05_Sv3D.pdf p.9] 3D deformation x 2 R using
- appearance
- for
- the
- same
- 3D
- point
### [L05_Sv3D.pdf p.10] Modeling Illumination: Simple Examples
- ff
- Constant light
- No shading e ects!
- Even with texture
### [L05_Sv3D.pdf p.11] Modeling Illumination: Simple Examples
- Directional light source (e.g. sun)
- light from front
- light from side
### [L05_Sv3D.pdf p.12] Modeling Illumination: Simple Examples
- Point light source
- light source in front
- and many more ……
- light source on side
### [L05_Sv3D.pdf p.13] Modeling Illumination
- The real world is much
- more complex!
### [L05_Sv3D.pdf p.14] Modeling Illumination: Combining Sources

### [L05_Sv3D.pdf p.15] viewpoints. More formally, assuming that a surface does not emit
- light, the outgoing radiance Lo in direction v from a surface point
- What
- is
- the
- outgoing
- radiance
### [L05_Sv3D.pdf p.16] viewpoints. More formally, assuming that a surface does not emit
- light, the outgoing radiance Lo in direction v from a surface point
- Modeling
- Material
- Properties
- x can be described by the rendering equation (Kajiya, 1986; Immel
- et al., 1986):
### [L05_Sv3D.pdf p.17] Modeling Material Properties: Simple Examples
- n functions
- Materials: mirror
- Specular Surface: Delta function along reflection
- Image credits: Keenan Crane
- CMU 15-462/662
- [p.18] tion functions
- [p.19] eal specular
- [p.20] viewpoints. More formally, assuming that a surface does not emit
- [p.21] Surface Rendering
- [p.22] Image Formation
- [p.23] Single-view 3D
- [p.27] Task
- [p.28] Task
- [p.29] Task
- [p.30] Task
- [p.31] Task
- [p.32] Task
- [p.33] Task
- [p.34] The bad news: An ill-posed task
- [p.35] The bad news: An ill-posed task
- [p.36] apes (Figure 1(d)),
- [p.37] The good news: A world with regularities
- [p.38] ducing
- [p.39] single image, but are general enough that they work
- [p.40] 3D Inference: A classical approach
- [p.41] The first vision thesis: Model-based fitting
- [p.42] The first vision thesis: Model-based fitting
- [p.44] 3D explicit
- [p.64] Depth Datasets

---
## Deck 06: `L06_Sv3D_Objects.pdf` — CMU 16-825, Fall 2026 (91 content slides)

### [L06_Sv3D_Objects.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L06_Sv3D_Objects.pdf p.2] Administrivia
- • Assignment 1 out
- - Due on Tue next week
- - Need to submit code and upload website
- • Quiz 2 today
- - Gradescope submissions only (please make sure you can login)
### [L06_Sv3D_Objects.pdf p.3] Lecture 6: Single-view 3D (Objects)

### [L06_Sv3D_Objects.pdf p.4] A reminder to ask questions!

### [L06_Sv3D_Objects.pdf p.5] Recap: Depth (2.5D) Prediction

### [L06_Sv3D_Objects.pdf p.6] Beyond Depth: Predicting ‘Full’ 3D
- 2D Image depicting a
- Single Object
- ‘Complete’ 3D Structure
### [L06_Sv3D_Objects.pdf p.7] Task
- Today’s Goals:
- Learning-based approaches for object-centric 3D prediction
- Sample architectures and objectives for di erent representations
- Learning 3D Prediction without 3D Supervision
- 3D Structure
- (Several possible representations)
### [L06_Sv3D_Objects.pdf p.8] Task
- 2D Image depicting a
- Single Object
- 3D Structure
- (in what coordinate frame?)
### [L06_Sv3D_Objects.pdf p.9] What coordinate frame should we predict 3D in?

### [L06_Sv3D_Objects.pdf p.10] Camera Coordinate System
- A very natural choice —
- predict 3D w.r.t. the camera
### [L06_Sv3D_Objects.pdf p.11] Camera Coordinate System
- Conflates uncertainty in object shape and location
- Pred
- GT
- which of these is more accurate?
- We might prefer the one on top, but metrically,
- the bottom one is closer to GT
### [L06_Sv3D_Objects.pdf p.12] Camera Coordinate System
- A very natural choice —
- predict 3D w.r.t. the camera
### [L06_Sv3D_Objects.pdf p.13] View-aligned Object-centric Coordinate System

### [L06_Sv3D_Objects.pdf p.14] View-aligned Object-centric Coordinate System

### [L06_Sv3D_Objects.pdf p.15] View-aligned Object-centric Coordinate System

### [L06_Sv3D_Objects.pdf p.16] View-aligned Object-centric Coordinate System
- Decouples shape from position
- How is the “centre” defined?
- (typically a user-defined convention e.g. mean)
### [L06_Sv3D_Objects.pdf p.17] View-aligned Object-centric Coordinate System
- ff
- requires di erent 3D prediction for each image.
### [L06_Sv3D_Objects.pdf p.18] View-aligned Object-centric Coordinate System

### [L06_Sv3D_Objects.pdf p.19] Object-centric ‘Canonical’ Coordinate System
- ‘Canonical’ coordinate e.g. Y axis is up, -Z is front
### [L06_Sv3D_Objects.pdf p.20] Object-centric ‘Canonical’ Coordinate System
- Should consistently define a canonical coordinate across shapes
- Image Credits: ShapeNet dataset
- [p.21] Object-centric ‘Canonical’ Coordinate System
- [p.22] 3D Prediction Coordinates
- [p.23] Predicting (Canonical) 3D and Transformations
- [p.24] 3D Prediction Coordinates
- [p.25] 3D Prediction Coordinates
- [p.26] Task
- [p.27] Learning from Direct Supervision
- [p.28] Object-centric 3D: Supervised Learning
- [p.29] Object-centric 3D: Supervised Learning
- [p.30] Object-centric 3D: Learning from Synthetic Data
- [p.31] Learning from Synthetic Data: A word of caution
- [p.32] Object-centric 3D: ShapeNet dataset
- [p.33] Learning to Predict Volumetric 3D
- [p.34] Learning to Predict Volumetric 3D
- [p.35] Learning to Predict Volumetric 3D
- [p.46] pred

---
## Deck 07: `L07b_Sv3D_Objects_II.pdf` — CMU 16-825, Fall 2026 (47 content slides)

### [L07b_Sv3D_Objects_II.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L07b_Sv3D_Objects_II.pdf p.2] Lecture 7a: Single-view 3D (Objects
- — continued)
### [L07b_Sv3D_Objects_II.pdf p.3] A reminder to ask questions!

### [L07b_Sv3D_Objects_II.pdf p.4] Recap: Learning to Predict Volumetric 3D
- Loss
### [L07b_Sv3D_Objects_II.pdf p.5] Recap: Learning to Predict Point Clouds
- Loss
- CNN
- Input Image
- Predicted points
- Sampled GT points
### [L07b_Sv3D_Objects_II.pdf p.6] Learning to Predict Meshes
- Loss
- CNN
- How to infer meshes (vertices and faces)?
- Training objectives
### [L07b_Sv3D_Objects_II.pdf p.7] Training Objective: Data Term
- Loss
- Sampling points is di erentiable
- (w.r.t vertex positions)
- ff
- Predicted
- Point cloud
### [L07b_Sv3D_Objects_II.pdf p.8] Training Regularization: Smoothness
- acian Mesh Processing
- Can be reformulated as minimizing squared
- Sorkine / Laplacian Mesh P
- norm of LV, where L is the laplacian O.
- matrix
- O. Sorkine / Laplacian Mesh Processing
### [L07b_Sv3D_Objects_II.pdf p.9] Training Regularization: Smoothness
- ine / Laplacian Mesh Processing
- h n verof edges
- ventiontes, dential or
- absolute
- mediate
- di = di Â j2N(i) (vi
### [L07b_Sv3D_Objects_II.pdf p.10] Learning to Predict Meshes
- Loss
- CNN
- How to infer meshes (vertices and faces)?
- Training objectives
### [L07b_Sv3D_Objects_II.pdf p.11] Learning to Predict Meshes
- Deform
- (V , F)
- (V’ , F)
- Start with a known mesh
- Predict new vertex positions (V x 3 dimensional)
- Cannot predict/change connectivity
### [L07b_Sv3D_Objects_II.pdf p.12] Learning to Predict Meshes
- Deform
- Loss
- CNN
- Q: What makes this di erent from point cloud prediction?
- Smoothness objectives respect connectivity
- ff
### [L07b_Sv3D_Objects_II.pdf p.13] Figure 7: System overview(a)for
- unsupervised
- shape prediction. (a) Shows the
- 2-view training setup.
- Train
- time
- (b) Inference
### [L07b_Sv3D_Objects_II.pdf p.14] Learning to Predict Meshes: Sample Architectures
- (b) Sphere GCN
- (c) Voxel GCN
- Figure 8: 3D mesh network architectures used in our experiments.
- First predict a volumetric 3D representation
- Losses As stated in Section 4, all models optimize the same objective L = Ls + l Ll + e Le . Ls is
- Deform
### [L07b_Sv3D_Objects_II.pdf p.15] Learning to Predict Meshes
- Some Takeaways
- Loss
- 1. Data terms in objectives are similar to point cloud prediction
- CNN
- 2. Architectures and objectives can use connectivity
- How to infer meshes (vertices and faces)?
- [p.16] Task
- [p.17] Evaluation: Intersection over Union
- [p.18] Evaluation:
- [p.19] Shape Comparison
- [p.20] fer distance
- [p.21] Beyond ShapeNet
- [p.22] Learning without 3D Supervision
- [p.23] Learning 3D from Indirect Supervision
- [p.24] Learning 3D via Multi-view Supervision
- [p.25] Learning 3D via Multi-view Supervision
- [p.26] Learning 3D via Multi-view Supervision
- [p.27] Learning 3D via Multi-view Supervision
- [p.28] Learning 3D via Multi-view Supervision
- [p.29] Learning 3D via Multi-view Supervision
- [p.30] Learning 3D from Image Collections
- [p.31] Learning 3D from Image Collections
- [p.42] Reconstructing Scenes

---
## Deck 08: `L08_Articulated_3D.pdf` — CMU 16-825, Fall 2026 (71 content slides)

### [L08_Articulated_3D.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L08_Articulated_3D.pdf p.2] Administrivia
- • Assignment 2 out
- - Due on Tue in ~2 weeks
- • Project Proposals
- - Form teams soon
### [L08_Articulated_3D.pdf p.3] Lecture 8: Single-view 3D — Humans
- (+ Animals, Hands)
### [L08_Articulated_3D.pdf p.4] A reminder to ask questions!

### [L08_Articulated_3D.pdf p.5] So far …

### [L08_Articulated_3D.pdf p.6] Humans: A category of special interest

### [L08_Articulated_3D.pdf p.7] Even more importantly..

### [L08_Articulated_3D.pdf p.8] Single-view 3D Prediction for Generic Objects
- Input
- Predicted
- Image
- 3D
- CNN
- Learning a Predictable and Generative Vector Representation for Object
### [L08_Articulated_3D.pdf p.9] Why specialized representations (and methods)?
- Input
- Predicted
- Image
- 3D
- CNN
- Very di erent geometry in ‘standard’ mesh/
### [L08_Articulated_3D.pdf p.10] Why specialized representations (and methods)?
- Input
- Predicted
- Image
- 3D
- CNN
- Can we use develop representations where
### [L08_Articulated_3D.pdf p.11] Representations for 3D Humans — 3D Skeletons
- [Ramakrishna et al ECCV ‘12]
- [CJ Taylor CVIU 2000]
- [Pavlakos et al. CVPR’17, Sun et al ICCV’17, Mehta et al SIGGRAPH ‘17 …]
- Slide courtesy: Angjoo Kanazawa
### [L08_Articulated_3D.pdf p.12] What are good representations for Human Body?
- Marr and Nishihara ’78
- Nevatia and Binford ‘73
- Slide courtesy: Michael Black
- Too coarse
### [L08_Articulated_3D.pdf p.13] What are good representations for Human Body?
- The body has about
- 600 muscles,
- 200 bones,
- 200 joints, and
- many types of joints.
- We also bulge, breath, flex, and jiggle.
### [L08_Articulated_3D.pdf p.14] Human Representations over Years
- [ Kakadiaris and Metaxas ’00 ]
- [ Gavrilla, ‘96]
- [ Sminchisescu
- and Triggs ’03 ]
- [ Plänkers and
- Fua ’01 ]
### [L08_Articulated_3D.pdf p.15] Skinned Multi-Person Linear (SMPL) model
- [Loper et al. SIGGRAPH Asia ‘15]
### [L08_Articulated_3D.pdf p.16] Key Idea: Disentangle Shape and Pose
- Pose: Change in 3D shape via articulation & local deformation
- Intrinsic Shape: Individual shape variation
- Slide adapted from: Angjoo Kanazawa
### [L08_Articulated_3D.pdf p.17] Articulated Models for Humans
- Slide adapted from: Michael Black
- Image from: SCAPE, Angelov et. al., 2005
- [p.18] Articulated Models for Humans
### [L08_Articulated_3D.pdf p.19] Parametric Modeling of Shape and Pose
- Shape Deformation
- Articulation
- ~ (b)
- ~)✓)T=
- ~
- ~ SP=
- [p.20] Articulating a Shape
- [p.21] Mesh in ‘rest’ Pose
- [p.22] Deformations Handles and Weights
- [p.23] Deformations Handles and Weights
- [p.24] n LBS & DQS: deformers are skinning
- [p.25] Representing Articulation
- [p.26] Representing Articulation
- [p.27] n LBS & DQS: deformers are skinning
- [p.28] Articulating a Shape
- [p.29] Articulating a Shape: Linear Blend Skinning
- [p.30] Articulating a Shape: Skinning
- [p.31] Articulating a Shape: Skinning
- [p.32] Articulating a Shape
- [p.33] Parametric Modeling of Shape and Pose
- [p.34] Shape Variations via Morphable Models
- [p.35] vertex ti . Hence, the joint centers are now a function o

---
## Deck 09: `L09_Volume_Rendering.pdf` — CMU 16-825, Fall 2026 (68 content slides)

### [L09_Volume_Rendering.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L09_Volume_Rendering.pdf p.2] Administrivia
- • Assignment 2 out
- - Due on Tue in 1 week
### [L09_Volume_Rendering.pdf p.3] Lecture 09: Volume Rendering

### [L09_Volume_Rendering.pdf p.4] A reminder to ask questions!

### [L09_Volume_Rendering.pdf p.5] Single-view 3D Prediction
- Input
- Predicted
- Image
- 3D
- CNN
- Learning a Predictable and Generative Vector Representation for Object
### [L09_Volume_Rendering.pdf p.6] 3D from Multi-view
- What if we have several views?
- Key idea: Find a 3D representation consistent with all observed views
- Next few lectures: di erent representations and optimization methods in the multi-view setting
- ff
- Figure credits: Yariv et. al..
### [L09_Volume_Rendering.pdf p.7] Density Fields
- Today’s goal: How to render such volumetric representations?
### [L09_Volume_Rendering.pdf p.9] What does a pixel measure?
- Field Radiance
- Definition:
- The
- field
- radiance
- (luminance)
### [L09_Volume_Rendering.pdf p.10] Surface Rendering: A recap
- Computer Vision: Algorithms and Applications (September 30, 2021 draft)
- n^
- v^i
- n^
- ^vr
- d^y
### [L09_Volume_Rendering.pdf p.11] Beyond Surfaces
- Not a valid assumption for fog, clouds, scattering, liquids etc.
### [L09_Volume_Rendering.pdf p.12] Beyond Surfaces
- Steve Lacey
- Wojciech Jarosz
- Image credits: Ioannis (Yannis) Gkioulekas
### [L09_Volume_Rendering.pdf p.13] source: Studio Lernert & Sander

### [L09_Volume_Rendering.pdf p.14] Beyond Surfaces
- Computer Vision: Algorithms and Applications (September 30, 2021 draft)
- n^
- v^i
- n^
- ^vr
- d^y
### [L09_Volume_Rendering.pdf p.15] Volume Rendering
- Computer Vision: Algorithms and Applications (September 30, 2021 draft)
- n^
- v^i
- n^
- ^vr
- d^y
### [L09_Volume_Rendering.pdf p.16] Absorption
- Light traveling in a medium
- can get absorbed by it
- http://anordinarymom.wordpress.com
- Slide adapted from: Ioannis (Yannis) Gkioulekas
### [L09_Volume_Rendering.pdf p.17] Absorption
- Light traveling in a medium
- can get absorbed by it
- Slide adapted from: Ioannis (Yannis) Gkioulekas
### [L09_Volume_Rendering.pdf p.18] Absorption
- Thus, if one is to be five
- times as distant, make
- it five times bluer.
- —Treatise on Painting, Leonardo
- Da Vinci, pp 295, circa 1480.
- Slide credits: Ioannis (Yannis) Gkioulekas
### [L09_Volume_Rendering.pdf p.19] Emission
- The medium can emit light
- on its own
- Slide adapted from: Ioannis (Yannis) Gkioulekas
- [p.20] Scattering
- [p.21] Volume Rendering a Ray
- [p.22] Volume Rendering a Ray
- [p.23] Volume Rendering a Ray
- [p.24] Volume Rendering a Ray
- [p.25] Volume Rendering a Ray: Absorption
- [p.26] A Simple Derivation for the Absorption Equation
- [p.27] A Simple Derivation for the Absorption Equation
- [p.28] Volume Rendering a Ray: Absorption
- [p.29] Volume Rendering a Ray: Emission
- [p.30] Volume Rendering: Emission-Absorption Model
- [p.31] Volume Rendering a Ray: Out-scattering
- [p.32] Volume Rendering a Ray: In-scattering
- [p.33] Volume Rendering a Ray: In-scattering
- [p.34] Radiative Transfer Equation
- [p.35] Emission-Absorption Model

---
## Deck 10: `L10_Neural_Radiance_Fields.pdf` — CMU 16-825, Fall 2026 (49 content slides)

### [L10_Neural_Radiance_Fields.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L10_Neural_Radiance_Fields.pdf p.2] Administrivia
- • Assignment 2 out
- - Due on Tue next week
- • Project Proposals
- - Due in 2 weeks
### [L10_Neural_Radiance_Fields.pdf p.3] Lecture 10: Neural Radiance Fields

### [L10_Neural_Radiance_Fields.pdf p.4] A reminder to ask questions!

### [L10_Neural_Radiance_Fields.pdf p.5] Computational Volume Rendering: Ray Marching
- (contribution from ith segment)
- : ith sample along ray at depth ti
- : distance between successive samples
### [L10_Neural_Radiance_Fields.pdf p.6] Computational Volume Rendering: Ray Marching
- Homogenous
- emitting medium
- Multiplicativity
- Base case:
- ff
- Assume constant coe icient
### [L10_Neural_Radiance_Fields.pdf p.7] Computational Volume Rendering: Ray Marching
- 1. Draw uniform samples along a ray (N segments, or N+1 points)
- 2. Compute transmittance between camera and each sample
- 3. Aggregate contributions across segments to get overall radiance (color)
### [L10_Neural_Radiance_Fields.pdf p.8] Computational Volume Rendering: Ray Marching
- ff
- Q: Why di erent
- indices?
### [L10_Neural_Radiance_Fields.pdf p.9] Enabling Background Radiance
- can also be thought of as a ‘background’ mask
### [L10_Neural_Radiance_Fields.pdf p.10] Summary: Computational Volume Rendering
- If we can compute:
- a) (per-point) density
- b) (per-point, direction) emitted light,
- we can render any ray through the medium
- Equivalently, we can render an image from any camera viewpoint
- (using H*W rays)
### [L10_Neural_Radiance_Fields.pdf p.11] Volumes: Rendering and Representation
- Rendering Algorithm
- How to represent volumes?
- (such that we can compute pointwise density and emitted light)
### [L10_Neural_Radiance_Fields.pdf p.12] Volumes: Rendering and Representation
- Rendering Algorithm
- Option 1: A grid
### [L10_Neural_Radiance_Fields.pdf p.13] Grid Representation
- Store a positive scalar in each voxel (representing density)
- Q: How to obtain
- for arbitrary x ?
- Trilinear
- Interpolation
### [L10_Neural_Radiance_Fields.pdf p.14] Grid Representation
- Store a positive scalar in each voxel (representing density)
- Q: How to model view-dependent emission?
- A: Ignore view-dependence in emission
### [L10_Neural_Radiance_Fields.pdf p.15] Grid Representation
- Store a positive scalar in each voxel (representing density)
- Store a color in each voxel (representing emitted light)
- [p.16] Grid Representation
- [p.17] Grid Representation
- [p.18] Grid Representation
- [p.19] Volumes: Rendering and Representation
- [p.20] Neural Radiance Fields
- [p.21] Neural Radiance Fields
- [p.22] Learning Neural Radiance Fields
- [p.23] Learning Neural Radiance Fields
- [p.24] Learning Neural Radiance Fields
- [p.25] Learning Neural Radiance Fields
- [p.26] Learning Neural Radiance Fields: An Initial Attempt
- [p.27] Modeling High Frequencies: A Toy Problem
- [p.28] Modeling High Frequencies: A Toy Problem
- [p.29] Learning Neural Radiance Fields
- [p.30] Learning Neural Radiance Fields
- [p.31] Uniform to Hierarchical Sampling
- [p.32] Uniform to Hierarchical Sampling
- [p.39] Pixels

---
## Deck 11: `L11_Neural_Implicit_Rendering.pdf` — CMU 16-825, Fall 2026 (55 content slides)

### [L11_Neural_Implicit_Rendering.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L11_Neural_Implicit_Rendering.pdf p.2] Administrivia
- • Assignment 2 out
- - Deadline postponed to Friday
- • Assignment 3
- - To be released on Thursday
- • Project Proposals
- - Due next week Thursday
### [L11_Neural_Implicit_Rendering.pdf p.3] Lecture 11: Neural Implicit Rendering

### [L11_Neural_Implicit_Rendering.pdf p.4] A reminder to ask questions!

### [L11_Neural_Implicit_Rendering.pdf p.5] Review: Volume Rendering
- Computer Vision: Algorithms and Applications (September 30, 2021 draft)
- n^
- v^i
- n^
- ^vr
- d^y
### [L11_Neural_Implicit_Rendering.pdf p.6] Review: Volume Rendering
- Need to combine contributions of multiple samples/segments along a ray
### [L11_Neural_Implicit_Rendering.pdf p.7] (Neural) Volumes: A very expressive representation
- To paraphrase from Spiderman:
- With great representation capacity
- comes greater risk of overfitting and local optima
### [L11_Neural_Implicit_Rendering.pdf p.8] Back to Surfaces: A sample result
- NeRF-like representations do not
- necessarily capture geometry well
- NeuS: Learning Neural Implicit Surfaces by Volume Rendering for Multi-view Reconstruction. Wang et. al.
### [L11_Neural_Implicit_Rendering.pdf p.9] Back to Surfaces

### [L11_Neural_Implicit_Rendering.pdf p.10] Back to Surfaces
- All examples of scenes with well-defined surfaces
- (except the water)
- Key Idea: Let’s enforce the geometry corresponds to
- shapes with (well-defined) surfaces!
### [L11_Neural_Implicit_Rendering.pdf p.11] Di
- ff
- Surface via marching
- cubes, but resolution is
- limited
### [L11_Neural_Implicit_Rendering.pdf p.12] Recap: Implicit Surfaces
- The zero crossing of a continuous function f
- can parametrize a surface
- Can be anything — a simple function, or
- a neural network.
### [L11_Neural_Implicit_Rendering.pdf p.13] Neural Implicit Surfaces
- {p | fθ(p)} = 0
- Neural network with parameters θ
- Allows representing complex geometry
- Q: What additional constraint is
- required for a signed distance field?
- ∥∇f∥ = 1
### [L11_Neural_Implicit_Rendering.pdf p.14] Rendering Neural Implicit Surfaces
- The appearance at each pixel is determined by a unique surface point
- Where does a ray intersect an implicit surface?
- How to model appearance?
- Image credits: Takikawa et. al.
- [p.15] Rendering Neural Implicit Surfaces
- [p.16] Intersections of Rays with Implicit Surfaces
- [p.17] Intersections of Rays with Implicit Surfaces
- [p.18] Secant
- [p.19] Secant
- [p.20] Intersections of Rays with SDFs: Sphere Tracing
- [p.21] Intersections of Rays with SDFs: Sphere Tracing
- [p.22] Intersections of Rays with Implicit Surfaces
- [p.23] Intersections of Rays with Implicit Surfaces
- [p.24] Differentiable Root Finding: A toy Example
- [p.25] Differentiable Root Finding
- [p.26] Differentiable Root Finding
- [p.27] Differentiable Root Finding
- [p.28] Differentiable Ray Marching
- [p.29] Differentiable Ray Marching
- [p.30] Intersections of Rays with Implicit Surfaces
- [p.31] Rendering Implicit Surfaces (or SDFs)
- [p.32] ecessary condition for disentanglement of geometry
- [p.45] y2M

---
## Deck 12: `L12_Primitive_Rendering.pdf` — CMU 16-825, Fall 2026 (37 content slides)

### [L12_Primitive_Rendering.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L12_Primitive_Rendering.pdf p.2] Administrivia
- • Assignment 2
- - Due tomorrow
- • Assignment 3 released
- - Due in 2 + 1 weeks
- • Projects
- - Self-assign on canvas
### [L12_Primitive_Rendering.pdf p.3] Lecture 12: Differentiable Primitive
- Rendering
### [L12_Primitive_Rendering.pdf p.4] A reminder to ask questions!

### [L12_Primitive_Rendering.pdf p.5] Recap: Rendering Volumes
- 1. Draw samples along the ray
- 2. Aggregate their contributions to render
### [L12_Primitive_Rendering.pdf p.6] Rendering Primitives (e.g. Gaussians)
- 1. Draw samples along the ray
- 2. Aggregate their contributions to render
### [L12_Primitive_Rendering.pdf p.7] Rendering Primitives (e.g. Triangles/Meshes)
- 1. Draw samples along the ray
- (wasteful — we know where the
- primitives are!)
- 2. Aggregate their contributions to render
### [L12_Primitive_Rendering.pdf p.8] Rendering Primitives
- 1. Find primitives that a ect the ray/pixel
- ff
- 2. Aggregate their contributions to render
### [L12_Primitive_Rendering.pdf p.9] Rendering Primitives
- Today’s Goals
- 1. (Di erentiable) Mesh Rendering via Ray-tracing
- 2. From Ray-tracing to Rasterization
- 3. Rendering via
- Splatting
- some
### [L12_Primitive_Rendering.pdf p.10] Mesh Rendering via Ray-casting
- 1. Identify the closest intersecting triangle
- 2. Compute appearance for intersection
- point
- Note: ‘mesh’ is equivalent to a ‘triangle set’ for above algorithm!
### [L12_Primitive_Rendering.pdf p.11] Mesh Rendering: Ray-Triangle Intersection
- 1. Identify the closest intersecting triangle
- Given a triangle (v1, v2, v3) and a ray (x0, d):
- Can solve a linear equation to obtain:
- Barycentric Coordinates:
- Distance along the ray:
### [L12_Primitive_Rendering.pdf p.12] Mesh Rendering: Ray-Mesh Intersection
- 1. Identify the closest intersecting triangle
- (*rough pseudo-code for illustration, not a complete executable function!)
### [L12_Primitive_Rendering.pdf p.13] Mesh Rendering
- 1. Identify the closest intersecting triangle
- 2. Compute appearance
### [L12_Primitive_Rendering.pdf p.14] Mesh Rendering: Appearance
- Option a: Per-vertex color representation
- Option b: Texture Atlas representation
- A (C X C) texture image per triangle.
- c = bilinear_sample(atlas,
- )
- Can also extend to lighting-dependent appearance
- [p.15] Mesh Rendering
- [p.16] Mesh Rendering: Differentiability
- [p.17] Differentiable Mesh Rendering
- [p.18] Differentiable Mesh Rendering
- [p.19] Differentiable Mesh Rendering
- [p.20] Differentiable Mesh Rendering
- [p.21] Differentiable Mesh Rendering
- [p.22] Differentiable Mesh Rendering via Ray tracing
- [p.23] Differentiable Mesh Rendering via Ray tracing
- [p.24] From Ray tracing to Rasterization
- [p.25] From Ray tracing to Rasterization
- [p.26] Differentiable Primitive Rendering
- [p.27] Differentiable Gaussian Rendering
- [p.28] Differentiable Gaussian Rendering
- [p.29] Differentiable Gaussian Rendering
- [p.30] Differentiable Gaussian Rendering
- [p.31] Differentiable Gaussian Rendering
- [p.32] Differentiable Gaussian Rendering
- [p.39] Summary
- [p.41] Questions?

---
## Deck 13: `L13_Relightable_3D.pdf` — CMU 16-825, Fall 2026 (52 content slides)

### [L13_Relightable_3D.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L13_Relightable_3D.pdf p.2] Administrivia
- • Projects
- - Project Proposal due Thursday
### [L13_Relightable_3D.pdf p.3] Lecture 13: Relightable 3D
- Representations
### [L13_Relightable_3D.pdf p.4] A reminder to ask questions!
- Image credits: The Gentleman's Armchair
### [L13_Relightable_3D.pdf p.5] Recap: Neural 3D Representations
- Density fields (NeRF, 3DGS)
- Neural surfaces (SDFs, e.g. IDR)
### [L13_Relightable_3D.pdf p.6] Radiance Fields Bake In the Lighting
- color = light emitted by a point
- Q: Can we render it under a new light?
- A: No — that light is baked in.
- NeRF. Mildenhall et. al.; Multiview Neural Surface Reconstruction (IDR). Yariv et. al.
### [L13_Relightable_3D.pdf p.7] Goal: Relightable 3D
- novel views
- relit: light 1
- relit: light 2
- from images under one unknown light → render under any new light
- PhySG: Inverse Rendering with Spherical Gaussians for Physics-based Material Editing and Relighting. Zhang et. al.
### [L13_Relightable_3D.pdf p.8] Goal: Relightable 3D
- Today's Goals
- 1. What a relightable model needs
- 2. Why learning it from images is ambiguous
- 3. Three ways to resolve the ambiguity
### [L13_Relightable_3D.pdf p.9] What We Need: The Rendering Equation
- material
- light
- geometry
- If we knew the material and geometry, we could swap in a new light:
- (exact only for direct light — indirect light must be recomputed)
### [L13_Relightable_3D.pdf p.10] Material: How a Surface Reflects Light
- BRDF: how much light arriving from one direction leaves towards another
- shiny
- rough
### [L13_Relightable_3D.pdf p.11] Light: What Arrives at Each Point

### [L13_Relightable_3D.pdf p.12] Let's Learn Everything We Need
- Same setup as NeRF: posed images under one unknown illumination
- train all three networks with a photometric loss
### [L13_Relightable_3D.pdf p.13] Rendering a Pixel
- 1. Find surface point x (sphere tracing, L11)
- 2. Sample N incoming directions
- 3. Query BRDF and light networks
- 4. Average → compare to photo → backprop
### [L13_Relightable_3D.pdf p.14] Does It Work?
- photo (one illumination)
- fit
- Q: Training view?
- A: Reproduced.
- (fit: free per-pixel albedo + free env map, from one photo; error <1/255)
- moving light: truth
### [L13_Relightable_3D.pdf p.15] Why? What One Capture Observes
- Each point is seen under one light,
- from a few directions
- Unknown: a full BRDF and all incoming light
- [p.16] Many Explanations, Same Pixels
- [p.17] Many Explanations, Same Pixels
- [p.18] Many Explanations, Same Pixels
- [p.19] It Happens on Real Objects
- [p.20] How Do We Resolve the Ambiguity?
- [p.21] Option 1: Constrain the Model
- [p.22] Constrain the Light
- [p.23] Constrain the Material
- [p.24] Constraints Help Even with Sparse Views
- [p.25] PhySG: The Full Pipeline
- [p.26] Spherical Gaussians Make the Integral ClosedForm
- [p.27] PhySG: Results
- [p.28] What PhySG Ignores: Shadows & Interreflections
- [p.29] Recall: Gaussians Store Baked Color
- [p.30] Relightable Gaussians (IRGS): Store Material
- [p.31] Blend Attributes, Then Shade
- [p.32] What About Shadows?

---
## Deck 14: `L14_Temporal_3D.pdf` — CMU 16-825, Fall 2026 (56 content slides)

### [L14_Temporal_3D.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L14_Temporal_3D.pdf p.2] Administrivia
- • Project Proposals
- - Due today
- - Please self-signup into teams on canvas (even if doing 1-person project!)
- - Only one submission needed per team
- • AWS Credits
- - Please update account to a pay-per-use type (see piazza post)
### [L14_Temporal_3D.pdf p.3] Lecture 14: Modeling 3D in Time

### [L14_Temporal_3D.pdf p.4] A reminder to ask questions!

### [L14_Temporal_3D.pdf p.6] Recap: Neural Representations for Static Scenes

### [L14_Temporal_3D.pdf p.7] Recap: Neural Representations for Static Scenes
- Model position-dependent geometry and appearance
### [L14_Temporal_3D.pdf p.8] Recap: Neural Representations for Static Scenes
- Multi-view training images
- Novel-view Renderings
- Assumes unchanged 3D structure across all images
### [L14_Temporal_3D.pdf p.9] We live in a Dynamic World
- (and other more ‘useful’ situations also involve a dynamic structure)
### [L14_Temporal_3D.pdf p.10] Towards Modeling a Dynamic World
- Idea 1: Just add time as an additional variable!
- Temporally far does not
- imply structurally far
### [L14_Temporal_3D.pdf p.11] Towards Modeling a Dynamic World
- Idea 1 (alternative implementation): Time-based latent variable
- Temporally far does not
- imply structurally far
### [L14_Temporal_3D.pdf p.12] Towards Modeling a Dynamic World
- Idea 1: Time as additional input — f( . , . , t ) is the scene at time t
- Would typically require multi-view data at each instance
- No explicit constraints that f( . , . , t ) and f( . , . , t’ )
- represent a common scene
### [L14_Temporal_3D.pdf p.13] What makes a scene persistent?
- t=0
- t=100
- ff
- The stu at t=0 is the ‘same’ is t=100, but possibly at a di erent location
### [L14_Temporal_3D.pdf p.14] What makes a scene persistent?
- Today’s Goals
- 1. Temporal consistency via Neural scene flows
- 2. Beyond temporal smoothness: from scene flow to canonical flow
- 3. Asides: Multi-view data and Neural SLAM
- ff
- The stu at t=0 is the ‘same’ is t=100, but possibly at a di erent location
### [L14_Temporal_3D.pdf p.15] Correspondence via Flow Fields
- Given a pixel in frame 1, where does it
- go to in frame 2?
- A 2D flow field
- Given a 3D point at time t1, where
- does it go at time t2?
- A 3D flow field
### [L14_Temporal_3D.pdf p.16] 3D Scene Flow
- Observation: 3D flow typically
- comprised of piecewise rigid motions
- Image Courtesy: Zhe Cao
- [p.17] Parameterizing Scene Flow Fields
- [p.18] Towards Modeling a Dynamic World
- [p.19] that movement that occurs between observed time instances
- [p.20] that movement that occurs between observed time instances
- [p.21] we achieve this by warping each 3D sampled point location
- [p.22] we
- [p.23] example,
- [p.24] Combined render
- [p.25] is linear. To handle motion disocclusions in 3D space, we
- [p.26] Neural Scene Flow Fields
- [p.27] Yoon et al. [81]
- [p.28] c Scenes dataset. Compared with prior methods, our rendered images
- [p.29] Neural Scene Flow Fields
- [p.30] Neural Scene Flow Fields
- [p.31] Neural Scene Flow Fields
- [p.32] A ‘Canonical’ Representation
- [p.54] gqi Li

---
## Deck 15: `L15_MV_Synthesis.pdf` — CMU 16-825, Fall 2026 (50 content slides)

### [L15_MV_Synthesis.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L15_MV_Synthesis.pdf p.2] Administrivia
- • Assignment 3
- - Due this week
- • Midsem grades
- - Based on Quizzes 1-4, A1 (so only 14% of course eval!)
- - A if > 90%, B otherwise;
### [L15_MV_Synthesis.pdf p.3] Lecture 15: Multi-view Transformers
- for View Synthesis
- Stable Virtual Camera: Generative View Synthesis with Diffusion Models. Zhou et. al.
### [L15_MV_Synthesis.pdf p.4] A reminder to ask questions!

### [L15_MV_Synthesis.pdf p.5] Sparse-view 3D Reconstruction
- The ‘craigslist problem’: accurate 3D from few images
- (requires integrating learning and geometry)
- 3D via Instance-specific
- Optimization
- 3D via Data-driven
- Prediction
### [L15_MV_Synthesis.pdf p.6] Sparse-view 3D Reconstruction
- Q: Why not just train a NeRF (or Gaussian Splat) per scene?
- No mechanism to hallucinate unseen aspects (e.g. left/front of object)
### [L15_MV_Synthesis.pdf p.7] Sparse-view 3D Reconstruction
- Learn from many scenes → predict a new scene’s views in one forward pass
- Input: Image(s) and camera viewpoints
- Output: Generated image given query view
### [L15_MV_Synthesis.pdf p.8] Optimizing Predicting Neural Fields
- Key idea: Predict using projection onto observed image(s)
- pixelNeRF: Neural Radiance Fields from One or Few Images. Yu et. al.
### [L15_MV_Synthesis.pdf p.9] Optimizing Predicting Neural Fields
- pixelNeRF: Neural Radiance Fields from One or Few Images. Yu et. al.
### [L15_MV_Synthesis.pdf p.10] Optimizing Predicting Neural Fields
- Training:
- Learn using view-synthesis
- objectives across many scenes
- Inference:
- Can be extended to using multiple input views
- pixelNeRF: Neural Radiance Fields from One or Few Images. Yu et. al.
### [L15_MV_Synthesis.pdf p.11] Optimizing Predicting Neural Fields
- PixelNerf
- Images with precise camera poses
- pixelNeRF: Neural Radiance Fields from One or Few Images. Yu et. al.
- NeRF
### [L15_MV_Synthesis.pdf p.12] Optimizing Predicting Neural Fields
- pixelNeRF: for every sample along every ray …
- … then volume-render the pixel
- Rendering: 1.3 frames / second (hundreds of network queries per pixel)
- Q: Do we need the 3D points (and volume rendering) at all?
- Scene Representation Transformer: Geometry-Free Novel View Synthesis Through Set-Latent Scene Representations. Sajjadi et. al.
- [p.13] Geometry-free View Synthesis
- [p.14] Geometry-free View Synthesis
- [p.15] Geometry-free View Synthesis
- [p.16] Regressing Whole Images
- [p.17] Regressing Whole Images
- [p.18] Regressing Whole Images
- [p.19] Regressing Whole Images
- [p.20] Regressing Whole Images
- [p.21] Regressing Whole Images
- [p.22] Regressing Whole Images
- [p.23] Background: Denoising Diffusion Models
- [p.24] Background: Denoising Diffusion Models
- [p.25] Sampling Views with Diffusion
- [p.26] Sampling Views with Diffusion
- [p.27] Sampling Views with Diffusion
- [p.28] Sampling Views with Diffusion
- [p.29] Sampling Views with Diffusion
- [p.30] Sampling Views with Diffusion
- [p.31] Predicting 3D Gaussians
- [p.32] Predicting 3D Gaussians
- [p.33] Predicting 3D Gaussians
- [p.34] Predicting 3D Gaussians

---
## Deck 16: `L16_MV_Reconstruction.pdf` — CMU 16-825, Fall 2026 (55 content slides)

### [L16_MV_Reconstruction.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L16_MV_Reconstruction.pdf p.2] Administrivia
- • Assignment 3
- - Due today
- • Assignment 4
- - Out today; due in 2 weeks
### [L16_MV_Reconstruction.pdf p.3] Lecture 16: Multi-view Transformers
- for Reconstruction
- VGGT-Ω. Wang et. al.
### [L16_MV_Reconstruction.pdf p.4] A reminder to ask questions!

### [L16_MV_Reconstruction.pdf p.5] Multi-view Reconstruction
- Given images of a scene, recover the cameras and the geometry
### [L16_MV_Reconstruction.pdf p.6] The Classical SfM Pipeline
- Photo Tourism (2006): internet photos → cameras +
- sparse 3D
- Building Rome in a Day (2009): city-scale, from photo
- collections
- Photo Tourism: Exploring Photo Collections in 3D. Snavely et. al. Building Rome in a Day. Agarwal et. al.
### [L16_MV_Reconstruction.pdf p.7] The Classical SfM Pipeline
- COLMAP: the SfM + MVS toolbox used across mapping, VFX, robotics, …
- The posed images you used for NeRF / 3DGS came from this pipeline
- Structure-from-Motion Revisited. Schönberger et. al.
### [L16_MV_Reconstruction.pdf p.8] The Classical SfM Pipeline
- Correspondences → poses (SfM) → dense geometry (MVS)
### [L16_MV_Reconstruction.pdf p.9] The Classical SfM Pipeline
- Q: Front view vs. side view — which points match?
- A: None. Matching fails when views differ most
### [L16_MV_Reconstruction.pdf p.10] The Classical SfM Pipeline
- Sparse, textureless, repetitive — or moving — scenes break it
- (and a large scene takes minutes to hours)
### [L16_MV_Reconstruction.pdf p.11] Let’s Skip the SfM Pipeline!
- Replace matching + optimization with one learned function
### [L16_MV_Reconstruction.pdf p.12] Let’s Skip the SfM Pipeline!
- N images →
- → cameras + geometry
- cameras πi and per-view depth Di — from the images alone, in one forward pass
- Last lecture, the cameras were an input:
### [L16_MV_Reconstruction.pdf p.13] Let’s Skip the SfM Pipeline!
- VGGT: predicts everything
- Depth Anything 3: one plain ViT: depth + rays
- π³: no reference view
- Flow3r: also learns from unlabeled video
- VGGT: Visual Geometry Grounded Transformer. Wang et. al. Depth Anything 3: Recovering the Visual Space from Any Views. Lin et. al. π³: Permutation-Equivariant
- Visual Geometry Learning. Wang et. al. Flow3r: Factored Flow Prediction for Scalable Visual Geometry Learning. Cong et. al.
- [p.14] Let’s Skip the SfM Pipeline!
- [p.15] Let’s Skip the SfM Pipeline!
- [p.16] Designing Learning-based Reconstruction
- [p.17] Architecture
- [p.18] Architecture
- [p.19] Architecture
- [p.20] Architecture
- [p.21] Architecture
- [p.22] Architecture
- [p.23] encoder → multi-view attention → heads
- [p.24] Output Representation
- [p.25] Output Representation
- [p.26] Output Representation
- [p.27] Output Representation
- [p.28] Output Representation
- [p.29] Output Representation
- [p.30] Output Representation
- [p.31] Coordinate Frame and Scale
- [p.32] Coordinate Frame and Scale
- [p.33] Coordinate Frame and Scale
- [p.34] Coordinate Frame and Scale
- [p.35] Coordinate Frame and Scale
- [p.36] Coordinate Frame and Scale
- [p.37] Coordinate Frame and Scale
- [p.38] Coordinate Frame and Scale

---
## Deck 17: `L17_Generative_3D.pdf` — CMU 16-825, Fall 2026 (55 content slides)

### [L17_Generative_3D.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L17_Generative_3D.pdf p.2] Class Choice awards
- Assignment 1: Zijin Ye
- Assignment 2: Kartik Sharma
### [L17_Generative_3D.pdf p.3] Lecture 17: Generative 3D Models

### [L17_Generative_3D.pdf p.4] A reminder to ask questions!

### [L17_Generative_3D.pdf p.5] Beyond 3D from Images
- ‘a squirrel wearing a kimono
- and riding a motorbike’
- Previous lectures: optimize 3D
- representations given multi-view images
- Today: optimize/generate 3D
- representations given just a text description
### [L17_Generative_3D.pdf p.6] Distilling 3D from 2D Generative Models
- ‘a squirrel wearing a kimono
- and riding a motorbike’
- Key Idea: generative models know what images of
- the concept should look like.
- Approach: Let’s supervise the renderings
- of the 3D via 2D generative models!
### [L17_Generative_3D.pdf p.7] Distilling 3D from 2D Generative Models
- Generative 2D Models: Given a dataset of images,
- learn a (parametrized) distribution that allows drawing new samples
### [L17_Generative_3D.pdf p.8] n·`
- z , t ⇠ U(0, 1) peacock on a surfboard"
- n·`
- <latexit sha1_base64="eVDeEOJM/M9x0zJplX/tMyc6G54=">AAACD3icbVC7TsMwFHV4lvIKMLJYVCCmKqkQMFawMBaJPqQmqhzHaa06dmQ7SFWUP2DhV1gYQIiVlY2/wWkzlJYjWT46517de0+QMKq04/xY
- ht)
- r⌧
- Transformer
### [L17_Generative_3D.pdf p.10] n·`
- nn· ·``
- Imagen
- peacock
- on
- a
- surfboard"
### [L17_Generative_3D.pdf p.11] Text-to-3D Using Text-to-Image Diffusion
- Gaussian Splatting
- Rendered 2D
- 3D Gaussians
- Likelihood Loss
- Di usion Model
- (e.g. ~10x faster optimization using gaussian splatting)
### [L17_Generative_3D.pdf p.12] Text-to-3D Using Text-to-Image Diffusion
- Only allows optimizing 3D representations
- Not a (probabilistic) generative model over 3D
- Gaussian Splatting
- ff
- 3D Gaussians
- Rendered 2D
### [L17_Generative_3D.pdf p.13] Probabilistic 3D Modeling
- Learn the space of (possibly textured) shapes
- Should be able to sample from the learned shape space
### [L17_Generative_3D.pdf p.14] Probabilistic 3D Modeling
- Why is this an important task?
- Can re-use the learned shape space for downstream conditional inference
- Useful for artists, content creators etc.
### [L17_Generative_3D.pdf p.15] Background: Generative Adversarial Networks
- Learning Objective: Generate output that is indistinguishable from a ‘real’ example
### [L17_Generative_3D.pdf p.16] Background: Generative Adversarial Networks

- [p.20] Background: Generative Adversarial Networks
- [p.21] Our
- [p.22] 3DGANs
- [p.23] Generator
- [p.24] Randomly
- [p.25] 3D GAN: Sampled Shapes
- [p.26] 3D GAN: Vector Arithmetic
- [p.27] Arithmetic
- [p.28] Arithmetic
- [p.29] Arithmetic
- [p.30] Problems of GANs
- [p.31] Background: Autoregressive Models
- [p.32] Background: Autoregressive Models
- [p.33] Background: Autoregressive Models
- [p.34] Autoregressive Generation of 3D Shapes
- [p.35] Autoregressive Generation of 3D Shapes
- [p.37] Diffusion Models for 3D Generation
- [p.38] Background: Denoising Diffusion Models
- [p.39] Diffusion Models for 3D Generation
- [p.40] Diffusion Models for 3D Generation
- [p.42] Generating 3D Shapes

---
## Deck 18: `L18_SV3D_Generative.pdf` — CMU 16-825, Fall 2026 (71 content slides)

### [L18_SV3D_Generative.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L18_SV3D_Generative.pdf p.2] Administrivia
- • Assignment 4
- - Due next week
- • (Optional) Project Proposal Discussion meetings tomorrow
### [L18_SV3D_Generative.pdf p.3] Lecture 18: Single-view 3D Revisited
- Structured 3D Latents for Scalable and Versatile 3D Generation. Xiang et. al.
### [L18_SV3D_Generative.pdf p.4] A reminder to ask questions!
- Image credits: Bill Watterson, Calvin and Hobbes
### [L18_SV3D_Generative.pdf p.5] Single-view 3D Reconstruction
- Image to (textured) 3D asset
- Structured 3D Latents for Scalable and Versatile 3D Generation. Xiang et. al.
### [L18_SV3D_Generative.pdf p.6] Single-view 3D Reconstruction
- …even for objects in cluttered photos
- SAM 3D: 3Dfy Anything in Images. SAM 3D Team
### [L18_SV3D_Generative.pdf p.7] Single-view 3D as Regression
- Week 3: fθ(I) is deterministic: one image in, one 3D prediction out
- Learning a Predictable and Generative Vector Representation for Objects. Girdhar et. al.
### [L18_SV3D_Generative.pdf p.8] Single-view 3D as Regression
- One image, many plausible shapes: where is the handle?
### [L18_SV3D_Generative.pdf p.9] Single-view 3D as Regression
- Regression averages → a blurry “mean” shape on the unseen side
### [L18_SV3D_Generative.pdf p.10] Single-view 3D as Generation
- Each sample is sharp, but samples differ where the image does not resolve ambiguity
- Where could p(S | I) come from? 2D image generators, or 3D data
### [L18_SV3D_Generative.pdf p.11] Today’s Goals
- 1. Using 2D generative models: imagine new views, lift them to 3D
- 2. Generating 3D directly: TRELLIS
- 3. Objects in real photos: SAM 3D
### [L18_SV3D_Generative.pdf p.12] Using 2D Generative Models
- A 3D guess S is right if, from any camera π, its rendering looks like this object
- So: a model of novel views can supervise 3D
### [L18_SV3D_Generative.pdf p.13] Using 2D Generative Models
- Zero-1-to-3: fine-tune Stable Diffusion to render the input from a new camera
- Trained on renders of ~800K Objaverse objects, 12 views each
- Zero-1-to-3: Zero-shot One Image to 3D Object. Liu et. al.
### [L18_SV3D_Generative.pdf p.14] Using 2D Generative Models
- Zero-1-to-3: input → the object from a requested camera
- Zero-1-to-3: Zero-shot One Image to 3D Object. Liu et. al.
### [L18_SV3D_Generative.pdf p.15] Using 2D Generative Models
- Same input, same camera, several samples: they differ where the input is silent
- Zero-1-to-3: Zero-shot One Image to 3D Object. Liu et. al.
- [p.16] Using 2D Generative Models
- [p.17] Using 2D Generative Models
- [p.18] Using 2D Generative Models
- [p.19] Using 2D Generative Models
- [p.20] Using 2D Generative Models
- [p.21] Using 2D Generative Models
- [p.22] Using 2D Generative Models
- [p.23] Using 2D Generative Models
- [p.24] Generating 3D Directly
- [p.25] Designing an Image-conditioned 3D Generator
- [p.26] Latent Generative Models
- [p.27] Latent Generative Models
- [p.28] Latent Generative Models
- [p.29] Latent 3D Representation
- [p.30] Latent 3D Representation
- [p.31] Latent 3D Representation
- [p.32] Encoding and Decoding Structured Latents
- [p.69] Summary

---
## Deck 19: `L19_Point_Cloud_Processing_I.pdf` — CMU 16-825, Fall 2026 (65 content slides)

### [L19_Point_Cloud_Processing_I.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L19_Point_Cloud_Processing_I.pdf p.2] Administrivia
- • Assignment 4 out
- - Due today
- • Assignment 5 out
- - Due in 2 weeks
- • Guest Lectures
- - Nov 9th by Ayush Jain on 3D Tracking (aka 4D Reconstruction)
### [L19_Point_Cloud_Processing_I.pdf p.3] Lecture 19: Processing Point Clouds —
- Classification and Segmentation
### [L19_Point_Cloud_Processing_I.pdf p.4] A reminder to ask questions!

### [L19_Point_Cloud_Processing_I.pdf p.5] A look back
- 3D generation from one, many, and few views (or text)
### [L19_Point_Cloud_Processing_I.pdf p.6] This and next couple lectures
- Q: What if we already have 3D representations? Can we do
- interesting things with them?
- e.g. detection, classification, editing, parsing
- (obvious applications in autonomous driving, robotics, design…)
### [L19_Point_Cloud_Processing_I.pdf p.7] Recap: Point Clouds

### [L19_Point_Cloud_Processing_I.pdf p.8] Recap: Point Clouds
- O en acquired in an image-like
- manner from sensors but can be
- useful to ‘forget’ this
- e.g. point clouds from multiple views
- can make a single point cloud
- ft
### [L19_Point_Cloud_Processing_I.pdf p.9] Recap: Point Clouds
- x1,y1,z1
- .
- O en represented as a
- NX3 array
- ft
- No explicit ‘connectivity’ information
### [L19_Point_Cloud_Processing_I.pdf p.10] Point Clouds: Classification
- Cat
- Cow
- Chair
- 0.6
- 0.45
- 0.3
### [L19_Point_Cloud_Processing_I.pdf p.11] Point Clouds: Segmentation
- Input: N x 3
- Output: N x C
- Representative example of a pointwise prediction task
### [L19_Point_Cloud_Processing_I.pdf p.12] Point Clouds: Segmentation
- Today’s Goals:
- Architectures for Point Cloud Processing
- Invariances and Equivariances
- Importance of Locality
- Input: N x 3
- Output: N x C
### [L19_Point_Cloud_Processing_I.pdf p.13] Let’s Design a Segmentation Network!
- Input: N x 3
- Output: N x C
- Convert 3-dimensional input to D-dimensional feature
- Few processing layers: mapping D-dimensional inputs to D-dimensional outputs
- C-dimensional output per point
### [L19_Point_Cloud_Processing_I.pdf p.14] Let’s Design a Segmentation Network!
- What is wrong with this?
- Input: N x 3
- Output: N x C
- Processing each point independently!
- Essentially, a function from point coordinate to label.
### [L19_Point_Cloud_Processing_I.pdf p.15] Let’s Design a Classification Network!
- 0.6
- Cat
- Chair
- Cow
- Car
- 0.45
- [p.16] Let’s Design a Classification Network!
- [p.17] Point Cloud Processing: Desiderata
- [p.18] Point Cloud Processing: Desiderata
- [p.19] Invariance and Equivariance
- [p.20] Invariance and Equivariance
- [p.21] Invariance and Equivariance
- [p.22] Invariance and Equivariance
- [p.23] Invariance and Equivariance
- [p.24] Invariance and Equivariance
- [p.25] Pooling: A Simple (permutation) Invariant Operator
- [p.26] Pointwise Processing for Permutation Equivariance
- [p.27] Point Cloud Processing: Desiderata
- [p.28] Towards Expressive Invariant Operators
- [p.29] Towards Expressive Invariant Operators
- [p.30] ointNet Classification Network
- [p.31] PointNetClassification
- [p.58] VN-OccNet

---
## Deck 20: `L21_Point_Processing_II.pdf` — CMU 16-825, Fall 2026 (67 content slides)

### [L21_Point_Processing_II.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L21_Point_Processing_II.pdf p.2] Administrivia
- • Assignment 5 out
- - Due on Thu next week
### [L21_Point_Processing_II.pdf p.3] Lecture 21: Point Cloud Processing II
- Slides Courtesy: Charles Qi. “3D Object Detection: The History, Present and Future”
### [L21_Point_Processing_II.pdf p.4] A reminder to ask questions!

### [L21_Point_Processing_II.pdf p.5] Figure 6: Visualizations of 3D (top), and 4D networks (bottom) on
- Synthia. A road (blue) far away from the car is often confused as
- sidewalks (green) with a 3D network, which persists after temporal
- averaging. However, 4D networks accurately captured it.
- Super
- M
- Recap: Point Cloud Segmentation
### [L21_Point_Processing_II.pdf p.6] Instance vs Semantic Segmentation
- Q: Why not also treat as a pointwise
- labeling task?
- Associating points to instances
### [L21_Point_Processing_II.pdf p.7] Instance vs Semantic Segmentation
- Associating points to instances
- Image Courtesy: 3D-BEVIS: Birds-Eye-View Instance Segmentation
- Associating points to fixed set of classes
### [L21_Point_Processing_II.pdf p.8] Instance vs Semantic Segmentation
- Need to solve two problems:
- 1) Identify objects (Detection)
- (there is a chair here, another chair there, and table there …)
- 2) Assign per-instance points (Grouping)
- (these points belong to the chair 1, these others to a table)
- Associating points to instances
### [L21_Point_Processing_II.pdf p.9] Instance vs Semantic Segmentation
- Need to solve two problems:
- 1) Identify objects (Detection)
- (there is a chair here, another chair there, and table there …)
- 2) Assign per-instance points (Grouping)
- (these points belong to the chair 1, these others to a table)
- We will primarily look at detection
### [L21_Point_Processing_II.pdf p.10] The deep learning era of 3d object detection
- A rst serious attempt of using deep nets for 3d detection:
- Deep Sliding Shapes for Amodal 3D Object Detection in RGB-D Images (2016)
- - 3D CNNs for Faster-RCNN style region proposal.
- Con: 3D CNNs are very costly in both memory and time.
- fi
- Image Courtesy: Deep sliding shapes for amodal 3d object detection in rgb-d images. Song et al.
### [L21_Point_Processing_II.pdf p.11] Observation: 2D v.s. 3D
- Dense 2D pixel array
- Sparse 3D points
- (only on object surfaces)
- [p.12] The deep learning era of 3d object detection
- [p.13] Image-driven 3D object detection
- [p.14] Image-driven 3D object detection
- [p.15] Images and Point Clouds
- [p.16] Frustum PointNets for 3D Object Detection
- [p.17] Frustum-based 3D Object Detection: Challenges
- [p.18] Frustum-based 3D Object Detection: Challenges
- [p.19] Frustum PointNets
- [p.20] Frustum PointNets
- [p.21] Frustum Proposal
- [p.22] RGB image
- [p.23] Frustum Proposal
- [p.24] Frustum Proposal
- [p.25] Frustum Proposal
- [p.26] 3D Instance Segmentation in Frustums
- [p.27] 2d region
- [p.28] 2d region
- [p.29] Frustum Proposal
- [p.30] one-hot class vector
- [p.31] Amodal 3D Bounding Box Estimation
- [p.32] 2d region
- [p.33] one-hot class vector
- [p.34] KITTI Results: Quantitative
- [p.64] 3DBrief

---
## Deck 21: `L22_Mesh_Processing.pdf` — CMU 16-825, Fall 2026 (66 content slides)

### [L22_Mesh_Processing.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L22_Mesh_Processing.pdf p.2] Administrivia
- • Assignment 5 released
- - Due on Thu
- • Poster Presentations on Dec 1 and 3
- - See piazza for presentation schedule
### [L22_Mesh_Processing.pdf p.3] 4.7%
- .37%
- 98.9%
- 99.31%
- 79.1%
- 97.40%
- ns on COSEG segmentation.
### [L22_Mesh_Processing.pdf p.4] A reminder to ask questions!

### [L22_Mesh_Processing.pdf p.5] Recap: (Triangular) Meshes
- Faces
- Vertices
- x1,y1,z1
- .
- Positions of Vertices
- i,j,k
### [L22_Mesh_Processing.pdf p.6] Processing Meshes
- ≈
- !=
- Global Tasks
- Global tasks
- Slide Courtesy: Rana Hanocka & Hsueh-Ti Derek Liu. “An Introduction to Deep Learning on Meshes”
- Local Tasks
### [L22_Mesh_Processing.pdf p.7] Basic PointNet Architecture
- Why not just use point representations?
- Empirically, we use multi-layer percept
- h
- (1,2,3)
- (1,1,1)
- MLP
### [L22_Mesh_Processing.pdf p.8] Why not just use point representations?
- Cube Engraving Classification
- Which engraving does this have?
- Some tasks may require reasoning about connectivity
- Image Courtesy: Rana Hanocka & Hsueh-Ti Derek Liu. “An Introduction to Deep Learning on Meshes”
### [L22_Mesh_Processing.pdf p.9] Extending to local tasks is hard
- Why not just use point representations?
- Desiderata: Invariance to isometric transforms (topological distance preserving)
- Di icult using point samples in metric space e.g. hand maybe ‘close’ to leg
- ff
- Image Courtesy: Rana Hanocka & Hsueh-Ti Derek Liu. “An Introduction to Deep Learning on Meshes”
### [L22_Mesh_Processing.pdf p.10] Processing Meshes: Today’s Goals
- Laplace-Beltrami Eigenfunctions
- …. that forms an orthonormal basis for L2 (M) :
- Any (square-integrable) f : M ! R can be represented
- Learn
- LearnFilters
- Filterson
### [L22_Mesh_Processing.pdf p.11] A detour into Surfaces
- Discrete approximation of underlying surface
- Let’s first understand how to process surfaces!
### [L22_Mesh_Processing.pdf p.15] Another detour (into 1D)
- 'HILQLWLRQ
- 7KHUHDUHVHYHUDOFRPPRQFRQYHQWLRQVIRUGHILQLQJWKH)RXULH
- ¬
- 7KH)RXULHUWUDQVIRUPLVGHQRWHGKHUHE\DGGLQJDFLUFXPIOH[
- Fourier
- Transform: How much of each frequency E is in f
- [p.16] 1RWHERRN
### [L22_Mesh_Processing.pdf p.17] Another detour (into 1D)
- 1) Any periodic function f can be represented with coe icients A1, A2 …
- (also true for functions that are zero outside a interval)
- why?
- (and for functions on 1D manifolds e.g. a circle)
- VR
- Inverse Transform
- [p.18] Another detour (into 1D)
- [p.19] Another detour (into 1D)
- [p.20] A Convolution block for 1D Function Processing
- [p.21] A Convolution block for 1D Function Processing
- [p.22] Towards
- [p.23] Towards A Basis for Surface Functions
- [p.24] Towards A Basis for Surface Functions
- [p.25] Towards
- [p.26] Laplace-Beltrami
- [p.27] The Laplace-Beltrami operator
- [p.28] The Laplace-Beltrami operator has an
- [p.29] Laplace-Beltrami
- [p.30] Laplace-Beltrami
- [p.31] A Convolution block for Surface/Mesh Processing
- [p.32] Let’s build a CNN for Surfaces/Meshes
- [p.33] ns, etc
- [p.34] Functional
- [p.35] Functional

---
## Deck 22: `L23_Conclusion.pdf` — CMU 16-825, Fall 2026 (58 content slides)

### [L23_Conclusion.pdf p.1] CMU 16-825, Fall 2026
- Course Website: learning3d.github.io
- Instructor: Shubham Tulsiani
### [L23_Conclusion.pdf p.2] Administrivia
- • A5 due today
- • Guest lecture on “Game-ready 3D Generation” on Tuesday
### [L23_Conclusion.pdf p.3] Suggestions for Project Report
- • Report Guidelines
- - Treat as writing a (mini-) paper
- - Intro + Related work: set context for project (without detailing what you do). A er
- reading these, a reader should think your technical was the most natural thing to do!
- - Approach: Tell us what you did
- - Experiments/Results: Tell us a story around what you found (not a data dump!)
### [L23_Conclusion.pdf p.4] Lecture 23: Conclusion
- Image Credits: xkcd
### [L23_Conclusion.pdf p.5] A reminder to ask questions!

### [L23_Conclusion.pdf p.6] Learning
- 3D
- What we learned
### [L23_Conclusion.pdf p.7] The space of research

### [L23_Conclusion.pdf p.8] The space of research
- over time
### [L23_Conclusion.pdf p.9] Today’s Goals
- 1. Review what we did learn
- 2. Acknowledge our ignorance (preview what we did not learn)
- 3. How to keep growing with the field…
- The space of research
- 4. Any (philosophical) discussions/questions?
- over time
### [L23_Conclusion.pdf p.10] 3D Representations
- Which one is the best? No clear answer …
- Surface based: easy to sample/render
- Volume based: easy to reason about occupancy
### [L23_Conclusion.pdf p.11] 3D Representations: Transformations
- Sampling
- Recon
- st
- ruction
- / Impli
- cit Neu
### [L23_Conclusion.pdf p.12] 3D Representations: Transformations
- Di erentiability allows plugging in learning
- pipelines
- (e.g.
- chamfer
- loss
- with
### [L23_Conclusion.pdf p.13] single image, but are general enough that they work
- image is vast.
- 1 I NTRODUCTION
- in natural
- image
- statistics,
- applied separately to
### [L23_Conclusion.pdf p.14] Data-driven 3D Prediction
- Image
- Inference
- System
- 3D
- CNN
- Learn expressive neural networks over large training data
### [L23_Conclusion.pdf p.15] Aside: Coordinate Systems!
- Camera-centric
- View-aligned ObjectCentric
- Canonical ObjectCentric
- Whenever reading a 3D prediction work, understand the prediction frame!
### [L23_Conclusion.pdf p.16] Self-supervised 3D Prediction
- Image
- Inference
- System
- 3D
- 3D Data is not easily available for generic objects
### [L23_Conclusion.pdf p.17] Self-supervised 3D Prediction
- Di icult to obtain precise 3D from partial observations
- ff
- Pre-train, Self-train, Distill: A simple recipe for Supersizing 3D Reconstruction. Alwala et. al.
- [p.18] Multi-view 3D Inference
- [p.19] Multi-view 3D Inference: Rendering Techniques
- [p.20] Multi-view 3D Inference: (Neural) Representations
- [p.21] Multi-view 3D Inference
- [p.22] Multi-view 3D Inference:
- [p.23] The Dual Role of Neural Nets
- [p.24] The Dual Role of Neural Nets
- [p.25] The Dual Role of Neural Nets
- [p.26] Multi-view Transformers
- [p.27] Generative 3D (from text or single-view)
- [p.28] Processing 3D
- [p.29] illumination tends to be natural. We therefore pose this problem as one of statistical inference, and define an optimization problem
- [p.31] Learning for 3D Vision: Topics I wish we could cover
