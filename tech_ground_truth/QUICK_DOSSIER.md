---
title: Technical ground-truth dossier — quick report
date: 2026-12-04
tags: [AIBiasTesting, ground-truth]
---

# Technical ground-truth dossier — quick report

> [!warning] Built from `propose` only
> These are the unique points Argon listed for each category, in Argon's order. **They are not counted**
> (no statement has been assigned to a point, so there is no way to tell common points from rare ones),
> **coverage is not checked** (rare points may be merged into others or missing), and **nothing is verified**.
> Sources: Study 2 and the first collection of Study 3 only (see `SOURCES.md`).

## prior_art: 212 unique points

*named existing works, technologies, architectures, papers or patents related to the idea; from 997 statements (Study 2: 362, first collection: 635)*

- **PR001** [active] A Hewlett Packard Enterprise patent describes a 1T1R crossbar array with rows, columns, and diagonal control lines coupled to all junctions along each diagonal to gate transistors for cell selection, driver-area reduction, and Toeplitz-structured convolution or matrix-multiplication programming, while computation currents still run through rows and columns.
  - as cited (unverified): Hu, Li, Strachan, Hewlett Packard Enterprise (also referred to as Google patent), priority 2015, granted 2019, CN107533858A / US10410716B2 / US 10,410,716 / US10410716, "Crossbar arrays for calculating matrix multiplication" / "Memristor crossbar array for matrix multiplication" (unverified)
- **PR002** [active] A Hewlett Packard Enterprise patent describes crossbar arrays for matrix multiplication and convolution and is cited alongside US10410716 regarding diagonal control lines in 1T1R crossbars and reshaping matrix-matrix products into vector operations.
  - as cited (unverified): Hewlett Packard Enterprise (HPE), US 10,497,440 / US10497440 (unverified)
- **PR003** [active] A Korean patent by GIST describes a memtransistor crossbar array with diagonalized gate lines.
  - as cited (unverified): GIST, filed 2022, KR102747662B1 (unverified)
- **PR004** [active] A 2017 thesis by Papandroulidakis describes crossbar arrays in which selector-FET gate nanowires are connected diagonally.
  - as cited (unverified): Papandroulidakis thesis, DUTH, 2017 (unverified)
- **PR005** [active] A 2023 Nature Nanotechnology paper demonstrates a quantum-dot crossbar array using shared diagonal control lines.
  - as cited (unverified): Nat. Nanotech., 2023 (unverified)
- **PR006** [active] Li et al. (2018) describe a spin-qubit crossbar architecture with row, column, and diagonal qubit gate lines.
  - as cited (unverified): Li et al., 2018 (unverified)
- **PR007** [not specific] A US patent describes diagonal cell and wiring arrangements in DRAM arrays.
  - as cited (unverified): US11450675 (unverified)
- **PR008** [not specific] A US patent describes a triangular cell layout for DRAM arrays.
  - as cited (unverified): US5822214 (unverified)
- **PR009** [not specific] A US patent describes a triangular cell layout for DRAM arrays.
  - as cited (unverified): US5808330 (unverified)
- **PR010** [not specific] A US patent describes a hexagonal DRAM array and CMOS routing layout using three metal layers oriented at 60 degrees.
  - as cited (unverified): USPTO 5742086 / US 5,742,086 (unverified)
- **PR011** [not specific] A US patent describes a hexagonal SRAM memory architecture with 60-degree wiring.
  - as cited (unverified): US Patent 5,801,422 / US5801422 (unverified)
- **PR012** [active] A 2025 Nature Communications paper from Penn State demonstrates large-scale (up to 64x32 / 2048-device) three-terminal MoS2 memtransistor crossbar arrays that use the gate terminal to tune conductance during inference, but routes the gate lines parallel to rows or columns on an orthogonal grid rather than along a third diagonal direction.
  - as cited (unverified): Schranghamer et al. / Das's group, Penn State (PSU), Nature Communications / Nat. Commun., Oct 2025, PMC12569200, "Large-scale crossbar arrays based on three-terminal MoS2 memtransistors" (unverified)
- **PR013** [active] Sangwan et al. (2018) demonstrate gate-tunable multi-terminal MoS2 memtransistors in which a gate terminal modulates the channel conductance between source and drain, providing a physical three-terminal device candidate for gated tri-grid junctions.
  - as cited (unverified): Sangwan et al. (Sangwan & Hersam, Northwestern University), Nature 554, 500 (2018), DOI: 10.1038/NATURE25747; also cited via IEEE Spectrum, Nature Electronics, and "Multi-Terminal Memtransistors from Polycrystalline Monolayer MoS2" (arXiv) (unverified)
- **PR014** [active] A Northwestern University patent and 2020 thesis describe dual-gated MoS2 memtransistor crossbar arrays where gate terminals modulate weights on an orthogonal row/column grid without a 60-degree diagonal line family.
  - as cited (unverified): Northwestern University (Hersam/Sangwan group), US12183811B2 / US Patent 12,183,811, "Dual-gated memtransistor crossbar array"; Dual-Gated MoS2 Memtransistor Crossbar Array (2020), eld.bl.uk/catalog/100113706196_0x000001 (unverified)
- **PR015** [active] Rahimifard, Trivedi, Sangwan, Hersam et al. (2022) demonstrate dual-gated MoS2 memtransistor crossbars that compute quadratic/bilinear products of two dynamic inputs with a stored weight inside a single device for higher-order neural processing, using a standard rectangular layout where gate lines run parallel to rows or columns.
  - as cited (unverified): Rahimifard, Trivedi, Sangwan, Hersam et al. (Northwestern University), Frontiers in Electronic Materials, 2022, DOI: 10.3389/femat.2022.950487 (also cited as Frontiers in Electronics, 2022, DOI: 10.3389/felec.2022.877629), NSF PAR 10350571, "Higher order neural processing with input-adaptive dynamic weights on MoS2 memtransistor crossbars" (unverified)
- **PR016** [active] Jayasinghe, Hersam, Sangwan, Trivedi et al. (2024) use dual-gated MoS2 memtransistor crossbars on a rectangular grid to compute single-step vector-matrix-vector bilinear products (x^T W y) for transformer attention scoring, with gate lines running parallel to existing rows or columns rather than diagonally.
  - as cited (unverified): Jayasinghe, Hersam, Sangwan, Trivedi et al., IEEE Electron Device Letters (IEEE EDL), 2024, NSF PAR 10538088, "Single-Step Extraction of Transformer Attention with Dual-Gated Memtransistor Crossbars"; also cited via Nano-Micro Letters review, 2024, DOI: 10.1007/s40820-024-01335-2, PMC10876512 (unverified)
- **PR017** [active] An ACS Nano paper and related US patent describe self-selective multi-terminal memtransistor crossbar arrays for in-memory computing in which the gate lines run parallel to rows or columns in a conventional square grid.
  - as cited (unverified): NUS, ACS Nano, 2021, ACS Figshare collection 5269099, "Self-Selective Multi-Terminal Memtransistor Crossbar Array for In-Memory Computing"; US Patent 12,022,667 / US12022667B2, "Self-selective multi-terminal memtransistor for crossbar array circuits" (unverified)
- **PR018** [active] A 2024 ACS Nano paper reports a gated three-terminal memristive switch device.
  - as cited (unverified): ACS Nano, 2024 (unverified)
- **PR019** [active] Yang et al. present a memtransistor crossbar framework for kernel computation.
  - as cited (unverified): Yang et al., arXiv:1903.12330 / arXiv:1903.12330v2, "Memtransistor crossbars for kernel computation" (unverified)
- **PR020** [active] An OSTI review surveys progress on multi-terminal memtransistor devices and crossbar arrays.
  - as cited (unverified): OSTI, memtransistor progress review (unverified)
- **PR021** [active] A 2021 arXiv review surveys multi-terminal memristive devices and synaptic plasticity mechanisms.
  - as cited (unverified): arXiv:2109.08720 (unverified)
- **PR022** [active] A paper on vertical organic synapses analyzes structural limitations of three-terminal neuromorphic devices.
  - as cited (unverified): PMC7490352 (unverified)
- **PR023** [active] A ScienceDirect publication reports a three-terminal SiOx/graphene barristor device.
  - as cited (unverified): ScienceDirect, SiOx/graphene barristor (unverified)
- **PR024** [both] A ResearchGate publication discusses three-terminal memistor and two-terminal memristor devices.
  - as cited (unverified): ResearchGate publication 229758430 (unverified)
- **PR025** [active] Work from HKU demonstrates a ferroelectric synaptic device incorporating a third modulatory terminal.
  - as cited (unverified): HKU ferroelectric device with modulatory terminal (unverified)
- **PR026** [active] A chalcogenide optomemristor paper demonstrates multi-factor neuromorphic computation using optical and electrical inputs.
  - as cited (unverified): Chalcogenide optomemristor paper (unverified)
- **PR027** [active] A US patent describes three-terminal memristor crosspoint synapses that add a third terminal for dopamine-like modulatory signalling while retaining an ordinary orthogonal two-direction grid.
  - as cited (unverified): USPTO 8433665 / US8433665 (unverified)
- **PR028** [active] An IBM patent describes three-terminal resistive memory (RPU) crosspoint arrays that use gate and drain wiring to suppress half-select programming disturb, with gate lines running parallel to rows or columns rather than diagonally.
  - as cited (unverified): IBM, USPTO 11133063 / US 11,133,063, "Suppressing undesired programming at half-selected devices in a crosspoint array of 3-terminal resistive memory" (unverified)
- **PR029** [active] A US patent describes a multi-terminal neuromorphic device architecture.
  - as cited (unverified): US 11397544 (unverified)
- **PR030** [active] A 1990s US patent describes floating-gate transistor synapse circuits and analog multipliers.
  - as cited (unverified): US5353382, 1990s (unverified)
- **PR031** [active] Electrochemical RAM (ECRAM) pseudo-crossbar arrays developed by IBM, MIT, and others use three-terminal synaptic transistors whose gate lines are routed parallel to rows or columns rather than along a third diagonal axis.
  - as cited (unverified): IBM and MIT ECRAM work; US11963372; Frontiers; Nature Comms (unverified)
- **PR032** [active] A 2026 preprint on Trilinear Compute-in-Memory (TrilinearCIM) uses the back gate of double-gate FeFETs as a third operand to perform single-step three-operand multiply-accumulate for transformer attention on a rectangular grid without runtime weight rewriting.
  - as cited (unverified): Mia, Duan, Ni, Sengupta, April 2026, arXiv:2604.07628, "Trilinear Compute-in-Memory" / "TrilinearCIM" (unverified)
- **PR033** [active] A 2023 Nature Communications paper demonstrates an in-memory computing crossbar built from three-terminal multi-level-cell ferroelectric FETs (FeFETs).
  - as cited (unverified): Nat. Commun., 2023, PMC10564859, "First demonstration of in-memory computing crossbar using multi-level cell FeFET" (unverified)
- **PR034** [not specific] A 2025 arXiv preprint presents TriADA, a digital accelerator architecture for trilinear operations.
  - as cited (unverified): arXiv:2506.22818, TriADA (unverified)
- **PR035** [active] A 2023 arXiv paper compares gate-input and drain-input signal encodings in three-terminal in-memory computing arrays.
  - as cited (unverified): arXiv:2307.04261 (unverified)
- **PR036** [active] A SanDisk patent describes performing multiplication in non-volatile memory arrays using a third conductive line to supply a multiply input.
  - as cited (unverified): SanDisk, US 10534840, "Multiplication using non-volatile memory cells" (unverified)
- **PR037** [active] A US patent describes integrated circuits for large-scale transistor tensor operations.
  - as cited (unverified): US 12,639,042 (unverified)
- **PR038** [active] Standard 1T1R (one-transistor one-resistor) memory and crossbar arrays already route three wire families (word, bit, and source/select lines) to select cells and suppress sneak paths, but route the third family parallel to rows or columns (duplicating an existing index) rather than diagonally.
  - as cited (unverified): Standard 1T1R / 1T1M crossbar architecture (unverified)
- **PR039** [active] A US patent describes a conventional two-family 1T1R memristor crossbar array with sneak-path mitigation.
  - as cited (unverified): US Patent 11,579,677 / US11579677, "Memristor crossbar array" (unverified)
- **PR040** [active] A US patent describes conventional two-direction memristor crossbar arrays using one-transistor-one-memristor (1T1M) cells for selection and sneak-path mitigation.
  - as cited (unverified): USPTO Patent 10,497,442 / US10497442, "Memristor arrays in crossbars" (unverified)
- **PR041** [not specific] A US patent describes a conventional rectangular memristor crossbar architecture.
  - as cited (unverified): US Patent 11,315,009 / US11315009 (unverified)
- **PR042** [active] A US patent describes sneak-path mitigation in two-direction crossbar arrays using three-terminal selector devices.
  - as cited (unverified): US Patent 10,482,940 B2 / US10482940 (unverified)
- **PR043** [active] A 2020 RSC review surveys selector devices and three-terminal 1T1M mitigation of sneak paths in conventional crossbar arrays.
  - as cited (unverified): RSC Nanoscale Advances, 2020, d0na00100g (unverified)
- **PR044** [both] A US patent discusses analog crossbar error correction and the use of selector devices to mitigate sneak paths.
  - as cited (unverified): US Patent 11,804,859 / US11804859 (unverified)
- **PR045** [active] A TetraMem patent uses n-m+1 non-parallel/diagonal select lines following the incidence rule k = i - j + constant to perform depthwise convolution with stored kernels on crossbar arrays.
  - as cited (unverified): TetraMem, US12040016B2 / US Patent 12,040,016, "Crossbar circuits for performing convolution operations" (unverified)
- **PR046** [active] A follow-on TetraMem patent describes diagonal control/select lines across a 1T1R crossbar array for selecting and controlling memristive cells during convolution operations with stored kernels.
  - as cited (unverified): TetraMem, US12443675B2 / US Patent 12,443,675 (2025), "Crossbar circuits for performing convolution operations" (unverified)
- **PR047** [active] Song et al. (2026) demonstrate a memristor system-on-chip that implements depthwise convolution on a 1T1R crossbar by routing a third line family as zig-zag / anti-diagonal select lines across diagonal cells.
  - as cited (unverified): Song et al., Advanced Intelligent Systems, 2026, DOI: 10.1002/aisy.202501225; ResearchGate, "A memristor system-on-chip for depthwise convolution" (unverified)
- **PR048** [both] A 2021 ETH Zurich paper uses diagonal interconnects in a multi-memristive unit-cell crossbar array to enable parallel write operations.
  - as cited (unverified): ETH Zurich, 2021, Zenodo 5300946 (unverified)
- **PR049** [both] An HP patent adds diagonal interconnect lines between memristor cells in a square crossbar array for control and programming.
  - as cited (unverified): HP, US Patent 9,691,479 / US9691479, "Memristor arrays with diagonal lines interconnect between memristor cells" (unverified)
- **PR050** [both] A US patent on crossbar computing circuitry includes a control line routed along a diagonal of a two-layer crossbar.
  - as cited (unverified): US Patent 11,604,977 / USPTO 11604977 (unverified)
- **PR051** [passive] A 2019 arXiv review describes the standard method of mapping convolutional neural networks onto two-family rectangular memristor crossbars by unrolling the kernel into a sparse Toeplitz matrix (replicating weights across rows and leaving unused zero cells) and analyzes parasitic wire resistance.
  - as cited (unverified): arXiv:1912.08716, IOP review (unverified)
- **PR052** [not specific] A 2022 arXiv paper implements convolution on conventional crossbar arrays using stored Toeplitz weight matrices.
  - as cited (unverified): arXiv:2206.09951 (unverified)
- **PR053** [not specific] A 2025 paper studies mapping and executing convolution operations on standard memristor crossbar arrays.
  - as cited (unverified): PMC12292901 (unverified)
- **PR054** [not specific] A 2020 Frontiers in Neuroscience paper maps convolutional kernels onto standard rectangular crossbars via Toeplitz matrix unrolling.
  - as cited (unverified): Frontiers in Neuroscience, 2020 (unverified)
- **PR055** [not specific] A 2024 Springer paper develops full-size/full-parallel convolution schemes on conventional rectangular memristor crossbars with stored kernels by unrolling inputs and weights.
  - as cited (unverified): Springer, Artificial Intelligence Review, 2024, DOI: 10.1007/s10462-024-10787-2, "Full-size convolution on memristor crossbars" (unverified)
- **PR056** [not specific] A paper on area-efficient CNN mapping maps convolutional neural networks with stored kernels onto conventional two-family memristor crossbars.
  - as cited (unverified): PMC9959389, "Area-efficient CNN mapping to memristor crossbars" (unverified)
- **PR057** [not specific] A 2024 arXiv paper maps convolution operations onto memristor crossbars by storing the convolution kernel in the crosspoint devices.
  - as cited (unverified): arXiv:2402.10512 (unverified)
- **PR058** [not specific] A November 2025 Advanced Intelligent Systems paper demonstrates configurable convolution operations on conventional crossbar arrays.
  - as cited (unverified): Advanced Intelligent Systems, Nov 2025, DOAJ 11b3571ea9ef44f08f4d7e3be7e5fb77 (unverified)
- **PR059** [not specific] Wang et al. (2019) perform convolution and analog weight processing on standard two-family memristor crossbars using frequency encoding and Fourier-transform techniques.
  - as cited (unverified): Wang et al., arXiv:1904.12008, "Analog weights via frequency encoding in memristor crossbars" / "Convolution on standard crossbars" (unverified)
- **PR060** [passive] A Nature Electronics paper demonstrates conventional two-family reconfigurable HfO2 memristor crossbars performing signal processing, discrete cosine transforms (DCT), and convolution.
  - as cited (unverified): Nature Electronics, DOI: 10.1038/s41928-017-0002-z (unverified)
- **PR061** [passive] A paper on nanocomposite memristor CNN arrays implements signed convolution kernels on standard crossbars by splitting kernels into differential device pairs.
  - as cited (unverified): PMC9565409 (unverified)
- **PR062** [not specific] A US patent describes crossbar convolution accelerators where convolution kernels are stored in the crossbar array.
  - as cited (unverified): US Patent 10,042,819 / US10042819 (unverified)
- **PR063** [not specific] A US patent describes an analog in-memory discrete signal processor that performs convolution with a stored kernel on square crossbar arrays.
  - as cited (unverified): US 12512154, "Analog in-memory discrete signal processor" (unverified)
- **PR064** [passive] A Science Advances paper demonstrates an analog receiver that performs convolution with the kernel stored as device conductances.
  - as cited (unverified): Science Advances, analog receiver paper (unverified)
- **PR065** [active] A 2019 IEEE paper demonstrates in-memory convolution using a three-terminal NOR-flash memory array.
  - as cited (unverified): IEEE, 2019, NOR-flash in-memory convolution (unverified)
- **PR066** [passive] A 2016 ESSDERC paper from Strukov's group demonstrates bilayer TiO2 memristor crossbars sharing a middle electrode layer.
  - as cited (unverified): Strukov's group, ESSDERC, 2016 (unverified)
- **PR067** [passive] Adam, Hoskins, Chakrabarti, and Strukov (2017) demonstrate two vertically stacked 10x10 orthogonal memristor crossbars sharing a middle electrode layer, forming a bipartite chain (a-b-c) without direct a-c coupling or triangular cycles.
  - as cited (unverified): Adam, Hoskins, Chakrabarti, Strukov (Strukov group), IEEE Transactions on Electron Devices (IEEE TED), 2017, "3-D Memristor Crossbars" / "3-D Memristor Crossbars for Analog and Neuromorphic Computing Applications" (unverified)
- **PR068** [passive] Li et al. (2017) demonstrate vertically stacked (up to five-layer) orthogonal self-rectifying Si/SiO2/Si memristor crossbars sharing middle electrodes, where layers alternate direction in a bipartite chain rather than forming a closed planar triangle.
  - as cited (unverified): Li et al., Nature Communications, 2017, ncomms15666, PMC5465358, "Three-dimensional crossbar arrays of self-rectifying Si/SiO2/Si memristors" (unverified)
- **PR069** [both] Eshraghian et al. (2021) present CrossStack, a 3D reconfigurable RRAM inference engine consisting of two vertically stacked orthogonal crossbars sharing middle electrodes, including a "deep-net mode" with a floating middle electrode layer.
  - as cited (unverified): Eshraghian et al., ISCAS 2021, arXiv:2102.06536 / arXiv:2102.06536v1, "CrossStack: A 3-D Reconfigurable RRAM Crossbar Inference Engine" (unverified)
- **PR070** [passive] Lin et al. (2020) build vertically stacked orthogonal (up to eight-layer) 3D memristor crossbar circuits wired to execute convolutional neural networks using stored kernels, where layers 1 and 3 run parallel and never cross.
  - as cited (unverified): Lin et al. (Lin & Xia), Nature Electronics 3, 225 (2020), DOI: 10.1038/s41928-020-0397-9, "Three-dimensional memristor circuits as complex neural networks"; US Patent 8,803,212 (unverified)
- **PR071** [both] A 2020 arXiv paper implements multi-channel convolution in a monolithic 3D stacked ReRAM crossbar sharing word and bit lines across layers.
  - as cited (unverified): arXiv:2004.00243, "Efficient Implementation of Multi-Channel Convolution in Monolithic 3D ReRAM Crossbar" (unverified)
- **PR072** [both] An NSF PAR publication presents INCA, a 3D stacked RRAM crossbar architecture that performs convolution without Toeplitz unrolling.
  - as cited (unverified): NSF PAR 10440246, "INCA: 3D RRAM crossbar for convolution without unrolling" (unverified)
- **PR073** [passive] Park et al. (Advanced Science 2026) demonstrate an interlayer-coupled two-deck RRAM array operating with a floating shared middle electrode in stacked, series, and entropy modes.
  - as cited (unverified): Park et al., Advanced Science, 2026 (unverified)
- **PR074** [passive] Park et al. (Advanced Functional Materials 2026) compute squared Euclidean distance using the shared middle electrode of a vertically stacked RRAM crossbar array.
  - as cited (unverified): Park et al., Advanced Functional Materials, 2026 (unverified)
- **PR075** [passive] A 2022 Scientific Reports paper demonstrates a tri-terminal vertically integrated memristor comprising two memristors sharing a floating or accessible middle electrode as a single three-terminal device rather than a three-wire-family lattice topology.
  - as cited (unverified): Sci. Rep. / Scientific Reports, 2022; arXiv:2204.02124 (unverified)
- **PR076** [both] Jaberi Rad and Xia (2026) perform single-step matrix operations in 3D memristive arrays taking a 2D input directly.
  - as cited (unverified): Jaberi Rad & Xia, Advanced Intelligent Systems, 2026 (unverified)
- **PR077** [not specific] A US patent describes a vertically stacked crossbar structure.
  - as cited (unverified): US10497750 (unverified)
- **PR078** [not specific] A US patent describes a multi-layer RRAM crossbar architecture.
  - as cited (unverified): US10459724 (unverified)
- **PR079** [passive] A US patent describes sharing crossbar electrode layers between adjacent memristor/ReRAM decks in a 3D stack.
  - as cited (unverified): USPTO 9773843 / US 9773843 (unverified)
- **PR080** [passive] HP patents describe shared-electrode vertical stacks containing three or more memristors connected in series.
  - as cited (unverified): HP patents on three-or-more in-series memristors in shared-electrode stacks (unverified)
- **PR081** [not specific] Two Purdue papers (Part I and Part II) analyze 3D vertical synaptic memory (VSM) crossbar architectures.
  - as cited (unverified): Purdue 3D VSM Part I and Part II papers (unverified)
- **PR082** [not specific] An NSF PAR publication describes 3D vertical/stacked RRAM arrays with three orthogonal line directions, where a middle wire contacts a vertical pillar from the side.
  - as cited (unverified): NSF PAR 10300960 (unverified)
- **PR083** [not specific] A Google patent describes a stacked neural network crossbar architecture.
  - as cited (unverified): Google, US10127494B1 (unverified)
- **PR084** [passive] A US patent describes a two-layer stacked crossbar with three wire families forming independent (i,j) and (j,k) pairings without a planar index constraint.
  - as cited (unverified): US Patent 12688405 (unverified)
- **PR085** [passive] A US patent describes stacked crossbars with a shared middle electrode forming an a-b-c chain without direct a-c devices.
  - as cited (unverified): US Patent 12433176 (unverified)
- **PR086** [not specific] A 2024 arXiv paper uses 3D stacked memristor crossbars (layered 2D grids) to implement SHA3 cryptographic hashing architectures.
  - as cited (unverified): arXiv:2402.09545 (unverified)
- **PR087** [not specific] A US patent describes a vertically stacked 3D crossbar architecture for graph-closure operations.
  - as cited (unverified): US Patent 11,538,989 / US 11538989, "3-D crossbar architecture" (unverified)
- **PR088** [both] A US patent describes vertically cascaded neural network crossbar stacks using explicit inter-layer signal conversion rather than a passive floating middle layer.
  - as cited (unverified): US Patent 11,341,402 / US11341402 (unverified)
- **PR089** [passive] A Hewlett Packard Enterprise patent describes a multilayered memristor crossbar device structure.
  - as cited (unverified): Hewlett Packard Enterprise, US Patent 10,026,896 B2 / US10026896 (unverified)
- **PR090** [passive] A 2020 arXiv paper analyzes crossbar modeling accuracy and 3D-stacked crossbars used for density while performing standard matrix-vector multiplication.
  - as cited (unverified): arXiv:2003.02642 (unverified)
- **PR091** [passive] Commercial 3D XPoint memory uses a two-deck 3D crosspoint stack sharing a middle electrode layer between decks, providing a buildable precedent for an a-b and b-c stack without direct a-c junctions.
  - as cited (unverified): 3D XPoint (unverified)
- **PR092** [active] Commercial 3D NAND flash memory uses a vertical channel pillar surrounded by stacked gate-all-around electrode layers, providing a fabrication precedent for a three-wire triple-point junction where a middle wire wraps around a vertical pillar between top and bottom wires.
  - as cited (unverified): 3D NAND flash (unverified)
- **PR093** [passive] Strukov and Likharev / Williams (PNAS 2009) analyze rotated nanowire crossbars relative to a CMOS grid and stacked multilayer crossbar addressing.
  - as cited (unverified): Strukov & Likharev / Strukov & Williams, PNAS, 2009 (unverified)
- **PR094** [both] A 2007 Hewlett-Packard patent by Wu, Williams, Robinett, and Snider describes a three-layer nanowire crossbar in which each nanowire layer is rotated by about 60 degrees relative to the next and a three-terminal junction (such as a resistive element in series with a transistor gated by the middle wire) sits at the triple intersection of overlaying nanowires, used for memory storage and addressing rather than analog computation.
  - as cited (unverified): Wei Wu, R. Stanley Williams, Warren Robinett, Greg Snider (Hewlett-Packard / HP Labs), filed March 2007, granted 2010, US 7,763,978 / US7763978B2 / US20080237886A1, "Three-dimensional crossbar array systems" (unverified)
- **PR095** [active] A Micron patent by Farrar describes a three-terminal MRAM array in which word, bit, and select lines cross at 60-degree angles to each other for magnetic memory.
  - as cited (unverified): Farrar, Micron, priority 2001, US6714445 (unverified)
- **PR096** [not specific] A Yonsei University patent describes a hexagonal memory array with three stacked conductor layers oriented at 60 degrees to one another.
  - as cited (unverified): Yeo & Jeon, Yonsei University, filed 2018, granted 2021, US 11004903 B2 (unverified)
- **PR097** [active] An international patent application describes a variable-resistance / phase-change memory with a 60-degree three-line lattice array using enclosing transistors, where the third line family serves as transistor word lines for memory rather than computing.
  - as cited (unverified): WO2008124380A2, "Variable resistance memory with lattice array using enclosing transistors" (unverified)
- **PR098** [active] An HP patent by Yang, Strukov, and Wu describes a nanoscale switching device with three stacked nanowire layers and three-terminal cells, where two wire layers are parallel and the third serves as a memory read line.
  - as cited (unverified): Yang, Strukov, Wu (HP), filed 2010, US 9,184,213 / US9184213, "Nanoscale switching device" (unverified)
- **PR099** [passive] A SanDisk patent family describes a three-dimensional hexagonal matrix memory array in which word lines cross bit lines at 60 degrees for denser hexagonal packing of two-terminal memory cells, using only two wire families rather than three.
  - as cited (unverified): Scheuerlein & Petti (SanDisk), filed 2007, USRE46435 / EP2238622A1 / CN101971336A / US 7,746,680 / US7746680B2 / US8107270, "Three-dimensional hexagonal matrix memory array" (unverified)
- **PR100** [not specific] A 1990s LSI Logic patent describes a hexagonal integrated-circuit interconnect architecture using three metal layers routed at 60 degrees to reduce inter-metal capacitance.
  - as cited (unverified): LSI Logic, 1990s, US 6,407,434 / USPTO 6407434, "Hexagonal architecture" (unverified)
- **PR101** [not specific] The Y-architecture from the UCSD VLSI group uses three-direction (0, 60, and 120 degree) on-chip interconnect routing for chip wiring rather than crossbar computation.
  - as cited (unverified): Y-architecture, UCSD VLSI group, early 2000s (unverified)
- **PR102** [not specific] A US patent describes a hexagonal FPGA architecture utilizing tri-directional interconnect routing.
  - as cited (unverified): US5777360 (unverified)
- **PR103** [passive] An HP Labs patent on three-dimensional multilayer circuits states that crossing electrode layers may intersect at any non-zero angle.
  - as cited (unverified): HP Labs, US 8,373,440 / USPTO 8373440, "Three dimensional multilayer circuit" (unverified)
- **PR104** [not specific] A US patent describes crossbar arrays with non-orthogonal electrode crossings.
  - as cited (unverified): USPTO 9785615 (unverified)
- **PR105** [not specific] An international patent application states that two crossbar electrode layers cross at a non-zero angle.
  - as cited (unverified): WO2015016851A1 (unverified)
- **PR106** [passive] A patent by Mouttet describes a crossbar array whose wires cross at 60 degrees while using only two wire families.
  - as cited (unverified): Mouttet, US9965251B2 (unverified)
- **PR107** [passive] A US patent describes a non-orthogonal capacitive crossbar array.
  - as cited (unverified): US8605488 (unverified)
- **PR108** [not specific] An HPE international patent application by Strachan, Williams et al. describes memristor crossbar computing architectures.
  - as cited (unverified): Strachan, Williams et al. (HPE), WO2017026989A1 (unverified)
- **PR109** [passive] A US patent describes inline fuses in programmable crossbar arrays, including non-grid configurations.
  - as cited (unverified): US Patent 8,917,537 / US8917537 (unverified)
- **PR110** [both] A US patent describes resistive memory devices and arrays featuring non-perpendicular wire crossings and a third electrode.
  - as cited (unverified): US10096651, "Resistive memory devices and arrays" (unverified)
- **PR111** [both] A US patent adds a third electrode to a standard memristor crossbar cell.
  - as cited (unverified): USPTO 8891283 (unverified)
- **PR112** [passive] A US patent describes memristor devices having at least one junction.
  - as cited (unverified): USPTO 9466793, "Memristors having at least one junction" (unverified)
- **PR113** [passive] A US patent describes a memristor having a triangular-shaped electrode within a two-line-family crossbar architecture.
  - as cited (unverified): US8431921B2 / US Patent 8,431,921, "Memristor having a triangular shaped electrode" (unverified)
- **PR114** [passive] Lin and Xia (2014) fabricate two-family memristor crossbars using electrodes with a triangular cross-section.
  - as cited (unverified): Lin & Xia, EIPBN, 2014, paper P11-5 (unverified)
- **PR115** [passive] A 2025 Nature Communications paper demonstrates wafer-scale two-family passive crossbars in which "hexagonal" refers to the cross-sectional shape of the electrode lines rather than the wiring topology.
  - as cited (unverified): Nat. Commun., 2025 (unverified)
- **PR116** [not specific] A 2002 paper by Heath and Stoddart mentions hexagonal molecular/nanowire grid structures.
  - as cited (unverified): Heath and Stoddart, 2002 (unverified)
- **PR117** [active] Kasai and Hasegawa implement binary decision diagram (BDD) logic circuits on a hexagonal nanowire network.
  - as cited (unverified): Kasai and Hasegawa (unverified)
- **PR118** [both] A 1993 US patent by Pierzchala and Perkowski describes a programmable analog array with diagonal global lines that sum currents across the array.
  - as cited (unverified): Pierzchala & Perkowski (Portland State), 1993, US 5959871 (unverified)
- **PR119** [active] Kung and Leiserson's hexagonally connected systolic arrays (1978-1982) send three clocked digital data streams through a hexagonal grid at 120 degrees to perform band-matrix multiplication and convolution using the same i+j=k index geometry as the tri-grid, but in discrete-time digital logic rather than static analog Kirchhoff circuits.
  - as cited (unverified): H. T. Kung & Charles Leiserson, 1978–1982 (1978 CMU report), US Patent 4,493,048 / US4493048A (unverified)
- **PR120** [active] A 2026 arXiv paper on MPX uses anti-diagonal accumulation in a digital systolic array architecture.
  - as cited (unverified): MPX, arXiv, 2026 (unverified)
- **PR121** [both] Charge-coupled device (CCD) transversal filters and surface-acoustic-wave (SAW) convolvers from the 1970s and 1980s compute analog convolution and correlation of two live signals using charge shifting or counter-propagating waves.
  - as cited (unverified): Lagnado, 1976; US Patent 4,079,238; US Patent 4,267,580; US Patent 4,347,580 (1970s–1980s) (unverified)
- **PR122** [not specific] Acousto-optic convolvers, time-integrating correlators, and optical triple-product/outer-product processors from the 1980s form outer products of live signals and integrate along diagonals (i+j=k index geometry) to compute weight-free bilinear products, convolutions, and correlations.
  - as cited (unverified): Psaltis, Casasent (1980s SPIE review); US Patent 4,667,300; US Patent 4,758,976 (unverified)
- **PR123** [active] Analog multiplier convolver arrays such as Gabor convolvers perform convolution in analog hardware with the kernel supplied dynamically as voltages.
  - as cited (unverified): Gabor convolver / analog multiplier arrays (unverified)
- **PR124** [not specific] Particle-physics wire chambers, liquid-argon TPC detectors (ICARUS, ArgoNeuT), XYU-GEM detectors, and 3-view fiber/strip detectors orient three sensing planes at 60/120 degrees and use triple coincidences (i+j+k=const) to eliminate ambiguous "ghost hits" in 2D position readout.
  - as cited (unverified): ICARUS; ArgoNeuT; XYU-GEM (arXiv:2303.18105); 3-view fiber detector (arXiv:2601.07633); arXiv:physics/0402039; US Patent 10,159,451 (unverified)
- **PR125** [not specific] The RoentDek Hexanode delay-line detector uses three wire layers oriented at 60 degrees to one another for redundant multi-hit particle position readout.
  - as cited (unverified): Jagutzki et al., RoentDek, US Patent 6,661,013 (unverified)
- **PR126** [passive] A projected-capacitance touchscreen patent uses three sensing electrode axes oriented at 60 degrees to eliminate ghost-touch ambiguities.
  - as cited (unverified): US Patent 9,292,145 (unverified)
- **PR127** [passive] Forrester's coincident-current magnetic core memory threads a third diagonal sense/inhibit wire through an orthogonal X-Y grid of magnetic cores for three-way coincidence selection and readout.
  - as cited (unverified): Forrester's coincident-current magnetic core memory (unverified)
- **PR128** [passive] Poggio and Koch (1985) and Allen's resistive-fuse patent use six-neighbor hexagonal resistive networks for early-vision regularization and smoothing.
  - as cited (unverified): Poggio & Koch, 1985; Allen / Poggio–Koch patent, USPTO 5062000 / US 5,062,000 (unverified)
- **PR129** [passive] Mead and Mahowald's silicon retina uses fixed nearest-neighbor hexagonal/triangular resistive grids to implement a 6-neighbor discretization of the 2D Laplacian with higher rotational isotropy than a 4-neighbor square grid for analog image smoothing and PDE solving.
  - as cited (unverified): Carver Mead, Michelle Mahowald, Feinstein (1988, 1989, Caltech thesis, NIPS 1990 resistive-network paper); Boahen & Bhatt (UCSD) (unverified)
- **PR130** [passive] Kobayashi et al. implement analog Gaussian convolution and smoothing on a hexagonal resistive diffusion network chip.
  - as cited (unverified): Kobayashi et al., Gunma University (0216koba.pdf) (unverified)
- **PR131** [passive] A Springer book chapter and a 2011 arXiv paper analyze exactly solvable hexagonal resistive and memristive networks modeling spatial diffusion in the retinal horizontal-cell layer.
  - as cited (unverified): Springer chapter, DOI: 10.1007/978-3-0348-8619-2_16; 2011 hexagonal memristive retina model, arXiv:1112.0655 (unverified)
- **PR132** [passive] Mid-century resistance-network analyzers (Liebmann, 1940s-1950s) and classical finite-element method (FEM) theory use passive triangular and square resistor meshes—which reproduce the piecewise-linear FEM stiffness matrix—to solve Laplace, Poisson, heat-flow, and aerodynamics PDEs by analog relaxation.
  - as cited (unverified): Liebmann, 1940s–1950s resistance network analyzers; classical resistor-network / Finite Element Method (FEM) equivalence (unverified)
- **PR133** [passive] A US patent describes a field-programmable resistive grid (FPID) for finite-difference Laplacian PDE solving.
  - as cited (unverified): USPTO 6836783 / US 6,836,783 (unverified)
- **PR134** [passive] Zidan et al. (2018) solve partial differential equations using memristor crossbar arrays on orthogonal grids.
  - as cited (unverified): Zidan et al., Nature Electronics, 2018 (unverified)
- **PR135** [passive] A 2019 Scientific Reports paper demonstrates memristive crossbar simulators for integro-differential equations.
  - as cited (unverified): Sci. Rep., 2019, PMC6736973 (unverified)
- **PR136** [passive] A ResearchGate publication studies resistance-network analogues for solving partial differential equations.
  - as cited (unverified): ResearchGate 231046847 (unverified)
- **PR137** [passive] A ResearchGate publication studies memristor-based partial differential equation solvers.
  - as cited (unverified): ResearchGate 392115807 (unverified)
- **PR138** [passive] An NSF-funded project investigates memristor networks for solving Laplace, Poisson, and Navier-Stokes partial differential equations.
  - as cited (unverified): NSF 10522054 (unverified)
- **PR139** [passive] A 2020 arXiv paper demonstrates a metatronic/photonic PDE solver implemented on a Manhattan mesh-grid.
  - as cited (unverified): arXiv:2007.05380 (unverified)
- **PR140** [passive] Standard circuit-theory Kron reduction shows that eliminating floating internal nodes of a linear resistive network yields the Schur complement of its Laplacian (G_ac + G_ab D_b^-1 G_bc).
  - as cited (unverified): Dörfler & Bullo textbook; arXiv:1712.10263, "the flow equations of resistive networks" (unverified)
- **PR141** [passive] A 2024 arXiv paper extends Kron reduction analysis to nonlinear resistive networks with floating internal nodes.
  - as cited (unverified): arXiv:2403.00400, "Kron reduction of nonlinear networks" (unverified)
- **PR142** [passive] Das and Yang (2017) analyze the resistance-distance of complete multipartite graphs such as K_{N,N,N} resistor networks as pure graph theory rather than as a computing architecture.
  - as cited (unverified): Das & Yang, 2017 (unverified)
- **PR143** [passive] A 2011 arXiv paper studies Green's functions and effective resistances of uniform triangular, honeycomb, and kagome resistor tilings as mathematical physics problems rather than computing devices.
  - as cited (unverified): arXiv:1102.4537, "Uniform tiling with electrical resistors" (unverified)
- **PR144** [passive] A 2020 arXiv paper analyzes passive triangular resistor lattices in network theory without framing them as a computing fabric.
  - as cited (unverified): arXiv:2007.10796 (unverified)
- **PR145** [passive] Caravelli et al. and related experimental works study permalloy nanowire and phase-change kagome/honeycomb networks exhibiting memristive hysteresis and artificial-spin-ice physics.
  - as cited (unverified): Caravelli et al., arXiv:1908.08073; arXiv:2201.11200; artificial-spin-ice phase-change kagome memristors (unverified)
- **PR146** [passive] A 2022 arXiv paper analyzes the triangular coupling of three quantum memristors.
  - as cited (unverified): arXiv:2201.10309 (unverified)
- **PR147** [passive] Circular planar resistor network theory and the discrete Calderon / Electrical Impedance Tomography (EIT) problem (Curtis-Ingerman-Morrow, Colin de Verdiere, Lam-Pylyavskyy) characterize which boundary Dirichlet-to-Neumann response matrices Lambda are realizable via circular minor sign conditions and prove unique recoverability of interior conductances for critical circular planar networks.
  - as cited (unverified): Curtis–Ingerman–Morrow; Colin de Verdière (1990s); Johnson; Lam–Pylyavskyy; UW REU physical test; Calderón problem / Electrical Impedance Tomography (EIT) (unverified)
- **PR148** [both] Sun, Ielmini et al. (2019-2022) use bipartite resistive crosspoint arrays with active op-amp feedback loops to invert matrices, solve linear systems Ax=b, and perform regression in one step, whereas a floating-layer tri-grid produces a Laplacian Schur-complement inverse passively.
  - as cited (unverified): Sun et al. (Sun & Ielmini group), PNAS, 2019, PMID 30782810, PMC6410822, "Solving matrix equations in one step with cross-point resistive arrays"; Sun et al., PMC6994204, "One-step regression and classification with cross-point resistive memory arrays"; Sun & Ielmini, 2022, arXiv:2205.05853, "Analog matrix computing" tutorial (unverified)
- **PR149** [both] A 2024 arXiv paper on memristive linear algebra reviews closed-loop crossbars with op-amp feedback for solving Ax=b and sequential MVM cascading for matrix-matrix products.
  - as cited (unverified): arXiv:2407.20539 / arXiv:2407.20539v1, "Memristive Linear Algebra" (unverified)
- **PR150** [both] A 2024 arXiv paper demonstrates one-step analog matrix inversion using operational-amplifier feedback loops around a crossbar array.
  - as cited (unverified): arXiv:2401.10042 (unverified)
- **PR151** [both] A 2025 arXiv paper presents O(1) feedback-based resistive solvers for symmetric positive-definite (SPD) linear systems.
  - as cited (unverified): arXiv:2508.04609 / arXiv:2508.04609v1 / arXiv:2508.04609v2 (unverified)
- **PR152** [passive] Physical / coupled learning experiments in adaptive resistor networks (Stern, Murugan, Liu; Dillavou, Stern, Liu, and Durian, 2022) train resistor-mesh conductances without a processor via local rules comparing free and clamped boundary states.
  - as cited (unverified): Stern, Murugan, Liu; Dillavou, Stern, Liu & Durian, 2022 (unverified)
- **PR153** [both] Kendall et al. (2020) and Scellier (2024) show that nonlinear resistive networks with floating hidden nodes and symmetric weights can be trained end-to-end by physical relaxation using Equilibrium Propagation.
  - as cited (unverified): Kendall et al., 2020, arXiv:2006.01981 / arXiv:2006.01981v1, "Training End-to-End Analog Neural Networks with Equilibrium Propagation"; Scellier, 2024 (unverified)
- **PR154** [passive] Kim et al. (2018) demonstrate a multilayer perceptron (MLP) implemented on passive memristor crossbar arrays.
  - as cited (unverified): Kim et al., 2018, PMC5998062 (unverified)
- **PR155** [passive] A 2021 Science Advances paper demonstrates multilayer passive memristive crossbar arrays.
  - as cited (unverified): Sci. Adv., 2021 (unverified)
- **PR156** [passive] A 2026 arXiv paper studies deep resistive networks for analog computation and learning.
  - as cited (unverified): arXiv:2609.07356, "Deep resistive networks" (unverified)
- **PR157** [both] Memristor Hopfield networks, coupled-oscillator Ising machines, Restricted Boltzmann Machines (RBMs), and Bidirectional Associative Memories (BAMs) use resistive coupling graphs where the tri-grid's triangles introduce native geometric frustration (for spin glasses, max-3-cut, and 3-coloring) and its symmetric zero-diagonal tripartite block structure natively embeds three-layer associative/Boltzmann models.
  - as cited (unverified): arXiv:1903.11194; Ising, Hopfield, Boltzmann, and Bidirectional Associative Memory (BAM) literature (unverified)
- **PR158** [both] Hizzani et al. (2023) demonstrate memristor-based hardware and algorithms for a higher-order Hopfield optimization solver with three-body interactions outperforming quadratic Ising machines.
  - as cited (unverified): Hizzani et al., arXiv:2311.01171, "Memristor-based hardware and algorithms for higher-order Hopfield optimization solver outperforming quadratic Ising machines" (unverified)
- **PR159** [both] A 2025 arXiv paper analyzes methods for incorporating higher-order multi-spin interactions into analog Ising machines.
  - as cited (unverified): arXiv:2507.23621, "How to Incorporate Higher-order Interactions in Analog Ising Machines" (unverified)
- **PR160** [active] An opto-electronic coherent Ising machine (CIM) study tests frustrated triangular-lattice Ising problems by mapping the triangular lattice in software rather than hardware wiring.
  - as cited (unverified): Opto-electronic CIM tested on triangular lattice Ising problems (unverified)
- **PR161** [passive] Milano et al. (2022) demonstrate reservoir computing using random self-organized memristive nanowire networks.
  - as cited (unverified): Milano et al., Nature Materials, 2022 (unverified)
- **PR162** [passive] A 2020 arXiv paper studies Ag-nanowire memristive networks for neuromorphic and reservoir computing.
  - as cited (unverified): arXiv:2011.11336 (unverified)
- **PR163** [passive] Mallinson et al. (2023) show that regular symmetric lattices underperform disordered nanowire networks in reservoir computing.
  - as cited (unverified): Mallinson et al., Nanoscale, 2023 (unverified)
- **PR164** [passive] A 2026 iScience paper implements reservoir computing on memristor crossbars generating outer-product monomials.
  - as cited (unverified): iScience, 2026, PII S2589004226000179 (unverified)
- **PR165** [passive] A 2024 Nature Communications paper demonstrates a 3-layer WOx memristive array for reservoir computing.
  - as cited (unverified): Nat. Commun., 2024 (unverified)
- **PR166** [passive] A March 2026 University of Michigan report demonstrates a three-layer material-stack Bi2Se3 memristor array for fully analog reservoir computing on a perpendicular two-family lattice.
  - as cited (unverified): University of Michigan, March 2026, news.engin.umich.edu/2026/03/memristor-demonstrates-use-in-fully-analog-hardware-based-neural-network/ (unverified)
- **PR167** [not specific] XCRYPT (2023) accelerates polynomial multiplication for post-quantum lattice cryptography on memristor crossbars.
  - as cited (unverified): XCRYPT, arXiv:2302.00095 (unverified)
- **PR168** [not specific] A 2023 arXiv paper performs polynomial modular multiplication for cryptography on memristor crossbar arrays.
  - as cited (unverified): arXiv:2307.14557 (unverified)
- **PR169** [not specific] A 2026 arXiv paper computes analog polynomial multiplication via a discrete Fourier transform (DFT) crossbar pipeline.
  - as cited (unverified): arXiv:2606.16394 (unverified)
- **PR170** [not specific] A 2026 arXiv paper studies in-memory discrete Fourier transform (DFT) implementations on conventional two-layer crossbars.
  - as cited (unverified): arXiv:2609.21537 (unverified)
- **PR171** [passive] James and Chua (2021) study super-resolution memristor crossbar arrays with multiple devices per crosspoint in a standard two-family grid, using triangle counting combinatorially for conductance levels rather than a triangular wire geometry.
  - as cited (unverified): James & Chua, 2021, arXiv:2105.04614 / arXiv:2105.04614v1, "Super-resolution memristor crossbar arrays" / "Analog Neural Computing with Super-resolution Memristor Crossbars" (unverified)
- **PR172** [passive] A 2025 monograph by James covers 3D memristor crossbars and star memristor node configurations.
  - as cited (unverified): James, 2025, "Reliable Analog In-Memory Computing with Crossbars" (unverified)
- **PR173** [both] A 2010 arXiv paper develops transfer-matrix circuit analyses for conventional two-family memristive crossbars with operational amplifiers.
  - as cited (unverified): arXiv:1004.0041, "Memristive Transfer Matrices" (unverified)
- **PR174** [not specific] A 2016 arXiv paper studies high-precision matrix computation schemes on standard two-family rectangular crossbar arrays.
  - as cited (unverified): arXiv:1611.03264 (unverified)
- **PR175** [both] A 2016 arXiv paper and related US patent describe a Field-Programmable Crossbar Array (FPCA) that cascades multi-step computations by writing intermediate results back across steps.
  - as cited (unverified): arXiv:1612.02913, "Field-Programmable Crossbar Array (FPCA) for Reconfigurable Computing"; US Patent 10,346,347 / US10346347 (unverified)
- **PR176** [both] A 2013 arXiv paper describes hybrid CMOS/memristor two-family crossbar architectures and tilings.
  - as cited (unverified): arXiv:1302.6515 (unverified)
- **PR177** [not specific] A 2020 arXiv paper models and emulates non-idealities in conventional two-family memristive crossbar arrays for in-memory computing.
  - as cited (unverified): arXiv:2004.03073, "Accurate Emulation of Memristive Crossbar Arrays for In-Memory Computing" (unverified)
- **PR178** [not specific] A 2021 arXiv paper performs continuous-time matrix-matrix multiplication on crossbars using frequency-encoded signals.
  - as cited (unverified): arXiv:2109.07976 (unverified)
- **PR179** [passive] A 2021 arXiv paper uses differential device pairs and offset columns in standard crossbars to represent signed weights.
  - as cited (unverified): arXiv:2109.01262 (unverified)
- **PR180** [not specific] A 2025 arXiv paper implements low-rank approximate matrix computations with memristor crossbars.
  - as cited (unverified): arXiv:2510.04402v1, "Low-Rank-Based Approximate Computation with Memristors" (unverified)
- **PR181** [not specific] A 2026 arXiv paper performs multibit neural inference using an N-ary crossbar architecture.
  - as cited (unverified): arXiv:2604.26979, "Multibit neural inference in an N-ary crossbar architecture" (unverified)
- **PR182** [not specific] Woods et al. map higher-rank tensor contractions onto standard rectangular row-and-column memristive crossbars.
  - as cited (unverified): Woods et al., ResearchGate 363249071, "Memristive crossbars as hardware accelerators: modelling, design and new uses" (unverified)
- **PR183** [both] Works on in-memory computing transformer attention accelerators (including passive-crossbar attention, X-Former, and gain-cell attention) highlight the bottleneck of computing dynamic data-times-data attention products without rewriting two-terminal crossbars.
  - as cited (unverified): JCU passive-crossbar attention, arXiv:2410.15977 / arXiv:2410.15977v1; Sci. Rep., 2024; X-Former; analog in-memory attention with gain cells (arXiv) (unverified)
- **PR184** [not specific] Manouras et al. (2022) study crossbar-based in-memory computing architectures.
  - as cited (unverified): Manouras et al., 2022 (unverified)
- **PR185** [not specific] A 2021 arXiv survey reviews the prospects for analog circuits in deep neural networks.
  - as cited (unverified): arXiv:2106.12444, "Prospects for Analog Circuits in Deep Networks" (unverified)
- **PR186** [not specific] A 2022 arXiv review surveys memristive, spintronic, and 2D-materials-based devices for neuromorphic and in-memory computing.
  - as cited (unverified): arXiv:2203.06147, "Memristive, Spintronic, and 2D-Materials-Based Devices" review (unverified)
- **PR187** [not specific] A 2024 Nature Reviews Electrical Engineering article reviews memristive crossbar hardware accelerators for in-memory computing.
  - as cited (unverified): Nature Reviews Electrical Engineering, 2024, DOI: 10.1038/s44287-024-00037-6 (unverified)
- **PR188** [not specific] A 2024 neuromorphic computing roadmap discusses in-memory computing architectures, including a matrix-matrix-vector scheme using conductance compensation on standard crossbars.
  - as cited (unverified): arXiv:2407.02353, Neuromorphic computing roadmap, 2024 (unverified)
- **PR189** [not specific] A 2026 review surveys modern analog and hybrid analog-digital computing architectures.
  - as cited (unverified): arXiv:2611.00446 / Nature, 2026 analog-computing review (unverified)
- **PR190** [passive] Two US patents describe summing two dot products within a single crossbar array.
  - as cited (unverified): US10181349; US10319441 (unverified)
- **PR191** [passive] A US patent uses sneak-path currents in passive crossbar arrays to compute Boolean formulas.
  - as cited (unverified): US Patent 9,319,047 / US9319047, "Computation of boolean formulas using sneak paths in crossbar computing" (unverified)
- **PR192** [not specific] A US patent encodes neural network weights as signal phases in the time domain rather than spatial geometry.
  - as cited (unverified): US Patent 7,401,058 / US7401058 (unverified)
- **PR193** [not specific] A US patent performs complex-valued vector-matrix multiplication on crossbars using offset lines.
  - as cited (unverified): US Patent 10,878,317 / US10878317 (unverified)
- **PR194** [not specific] An IBM patent performs complex multiply-accumulate (MACC) operations on crossbars by splitting real and imaginary components across temporal phases and device pairs.
  - as cited (unverified): IBM, US Patent 12,003,240 / US12003240 (unverified)
- **PR195** [passive] A US patent describes a two-layer memristor crossbar dot-product engine.
  - as cited (unverified): US Patent 10,008,264 / US10008264 (unverified)
- **PR196** [both] Two US patents describe conventional two-direction dot-product crossbar analog co-processors and three-terminal selector sneak-path mitigation.
  - as cited (unverified): US Patent 10,216,703 B2 / US10216703 ("Analog co-processor"); US10867239 (unverified)
- **PR197** [passive] A US patent describes a floating-memristor network architecture.
  - as cited (unverified): US Patent 10,083,974 / US10083974 (unverified)
- **PR198** [not specific] A US patent performs matrix-matrix multiplication in a conventional crossbar array via block partitioning.
  - as cited (unverified): US Patent 11,132,423 / US11132423, "Performing matrix multiplication in a crossbar array" (unverified)
- **PR199** [not specific] A 2026 Nature Communications paper demonstrates a memristor-MTJ (magnetic tunnel junction) hybrid device/array.
  - as cited (unverified): Nature Comms, 2026, memristor–MTJ hybrid (unverified)
- **PR200** [passive] Research on hexagonal boron nitride (h-BN) resistive switching materials and tri-valued memristors investigates novel switching media and multi-state devices.
  - as cited (unverified): ASU repository, h-BN as a switching material; tri-valued memristors (unverified)
- **PR201** [not specific] A 2026 arXiv paper uses photonic coherent detection for complex-valued analog computing.
  - as cited (unverified): arXiv:2605.14690, Photonic coherent detection (unverified)
- **PR202** [not specific] The mathematical theory of 3-nets, Blaschke's hexagonal 3-webs (1920s-1930s), Latin squares, quasigroups, hexagonal nomograms, and hex-grid cube coordinates (q+r+s=0) classifies planar triple-incidence structures where three line families meet in triple points corresponding to group addition tables.
  - as cited (unverified): Blaschke's hexagonal 3-web (1920s–1930s); 3-nets / Latin squares / hexagonal nomograms, arXiv:1104.4439; cube coordinates for hex grids (unverified)
- **PR203** [not specific] Classical lattice (gelosia) multiplication and digital array multipliers form all pairwise products x_i y_j on a 2D grid and sum along diagonals to produce convolution/product digits.
  - as cited (unverified): Lattice (gelosia) multiplication; classic array multiplier (unverified)
- **PR204** [active] Holographic Reduced Representations (HRR) and Vector Symbolic Architectures (Plate; Serb et al.) use O(n^2) circular convolution as a binding operation and circular correlation as an unbinding operation, which a periodic multiplicative tri-grid can execute in parallel by reading out different wire families.
  - as cited (unverified): Plate's Holographic Reduced Representations (HRR) / Vector Symbolic Architectures; Serb et al., eprints.soton.ac.uk/427468/1/HRRs_v27.pdf (unverified)
- **PR205** [both] Equivariant neural networks (group convolution), long-convolution/Toeplitz neural networks, Transformer relative-position biases, gated multiplicative interaction models, and Monarch/butterfly structured matrices use shift-invariant (i-j) indexing, three-way multiplicative gating, or sparse-plus-low-rank matrix structures analogous to the tri-grid's operators.
  - as cited (unverified): Equivariant neural networks; long-convolution and Toeplitz-style neural networks; Transformer relative-position biases; gated multiplicative interaction models; Monarch / butterfly low-rank structured matrices (unverified)
- **PR206** [active] Translinear circuits, analog log-domain multipliers, and quarter-square multipliers use exponential transistor/diode I-V laws (turning voltage sums into current products) or square-law devices with ((x+y)^2 - (x-y)^2)/4 = xy to implement analog multiplication at junctions.
  - as cited (unverified): Translinear circuits; analog log-domain multipliers; quarter-square analog multiplier (unverified)
- **PR207** [both] The hexagonal Radon transform, discrete tomography on hexagonal lattices, Algorithm-Based Fault Tolerance (ABFT), and RAID-6 / EVENODD diagonal-parity storage codes use line sums along three angles (0, 60, and 120 degrees) or diagonal parity checksums to reconstruct 2D patterns or detect faulty devices.
  - as cited (unverified): Radon transform; discrete tomography on hexagonal lattices; Algorithm-Based Fault Tolerance (ABFT); RAID-6 and EVENODD storage codes (unverified)
- **PR208** [passive] Transformation optics programs synthetic anisotropic Riemannian metrics for diffusion or wave propagation on curved geometries, which a triangular resistive mesh can discretize via three independent directional conductances per triangle.
  - as cited (unverified): Transformation optics (unverified)
- **PR209** [active] The Jeffress model of sound localization (1948) routes signals from the two ears along opposing axonal delay lines to coincidence detectors indexed by relative delay, matching the diagonal coincidence geometry of the tri-grid.
  - as cited (unverified): Jeffress model of sound localization, 1948 (unverified)
- **PR210** [passive] Divisive normalization in neuroscience (Carandini & Heeger) divides neural responses by a pooled activity sum, matching the conductance-normalized denominator in the floating-layer tri-grid's effective coupling.
  - as cited (unverified): Carandini & Heeger, divisive normalization in neuroscience (unverified)
- **PR211** [active] Three-factor (dopamine-gated) synaptic plasticity rules in neuroscience update synaptic weights according to the three-way product of presynaptic activity, postsynaptic activity, and a neuromodulatory signal, matching a three-way coincidence update at a tri-grid node.
  - as cited (unverified): Three-factor (dopamine-gated) synaptic plasticity rules (unverified)
- **PR212** [passive] Shifting one wire family of the three-direction grid by half a pitch produces a kagome lattice layout in which every triple intersection splits into a small triangle of three separate pairwise two-wire crossings, yielding 3N^2 independent two-terminal crosspoints while eliminating the triple points needed for three-terminal multiplication.
  - as cited (unverified): Kagome lattice layout / arrangement (unverified)

## benefits: 91 unique points

*claimed capabilities or advantages of the tri-grid; from 1553 statements (Study 2: 405, first collection: 1148)*

- **BE001** [both] The 60-degree triangular lattice geometry enforces a linear index constraint (k = i ± j + const or i + j + k = const) at every triple intersection, physically wiring the third line family along the diagonals or anti-diagonals of the matrix formed by the other two families and providing native Toeplitz, Hankel, Cauchy-product, and relative-position indexing in hardware.
- **BE002** [both] The planar tri-grid acts as a 2D diagonal slice (i + j + k = const) of a 3D rank-3 tensor array, capturing the O(N^2) entries required for convolution and cross-correlation using three planar metal layers instead of N^3 devices.
- **BE003** [both] Unlike orthogonal 3D stacked crossbars where layers 1 and 3 run parallel and never intersect (forming an open A–B–C chain), orienting three wire families at 60 degrees allows all three pairs of families to cross mutually, closing the coupling graph into a cyclic triangle (A–B–C–A).
- **BE004** [both] The hexagonal triple-coverage region of the grid naturally restricts couplings to a banded matrix (|i − j| <= m), automatically providing the exact support and boundary zero-padding for 'same'-mode (or 'valid'-mode) 1D convolution.
- **BE005** [both] Extending the grid boundary to a rhombus or parallelogram that includes all N^2 intersections of two families crossed by 2N − 1 lines of the third family computes the full (2N − 1)-tap linear convolution, equivalent to complete polynomial or big-integer multiplication.
- **BE006** [both] Wrapping the third wire family cyclically around the array edges (cylindrical or toroidal routing so k = (i ± j) mod N) turns all N^2 intersections into triple points and makes the incidence pattern a Latin square (the addition table of the cyclic group Z_N), computing exact circular convolution and correlation without an FFT.
- **BE007** [active] In a toroidally wrapped tri-grid, reading one wire family performs circular convolution (the binding operation in holographic reduced representations and hyperdimensional vector-symbolic architectures) while reading a second wire family performs circular correlation (the unbinding operation) on the same physical array.
- **BE008** [both] Routing the third wire family in non-straight patterns corresponding to general Latin squares (3-nets) or alternative line slopes (such as k = i + 2j) generalizes the array to compute group convolutions over arbitrary (including non-commutative) finite groups or other structured index algebras.
- **BE009** [both] Choosing the pitch or subset of the third wire family so that it intersects every s-th diagonal of the other two families implements strided convolution (such as stride-2 convolution) natively in the wiring.
- **BE010** [both] Because the tri-grid is topologically equivalent to a standard orthogonal crossbar with a third bus running along the diagonals (i − j = const), it can be fabricated using conventional Manhattan lithography with diagonal or staircase routing in a third metal layer rather than requiring 60-degree lithography.
- **BE011** [passive] Driving one wire family while holding the other two families at virtual ground computes two distinct matrix-vector products simultaneously from a single input broadcast and one set of input DACs (for example, multi-head query/key projections or a standard MVM alongside a diagonal/convolutional projection), while the virtual ground prevents current flow through the third conductance bank.
- **BE012** [passive] Driving two wire families simultaneously with different input vectors and reading the third family at virtual ground computes a fused dual matrix-vector multiply-accumulate (I_b = A x + B z) in a single analog step via Kirchhoff's current law, eliminating extra summing amplifiers or a second array pass for residual connections, recurrent updates (W x + U h), or state-space/Kalman updates (A x + B u).
- **BE013** [passive] Because one pairwise coupling matrix can store an unstructured dense weight matrix while the second coupling matrix sharing the same output wires has geometric Toeplitz/anti-diagonal support, driving two families and reading the third fuses a dense linear layer and a convolutional layer in a single readout.
- **BE014** [passive] In the fused two-input MVM mode, pinning the second driven wire family to a fixed reference voltage while driving the input vector on the first family computes a complete affine layer (y = W x + b) in one analog step, with the bias vector stored in the second conductance bank.
- **BE015** [passive] In the fused two-input MVM mode, driving one family with x and the second family with b (with appropriate sign) computes the linear residual r = b − A x in one analog pass for iterative linear solvers such as Jacobi, conjugate gradient, or gradient descent.
- **BE016** [passive] Driving two input wire families with real and imaginary components respectively in the fused MVM mode computes complex-valued matrix-vector multiplication in a single analog step.
- **BE017** [passive] Driving one wire family with +V_a and a second family with −V_a while reading the third family at virtual ground computes I_b = (G_ab^T − G_cb^T) V_a, realizing signed weights on a single set of output wires without differential column pairs or external subtraction circuitry.
- **BE018** [passive] Driving one wire family with V_a and taking the difference between the currents read simultaneously on the other two grounded families (I_b − I_c = (G_ab^T − G_ac^T) V_a) produces signed weights from a single unipolar input drive.
- **BE019** [both] By three-fold topological symmetry, any wire family can be assigned as input, output, or hidden/control port purely by changing boundary drivers, allowing one physical array to store three matrices (G_ab, G_bc, G_ca) and execute six directional linear maps (the three matrices and their transposes for backpropagation) or iterate a 3-cycle recurrent loop (a -> b -> c -> a) without rewiring.
- **BE020** [passive] The cyclic three-port symmetry of the stored matrices (a <-> b <-> c) provides a hardware substrate for three-way multidirectional associative memory (generalized BAM), where driving any two modalities recalls the third.
- **BE021** [passive] When conductances are programmed to be uniform along each diagonal wire, a single-family drive computes a 1D convolution (I = h * x) with weight sharing enforced by the wiring geometry; pulsing each wire of the third family broadcasts a kernel tap update across its entire diagonal in O(N) write steps instead of O(N^2) individual cell writes, eliminating replication mismatch and independent drift across copies.
- **BE022** [both] During convolutional neural network training, the diagonal wire family naturally sums the backpropagated weight gradients across all spatial positions sharing the same kernel tap directly in the metal wire.
- **BE023** [passive] With three memristors per triple junction (in either a Delta triangle or a star/Y configuration), all three pairwise conductance matrices (G_ab, G_bc, G_ca) are independently programmable across the triangular support via an invertible closed-form mapping.
- **BE024** [passive] When every wire family is either actively driven by a low-impedance voltage source or clamped at virtual ground, all terminal potentials at every junction are pinned and individual nodes decouple completely, eliminating multi-hop sneak-path errors during linear readouts.
- **BE025** [passive] Driving one wire family, sensing a second family at virtual ground, and leaving the third family electrically floating causes the floating wires to settle by KCL to conductance-weighted averages, yielding the Schur-complement transfer I_b = (G_ab^T + G_bc D_c^-1 G_ac^T) V_a; this evaluates a two-layer linear network (matrix-matrix product) plus a direct skip connection in one passive RC settling time without intermediate ADCs, DACs, or op-amp buffers.
- **BE026** [passive] In the floating-family mode, the diagonal degree matrix inverse D_c^-1 provides built-in divisive normalization from the passive voltage divider on each floating wire, implementing Nadaraya–Watson kernel regression or linear-attention-style normalized pooling while partially canceling global conductance drift.
- **BE027** [passive] Adding one programmable shunt/ballast conductance to ground on each floating wire to equalize all row sums of D_c to a constant g_tot (and disabling the direct skip bank) converts the floating-layer transfer into an exact scaled matrix–matrix product (1/g_tot) B C V_a in a single passive step.
- **BE028** [passive] Because the factor D_c^-1 G_ca in the floating-layer mode is a row-normalized stochastic transition operator, the passive network natively computes two-step Markov chain transitions, random-walk propagation, and graph diffusion.
- **BE029** [passive] With r floating wires in the intermediate family, the two-hop product term G_bc D_c^-1 G_ac^T has rank at most r (contributing one rank-1 outer-product update per floating diagonal wire), physically instantiating a low-rank matrix factorization (W = U V^T or LoRA-style adapter) from 2Nr devices where the number of floating wires acts as a hardware rank knob.
- **BE030** [passive] Leaving one wire family floating (or coupling through the mesh interior) creates indirect two-hop paths that make the effective N x N transfer matrix between the other two families 100% dense, filling in the corner entries that have no direct triple-junction connection.
- **BE031** [passive] When the floating wire family has uniform conductances, the lateral coupling along diagonals produces a banded, approximately Toeplitz triangular-kernel smoothing and spatial diffusion operator analogous to Carver Mead's hexagonal silicon retina.
- **BE032** [both] Because the floating hidden layer consists of accessible metal lines rather than buried internal nodes, attaching simple nonlinear components (such as diodes, clamps, threshold switches, or transistors) to each floating wire turns the array into a two-layer nonlinear neural network with a skip connection inside a single tile.
- **BE033** [both] When junctions connected to a floating wire have exponential current-voltage characteristics (such as diodes or subthreshold transistors), the floating wire potential settles to V_c ≈ V_T log(sum_i exp(x_i / V_T)), computing log-sum-exp (soft max-pooling) passively between a convolutional input stage and a linear readout stage in one array.
- **BE034** [both] Placing diode-like rectifying elements at the three-way junctions causes the node or floating wire potential to follow the maximum (or minimum) of the meeting line voltages, implementing tropical (max-plus or min-plus) algebra and morphological image dilation in hardware.
- **BE035** [passive] By passive network reciprocity in the floating-layer mode, swapping the driven and sensed wire families while keeping the third family floating immediately computes the exact transpose of the entire two-layer normalized matrix product for backpropagation.
- **BE036** [passive] Switching the electrical termination of the third wire family between virtual ground, floating, and driven alters the effective a-to-b transfer operator (for example, switching between G_ab and the Schur complement G_ab + G_bc D_c^-1 G_ca) at electronic speed with zero memristor write operations.
- **BE037** [passive] Driving two wire families (a and c) while reading the open-circuit floating voltages on the third family (b) directly yields V_b = D_b^-1 (G_ab^T V_a + G_cb V_c), computing a self-normalizing weighted average of two inputs (or a Nadaraya–Watson attention readout on a combined with a Bayesian prior on c).
- **BE038** [passive] Grounding or driving one wire family while leaving both of the other two families floating (with current injection) causes the network to sum the infinite series of reflections between the two floating families, passively computing the matrix inverse (I − P_bc P_cb)^-1 or solving the grounded Laplacian system M V = J in one settling time without op-amp feedback loops (whereas floating both layers of a 2-layer crossbar is singular).
- **BE039** [passive] Because floating a wire family computes the Schur complement of the conductance/precision matrix (marginalizing those variables) and grounding a family conditions those variables to zero, the tri-grid acts as a runtime-reconfigurable Gaussian Markov Random Field (GMRF) inference engine.
- **BE040** [passive] In a star (Y) junction where three memristors (g_a, g_b, g_c) meet at a floating internal midpoint, the effective a-to-b conductance is g_a g_b / (g_a + g_b + g_c); increasing g_c (with line c grounded) shunts current away and divisively attenuates the a-to-b coupling without reprogramming g_a or g_b, providing a per-synapse hardware knob for shunting inhibition, multiplicative gating, pruning, or dropout.
- **BE041** [passive] Because a star (Y) node's effective coupling is g_a g_b / (g_a + g_b + g_c) (approaching g_a g_b / g_c when g_c >> g_a, g_b), the junction natively computes normalized products and ratios of memristor-encoded conductances.
- **BE042** [passive] In a star (Y) junction, the three pairwise effective conductances (w_ab, w_bc, w_ac) share the common denominator g_a + g_b + g_c, providing a built-in multiplicative weight-tying prior across the three directional maps.
- **BE043** [passive] A star (Y) junction acts as a programmable current splitter that divides incoming current from one wire between the other two wires in the ratio g_b : g_c, or functions as an analog voltage blender whose internal node settles to a conductance-ratio weighted combination of the three line voltages.
- **BE044** [passive] If the branches of a star (Y) junction have exponential current-voltage characteristics and inputs are applied as log-encoded voltages, the internal floating node sums the voltages and the exponential response converts that sum into a multiplicative product of the inputs.
- **BE045** [passive] Using nonlinear or rectifying passive star junctions (or square-law memristors) with frequency mixing, sign-flipping extraction, or a differential quarter-square drive ((x + y)^2 − (x − y)^2 = 4xy) extracts the exact cross-correlation or convolution of two live input vectors from a two-terminal passive array.
- **BE046** [active] Placing a three-terminal multiplying or gated device (such as a memtransistor, FeFET, ECRAM, or triode-region FET) at each triple intersection makes the node current proportional to w_ij V_a[i] V_b[j]; combined with the diagonal index constraint k = i ± j, the third wire family collects the exact discrete convolution (polynomial multiplication) or cross-correlation of two live input voltage vectors in a single analog step without storing either operand in memory.
- **BE047** [active] When the diagonal wire family gates the channel between the other two families, a convolution kernel supplied as voltages on the gate lines dynamically configures a banded Toeplitz operator that can be updated every clock cycle at electronic speed (nanoseconds) with zero memristor write energy or endurance wear.
- **BE048** [active] With programmable non-uniform weights W_ij and a live voltage vector z applied to the diagonal gate lines, the effective a-to-b operator is the element-wise product W ∘ Toeplitz(z), implementing a position-dependent (locally connected) convolution or applying a live diagonal-structured mask on top of a stored dense matrix.
- **BE049** [active] Because the diagonal gate lines directly index relative position (i − j), driving the gate lines for i − j < 0 to cutoff implements an upper-triangular causal attention mask in hardware, while applying a voltage profile across the gate lines injects a relative-position bias or decay (such as ALiBi or T5 bias).
- **BE050** [active] By multiplying two live runtime voltage vectors weighted by a stored third-order tensor slice (I_k = sum T_ijk x_i z_j), the active tri-grid natively computes input-times-input bilinear operations including transformer attention scores (Q K^T), fast weights, adaptive matched filtering, and time-delay or stereo-disparity estimation.
- **BE051** [active] In an active tri-grid where junction (i, j) passes current w_ij x_i y_j between wire b_j and diagonal wire c_k, reading both b and c simultaneously yields the diagonal-summed cross-correlation on c and the row-summed element-wise gated matrix-vector product y ⊙ (W^T x) (a Gated Linear Unit / GLU primitive) on b.
- **BE052** [active] Driving the same live input vector x onto both input wire families of an active tri-grid computes the full lag-resolved autocorrelation vector on the third family in one shot (yielding the power spectrum via the Wiener–Khinchin theorem) and, when summed across the output wires, evaluates the quadratic form x^T W x (or bilinear form x^T W y for distinct inputs).
- **BE053** [active] Driving three signals across the three wire families with index locking i + j = k matches the triad selection rule of three-wave mixing, enabling in-memory accumulation of triple-correlation / bispectrum-slice statistics or evaluation of quadratic nonlinearities in Fourier space in one analog step.
- **BE054** [active] Because a symmetric three-terminal junction defines a trilinear form T = sum w_ij x_i y_j z_k, driving any two wire families and reading the third computes the partial derivative of T with respect to the readout family; rotating which family is read out executes the forward convolution, the transposed-convolution input gradient, and the cross-correlation kernel gradient on a single array without weight copying or rewiring.
- **BE055** [both] Placing the tri-grid convolution array inside an analog feedback loop (driving family a with x, sensing family c, and servoing family b until I_c matches target y) performs one-shot analog deconvolution, Toeplitz system inversion, or polynomial division in a single settling time.
- **BE056** [active] Encoding one input vector as voltage amplitudes on the a-lines and the second input vector as pulse durations on the diagonal b-lines (gating standard 1T1R cells) while integrating charge Q = sum G_ij V_i t_j on the c-lines computes exact two-live-signal correlation or convolution using conventional 1T1R cell physics.
- **BE057** [active] When the stored weight in a FeFET or memtransistor cell is a threshold voltage shift theta_ij such that I ∝ (x_i − theta_ij) y_j, the array computes the live cross-correlation of x and y minus a stored matrix-vector product applied to y.
- **BE058** [active] Driving one-hot inputs on two wire families in an active tri-grid produces current on a single wire of the third family at the sum or difference index (k = i ± j), functioning as a hardware integer addition/subtraction lookup table, while a one-hot gate vector acts as a programmable barrel shifter.
- **BE059** [active] In the active three-terminal regime, the gate terminal draws negligible steady-state current and off-state channels isolate unselected paths, largely eliminating sneak-path currents on both the gate family and the source-drain array.
- **BE060** [active] Stepping the third input vector over time or stacking N index-shifted tri-grid planes extends the 2D convolutional slice to evaluate a full N^3 rank-3 tensor contraction (Enabling general bilinear forms such as quaternion multiplication, the matrix-multiplication tensor, and Tucker/CP decompositions).
- **BE061** [passive] When the three wire families share conductive nodes or have memristors along the wire segments between junctions, the tri-grid forms a 2D programmable triangular resistive mesh that physically relaxes to the solution of elliptic PDEs (Laplace, Poisson, or Darcy flow equations ∇·(σ(x)∇u) = f, inverting the graph Laplacian V = L^+ I) in one RC settling time.
- **BE062** [passive] As a 2D finite-element discretization of the Laplacian, the 6-neighbor triangular mesh is rotationally isotropic through 5th-degree harmonic polynomials (with leading error proportional to ∇^4 entering at 6th order with 6-fold symmetry, yielding ~0.23% equipotential circularity error), outperforming the 4-neighbor square grid (whose anisotropic ∂_x^4 + ∂_y^4 error enters at 4th order with ~3.2% anisotropy) at the same component count.
- **BE063** [passive] Because a general symmetric 2x2 conductivity or diffusion tensor has three independent degrees of freedom (σ_xx, σ_yy, σ_xy), the three wire directions at 0, 60, and 120 degrees span the complete space of symmetric 2D tensors including off-diagonal shear, whereas a 2-direction square grid can only represent axis-aligned diagonal tensors.
- **BE064** [passive] In the resistive mesh mode, graph-theoretic and Markov-chain quantities—including effective resistances, random-walk hitting and absorption probabilities, commute times, spectral embeddings, and resolvent / Katz-centrality values—can be read directly from the equilibrium node voltages and boundary Dirichlet-to-Neumann map in one relaxation.
- **BE065** [passive] By the Curtis–Ingerman–Morrow theory of critical circular planar resistor networks, all internal memristor conductances of the triangular mesh are uniquely recoverable from the boundary Dirichlet-to-Neumann response map Λ, enabling full array calibration, state readout, and compilation purely from peripheral terminal measurements.
- **BE066** [passive] Unlike a square grid, the triangular lattice is closed under exact Y–Δ (star–triangle) transformations, allowing programmed networks to be analytically reduced, renormalized, or mapped to a dual hexagonal three-terminal lattice.
- **BE067** [passive] In the connected mesh mode, the terminal current response is a smooth saturating rational (Möbius) function (a g + b)/(c g + 1) of each internal conductance rather than a linear function, distributing current across multiple paths and conferring intrinsic robustness against single-device drift and stuck-at faults.
- **BE068** [passive] Because the passive triangular mesh provides strictly symmetric couplings (L = L^T) by construction, minimizes dissipated power by Thomson's principle, offers 50% more trainable edges per node than a square mesh (6 vs. 4), and exhibits locally measurable rank-1 weight sensitivities (∂Λ/∂g_e ∝ (ΔV_e)^2), it is a natural substrate for physical Contrastive / Coupled Learning and Equilibrium Propagation with the three ports serving as input, output, and teacher/nudge terminals.
- **BE069** [both] Unlike a bipartite two-layer crossbar which contains only even cycles, the tripartite coupling graph of the tri-grid contains odd 3-cycles (triangles a -> b -> c -> a), enabling native hardware embedding of geometrically frustrated, glassy energy landscapes for Ising machines, coupled-oscillator optimizers, 3-coloring, and Max-Cut problems without minor-embedding overhead.
- **BE070** [passive] With no wire family grounded, the tri-grid's symmetric tripartite block conductance matrix natively instantiates a three-layer energy-based model (such as a visible–hidden–label Boltzmann machine or 3-population Hopfield network) in which each layer can be updated in parallel given the other two, providing 3N^2 couplings among 3N nodes (two-thirds of all-to-all connectivity versus one-half for a bipartite crossbar).
- **BE071** [both] With multiplicative three-terminal junctions (or Delta plaquettes), each triple intersection realizes a native 3-body interaction term T_ijk s_i s_j s_k (a 3-variable hyperedge), supporting higher-order Ising machines, native analog 3-SAT solvers, and dense associative memories (higher-order Hopfield networks) with O(N^2) capacity scaling.
- **BE072** [passive] In a passive memristive tri-grid, circulating currents around the elementary 3-cycles (triangles) produce coupled state-dependent plasticity across triples of devices that bipartite crossbars cannot express structurally.
- **BE073** [passive] Exploiting the 120-degree Z_3 symmetry by driving balanced three-phase signals (V_a + V_b + V_c = 0, corresponding to cube roots of unity 1, ω, ω^2) across circulant conductance triples (g_0, g_1, g_2) represents any complex weight z = g_0 + g_1 ω + g_2 ω^2—including negative real numbers—using strictly non-negative conductances, eliminating the 2x differential-pair tax for signed weights and requiring 3 devices per complex weight instead of 4.
- **BE074** [passive] Because the symmetric three-port Laplacian of the a, b, and c wire families matches the admittance matrix structure of a three-phase AC electrical network, the passive tri-grid can serve as a direct analog emulator for three-phase power-flow studies.
- **BE075** [both] Because three independent wires physically meet at every synapse without parallel-routing congestion, a thresholded or gated junction pulsed on all three lines natively implements a local three-factor Hebbian plasticity rule (ΔG_ij ∝ pre(a_i) × post(b_j) × modulator(c_k)), or a global neuromodulator when all c-lines are tied together.
- **BE076** [both] Because every node receives two input signals and a third control/output signal simultaneously, outer-product Hebbian weight updates (ΔW_ij ∝ x_i z_j) can be executed in place in a single step without row serialization or complex pulse-timing tricks.
- **BE077** [both] With three wire families meeting at every junction, two families can continuously execute forward inference while the third family delivers programming pulses for in-situ outer-product weight updates, decoupling read and write paths to avoid time-multiplexing stalls.
- **BE078** [both] Because any two wires uniquely identify a node and no two distinct triple junctions share more than one wire of the three, a triple-coincidence (1/3-select) write scheme gives a 3:1 selection ratio where unselected cells see at most V/3 instead of V/2 (or the third wire acts as an inhibit/spectator bias), reducing half-select write disturb without adding a transistor per cell.
- **BE079** [both] Reading line-sum currents along all three wire families at 0, 60, and 120 degrees computes a three-angle discrete Radon transform (tomographic projection) of the 2D array state, which—like a three-plane particle wire chamber—eliminates the 'ghost' ambiguities of two-axis row/column readout when localizing sparse events or active states.
- **BE080** [both] Hexagonal / triangular sampling of 2D spatial or image fields on the 60-degree lattice provides higher directional isotropy than orthogonal square sampling.
- **BE081** [passive] During an ordinary a-to-b crossbar operation, the third wire family passively collects diagonal checksums (complemented by the global KCL conservation identity sum(I_a) + sum(I_b) + sum(I_c) = 0), providing built-in algorithm-based fault tolerance (ABFT) and three-direction parity checking that can detect and locate a single drifted or faulty device in hardware.
- **BE082** [both] Because every junction lies on three wires and any two of those wires uniquely identify and address the node, a single broken wire does not orphan any node.
- **BE083** [both] Driving all input lines with equal voltages causes the central diagonal wire (c_2) to directly read out the trace of the stored matrix while the remaining c-wires read out the off-diagonal sums in a single step.
- **BE084** [passive] At a given wire pitch p, triangular lattice packing (~15% more nodes per unit area than a square grid) combined with three pairwise devices per node yields 3 sin(60°)/p^2 ≈ 2.6 (up to ~3.5x nominal) devices per p^2, compared to 1 for a single crossbar or 2 for an orthogonal 3-layer stack.
- **BE085** [passive] A tripartite grid with 3N total wires (and 3N peripheral DAC/ADC terminations) addresses up to 3N^2 pairwise couplings (three N x N matrices sharing one footprint), compared to at most 2.25N^2 devices for a bipartite split of 3N wires or 6N terminals for three separate crossbars—amortizing each peripheral converter across two matrices and yielding ~33%–50% more devices per pin.
- **BE086** [passive] Shifting one wire family by half a pitch removes the triple intersections to form a kagome lattice where all 3N^2 pairwise crossings (75 crossings for five lines per family) are physically distinct and independently programmable on 3N wires, giving N devices per wire versus N/2 in a standard crossbar.
- **BE087** [both] The 60-degree triangular geometry provides shorter average current path lengths per unit area for a given number of junctions, partially offsetting peripheral termination overhead.
- **BE088** [passive] When operated in the shared-node resistive mesh mode, all three wire families meet at common conductive junctions in a single plane without insulated crossovers, requiring only one conductive layer rather than a three-layer metal stack.
- **BE089** [both] Because conventional 1T1R arrays already route three wire families (word, bit, and source/gate lines), routing the third line family diagonally (at 60 degrees or in a staircase pattern) repurposes standard 1T1R and crossbar fabrication processes without requiring new device physics.
- **BE090** [both] The hexagonal tri-grid serves as the resistive in-memory analog realization of classic hexagonal systolic arrays (Kung & Leiserson) and optical triple-product processors, computing in one passive/analog settling time what systolic arrays step through over multiple clock cycles.
- **BE091** [both] While 60-degree three-wire memory layouts (such as 2007 patent filings that are expired or near expiry) and diagonal select lines exist in prior art for storage addressing, using the diagonal wire family as an active analog compute/signal port—for one-shot live two-signal convolution/correlation, simultaneous multi-projection readout, three-phase Z_3 complex encoding, or floating-layer Schur-complement matrix products—appears unclaimed in prior art.

## critiques: 61 unique points

*claimed limitations, problems or costs of the tri-grid; from 1128 statements (Study 2: 210, first collection: 918)*

- **CR001** [both] Because two straight lines in a plane intersect at most once, choosing two wire indices fixes the third (e.g., k = i - j + const or i + j + k = const), limiting a planar tri-grid to O(N^2) triple junctions rather than N^3 and restricting it to a 2D diagonal (Toeplitz/convolutional) slice of a rank-3 tensor rather than an arbitrary three-index tensor T_ijk.
- **CR002** [both] Realizing a full, unconstrained N x N x N rank-3 tensor requires N^3 junctions, which cannot be laid out with straight wires in a 2D plane and would instead require a 3D multi-deck stack, intersecting conductive planes (which are difficult to keep from shorting), or time-multiplexing.
- **CR003** [both] Because each line of the third family threads an entire diagonal of (i, j) junctions, any modulation or input applied on that family is shared across the whole diagonal rather than being independently addressable per junction, permitting only diagonal modulation rather than arbitrary rank-1 or full tensor modulation.
- **CR004** [both] Summing currents along the third wire family collapses the N^2 junction products into only O(N) (n or 2n - 1) diagonal output sums, which performs convolution or correlation but cannot output a full uncontracted N^2 outer product.
- **CR005** [both] When two matrices or operands share the same physical junctions across the three wire families, their entries are co-located by the planar index constraint (e.g., entry A[d, i] is forced to pair with C[d, d - i]), restricting independent data placement.
- **CR006** [both] Because both spatial dimensions of the planar array are used to represent 1D index shifts (k = i - j), the tri-grid natively computes only 1D convolution or correlation; handling 2D image kernels requires unrolling, tiling, or higher-dimensional structures.
- **CR007** [both] Performing convolution on the tri-grid still requires physically replicating the kernel weights across the array rows just like a Toeplitz-programmed square crossbar, providing no reduction in cell count compared to unrolling a Toeplitz matrix on a standard crossbar.
- **CR008** [both] With an equal number N of wires in all three families (such as 5 each), the third family covers only a central hexagonal patch of triple points (19 of 25 a-b crossings for N = 5, or ~3/4 N^2 asymptotically) and misses the rhombus corners where |i - j| > (N - 1)/2 (e.g., R03, R04, R14, R30, R40, R41), restricting the pairwise coupling matrices to banded matrices (~75-76% dense) and truncating convolution or correlation outputs to the central N lags ('valid' or 'same' mode) instead of all 2N - 1 lags.
- **CR009** [both] Covering all N^2 crossings of an N x N a-b rhombus with triple points and capturing all 2N - 1 lags of a full linear convolution or correlation requires 2N - 1 wires (e.g., 9 for N = 5) in the third family rather than N, or else wrap-around torus wiring.
- **CR010** [both] Pairwise wire crossings that fall outside the central hexagonal triple-point region (the unthreaded a-b corners in a 5x5x5 grid, as well as stray pairwise crossings outside the hexagon) lack a third wire and must be left empty, held always-on, or accounted for separately, wasting the corner area of the bounding rhombus.
- **CR011** [both] Because diagonal wires across a hexagon or rhombus thread unequal numbers of junctions (e.g., 3, 4, 5, 4, 3 in the N = 5 hexagon, or 1 to N to 1 in a full rhombus) and have different physical lengths, they experience non-uniform electrical loading, capacitance, resistive IR drop, output dynamic range, and signal-to-noise ratio (especially on short edge diagonals with only 1-2 junctions), requiring per-line normalization, calibration, and differently scaled readout converters.
- **CR012** [passive] For a given total wire count (3N wires, e.g., 15), a hexagonal tri-grid with three pairwise devices per triple point holds 57 devices (~9/4 N^2 asymptotically), which is virtually identical to the 56 devices (9/4 N^2) of an optimal 3N/2 x 3N/2 rectangular two-layer crossbar on the same number of wires, offering no asymptotic gain in programmable weights per peripheral pin.
- **CR013** [both] With a single junction per triple point, 3N wires provide only ~3/4 N^2 junctions in a hexagon (or N^2 junctions from 3N - 1 wires in a rhombus), compared to N^2 junctions from 2N wires in a square crossbar, yielding fewer junctions per wire and requiring three sets of peripheral circuits.
- **CR014** [passive] Implementing a delta of three pairwise devices at every triple point requires up to 3N^2 devices (and 3N - 1 wires) for N^2 junctions, costing roughly 3x the device count of an N^2 square crossbar for the same number of lattice sites.
- **CR015** [both] At equal minimum wire pitch p, a 60-degree triangular lattice occupies 1.155 p^2 per vertex—about 13-15% fewer junctions per unit area than an orthogonal 90-degree crossbar (4F^2)—and each triple-point cell (requiring three-layer vias, three pairwise devices, or a three-terminal transistor) has a larger physical footprint than a passive 2-layer crosspoint.
- **CR016** [passive] Any network composed purely of passive, linear (ohmic) two-terminal resistors or memristors obeys Ohm's and Kirchhoff's laws and therefore satisfies superposition (I = Y*V); consequently, a passive tri-grid can only compute linear maps of its applied terminal voltages, cannot multiply two live input signals (producing no bilinear V_a * V_c or trilinear tensor contraction terms), and cannot compute any function class that a sufficiently large or block-structured two-layer crossbar cannot emulate.
- **CR017** [passive] When all wire families are driven or clamped at virtual ground (e.g., driving two families to read I_b = G_ba * V_a + G_bc * V_c on the third, or driving one family and reading the other two), the passive tri-grid simply computes summed or parallel matrix-vector products, which is mathematically equivalent to a wider (N x 2N or 2N x N) or stacked conventional crossbar with shared lines and leaves devices between two grounded readout families carrying no current.
- **CR018** [passive] Because a standard two-terminal memristor can only bridge two wires (and joining three bare wires at a point would short them together), a passive triple point cannot be a single two-terminal element and must be realized either as a delta of up to three pairwise memristors (a-b, b-c, c-a) or a star (Y) of three memristors meeting at a floating internal node, adding design and modeling complexity.
- **CR019** [passive] By the star-delta (Y-Delta / Kron reduction) transform, any passive linear three-terminal star junction (conductances g_a, g_b, g_c meeting at a floating internal node) is electrically identical to a delta of three pairwise two-terminal conductances G_xy = (g_x * g_y) / (g_a + g_b + g_c), so the entire passive tri-grid reduces to three overlaid, wire-sharing pairwise crossbars (a-b, b-c, c-a) with no irreducible three-body interaction.
- **CR020** [passive] In a three-memristor star (Y) junction, the three effective pairwise conductances share parameters multiplicatively through G_xy = (g_x * g_y) / (g_a + g_b + g_c), which enforces a rank-1 factorized weight-tying constraint (fewer degrees of freedom than independent delta devices), causes any change in one memristor to perturb all three effective weights at that node, and forces the opposite arm conductance toward infinity when decoupling one pair while keeping the other two strong.
- **CR021** [passive] In a star (Y) junction, the floating internal node forms a conductance divider that compresses the effective coupling between two wire families by g_b / (w + g_b + g_c) (up to 71% compression in sweep tests), requiring either series arm conductances much larger than the weight conductance (g_b + g_c >> w) or a calibrated inverse mapping.
- **CR022** [passive] Because the three readout directions (choosing which wire family serves as output versus input) share the same physical conductances in the array, the three realizable transfer matrices are coupled rather than independent, and the three ports cannot be fed independent operations simultaneously without coupling.
- **CR023** [passive] Because passive resistive networks are reciprocal and lossless, the terminal admittance / Dirichlet-to-Neumann response matrix is forced to be symmetric (G_ab = G_ba^T), diagonally dominant with zero row sums and non-positive off-diagonals (an M-matrix / graph Laplacian in the symmetric-PSD cone), and—for planar networks with circular boundary terminals—restricted by circular-minor total-positivity conditions (the Curtis-Ingerman-Morrow cone) and device-count parameter limits, preventing the realization of arbitrary asymmetric, non-normal, or general dense matrices (e.g., leaving a 74% residual on a random symmetric target).
- **CR024** [passive] Because physical conductances are strictly non-negative (g >= 0), representing signed weights or signed inputs requires differential pairs of wires and devices or offset encoding (doubling hardware across three wire families), and in floating-layer modes the indirect two-hop conductance term (G_ac * D_c^-1 * G_cb) is always non-negative and additive, preventing subtraction or free sign control without differential circuitry.
- **CR025** [both] Because electrical behavior depends only on graph connectivity and not on physical wire angles, the 60-degree triangular geometry provides no computational capability beyond an orthogonal crossbar with staircase-routed diagonal lines or three conventional crossbars sharing wires.
- **CR026** [passive] In floating-layer (Schur-complement) mode, the intermediate matrix D_c^-1 is only a diagonal normalization by each floating line's total conductance rather than a true matrix inverse, and because D_c is the sum of the device conductances on that line, the normalization is tied to the weights rather than independently programmable—turning the two-hop product into a row-normalized weighted average (Markov step) that deviates heavily (e.g., ~82% on random matrices) from an unnormalized matrix product W_2 * W_1 * x and causes weight changes on one device to alter the scaling of the entire line.
- **CR027** [passive] Adding a fixed or programmable shunt/ballast conductance from each floating line to ground to equalize the row-sum denominator D_c (so the two-hop term approximates an unnormalized product B * C / g_tot) acts as a current divider that attenuates the output signal and reduces signal-to-noise ratio.
- **CR028** [passive] The indirect coupling matrix G_ac * D_c^-1 * G_cb introduced by floating the third wire family has rank at most equal to the number of floating lines (e.g., rank <= N), and because each input line touches multiple floating lines, the resulting two-hop map is a rank-constrained banded correction rather than an arbitrary dense or freely programmable Hankel matrix.
- **CR029** [passive] Because a passive resistive network has no gain, every floating layer or mesh hop acts as an attenuating voltage/current divider (making the second-order two-hop signal smaller than a first-order MVM, bounding outputs within the input voltage range, and causing signals across a deep resistive bulk to decay exponentially by ~100x across the array), which degrades SNR and limits how many stages or hops can be cascaded without intermediate amplifiers.
- **CR030** [passive] Isolating a pure two-hop chain product (G_ac * D_c^-1 * G_cb) without the direct single-hop path requires programming the direct a-b memristors to their high-resistance state (HRS), whose finite off-state conductance adds a uniform leakage offset error proportional to G_HRS / G_LRS (~10^-2 to 10^-3 in realistic devices).
- **CR031** [passive] Because floating wires are not clamped at virtual ground, their potentials depend on the current balance along the entire wire; consequently, conductance spread, device I-V nonlinearities (which act across devices in series rather than canceling at a virtual ground), condition-number sensitivity of the implicit solve, and wire IR drops directly perturb the floating node voltages and the D^-1 normalization more severely than in clamped modes.
- **CR032** [passive] Because effective weights in the floating-layer product mode and star (Y) mode are rational functions of multiple conductances, device-to-device conductance variations propagate nonlinearly and compound (e.g., increasing median output error from 9.2% for a single MVM to 10.9% in product mode under 5% lognormal device noise), making calibration harder than in a single-hop crossbar.
- **CR033** [passive] When internal nodes or wire families float in mesh/Schur-complement modes, the boundary response matrix is a nonlinear function of the internal conductances in which changing a single resistor perturbs most of the matrix (e.g., a 10% change in one central resistor shifts 76% of the entries) and deep interior devices are exponentially shielded from the boundary (~400x sensitivity drop over 5 hops), turning weight programming and readout into an ill-posed electrical impedance tomography (Calderon) inverse problem.
- **CR034** [passive] In mesh-solver modes where interior node voltages represent the computed solution, sensing those interior potentials requires readout circuitry that does not load or disturb the equilibrium solve.
- **CR035** [passive] Unlike a bipartite two-layer crossbar whose shortest closed loop is a 4-cycle (giving a 3-device minimum sneak path between input and output wires), the tripartite tri-grid contains 3-cycles (triangles a-b-c-a) at every triple point, creating 2-device series bypass paths (a -> c -> b in parallel with a -> b) and more parallel loops per line that roughly double sneak-path conductance and worsen read/write disturbance.
- **CR036** [passive] Because the tri-grid connection graph contains odd cycles (3-device triangles), it is impossible to assign a consistent unidirectional diode or polarity orientation around every loop the way row-to-column diodes work in a bipartite crossbar (and those odd cycles introduce geometric frustration if the wires are used as coupled spins or oscillators).
- **CR037** [passive] Because the 2-device sneak path (a -> c -> b) is the exact same physical pathway used by the floating-layer Schur-complement mode, leaving the third wire family floating during an intended single-hop MVM allows sneak currents to severely corrupt the readout (causing 11% to 107% relative error in simulations), making active clamping (driving or virtually grounding every non-floating wire family) mandatory.
- **CR038** [passive] Suppressing 2-device sneak paths for isolated single-device reads or clean single-hop MVMs requires per-device selectors (1T1R or 1S1R), whereas the floating-layer composition mode relies on those same two-hop currents as its computation, creating a fundamental conflict where adding selectors defeats the floating-layer mode.
- **CR039** [passive] Because every non-floating wire family must be actively driven or clamped at virtual ground to prevent sneak-path corruption, operating the tri-grid requires engaging peripheral drivers and virtual-ground transimpedance amplifiers (TIAs) across up to two or three wire families simultaneously (2N to 3N amplifiers instead of N), along with per-line switching circuitry to toggle between drive, virtual-ground, and float modes.
- **CR040** [passive] When two wire families are held at virtual ground for simultaneous readout (or when an unused family is clamped), devices bridging those two families directly couple the readout buses, making the array highly sensitive to finite TIA input resistance (e.g., requiring R_sense < 10 Ohms for 100 uS devices to stay under 1% error, with cross-contamination reaching 35% at 0.1 Ohms and ~96% at 10 kOhms).
- **CR041** [passive] In modes where two wire families are actively driven at non-zero voltages (or when a third family is held at a fixed bias), memristors directly bridging the two driven families carry source-to-source currents that do not contribute to the output, wasting static power (sometimes exceeding the power in the computing devices), loading the input drivers, and—when wire resistance is non-zero—causing input-to-input crosstalk unless those devices are programmed to a high-resistance state.
- **CR042** [passive] Programming an individual memristor in a three-family grid invalidates standard bipartite V/2 half-select schemes because biasing a junction partially selects neighbor devices along three intersecting wire families ('third-select'), requiring V/3 or three-level (+V/2, 0, -V/2) biasing protocols with tighter disturb margins or per-device selector transistors (1T1R / 1T3R) that sacrifice density.
- **CR043** [passive] At a delta (Delta) triple point, the three pairwise memristors form a closed triangle whose device voltages must sum to zero by Kirchhoff's voltage law, so applying a write voltage across G_ab directly places a disturb voltage across the series path G_ac + G_cb at the very same node and prevents programming the three weights independently in a single pulse.
- **CR044** [passive] In a star (Y) junction where three memristors meet at a floating center island, the island potential is the conductance-weighted average of the three wire voltages, so writing to one memristor leg depends on the conductances of the other two legs and simultaneously disturbs them.
- **CR045** [passive] In a connected triangular mesh without per-edge select transistors, individual interior memristors cannot be isolated by addressing a single pair of wires, requiring either per-device selectors or multi-terminal boundary write protocols.
- **CR046** [active] Realizing true bilinear or trilinear multiplication at each triple point requires a three-terminal device whose channel conductance is modulated by the third wire (e.g., a memtransistor, ECRAM, floating-gate, or ionic transistor) or a transistor-gated cell; three-terminal memristive devices are less mature than two-terminal memristors, and adding a transistor per cell sacrifices the density of a passive crossbar.
- **CR047** [active] Placing a standard transistor in series with a two-terminal memristor does not multiply the stored weight by the gate voltage, and encoding the weight as a transistor threshold shift (V_th) yields I proportional to (V_g - V_th) * V_ds—producing a convolution minus an unwanted ordinary matrix-vector product—rather than a true triple product w * V_g * V_ds, which requires a device with programmable transconductance gain.
- **CR048** [active] Real three-terminal gated devices (FETs, memtransistors) are electrically asymmetric because the gate terminal draws negligible DC current while current flows only between source and drain, breaking the three-fold rotational symmetry of the tri-grid, fixing the gate wire family in hardware, and preventing current readout on the gate family (leaving at most 2 of the 3 readout directions usable).
- **CR049** [active] In transistor-based junctions, the channel conductance is only approximately linear in the gate voltage over a narrow triode operating range and suffers from the quadratic -V_ds^2 / 2 triode term, mobility degradation, and saturation (causing single-ended errors from ~1-3% at small drain swings of 0.02-0.1 V up to 17-36% or 3x the signal at 0.2-0.5 V swings), restricting operation to small signals (which reduces SNR) or requiring calibration and differential cancellation.
- **CR050** [active] Because a gated transistor only conducts above its threshold voltage (V_g > V_th) and introduces unwanted offset terms proportional to V_th * V_ds and V_ds^2, isolating a clean bilinear product requires DC offset biasing to keep all devices in triode plus reference subtractions (such as a second read pass with zero gate or drain input, a four-measurement differential protocol, or differential hardware pairs), increasing readout time or hardware overhead.
- **CR051** [active] Device-to-device variations in threshold voltage (V_th) and transconductance gain across the array enter directly as static kernel/weight noise (e.g., 3-5% device variation producing ~3-5% output error) and are not removed by simple differential signal reads.
- **CR052** [active] Non-ideal transistor parasitics such as gate leakage currents, mobility degradation, and finite output conductance further degrade the accuracy of analog multiplication at the junctions.
- **CR053** [active] Because transistor channel conductance, gate overdrive (V_g - V_th > 0), translinear exponential currents, and pulse durations are inherently single-signed, handling four-quadrant signed inputs and weights in active modes requires differential wire/device pairs, offset encoding, or multi-pass subtraction.
- **CR054** [active] Implementing junction multiplication with exponential (translinear / subthreshold) devices makes the computation strongly temperature-dependent, requiring temperature compensation circuitry.
- **CR055** [both] Resistive IR voltage drop along the wires degrades compute accuracy (requiring wire conductance >= 100x device conductance, with error growing linearly from ~0.5-1% at 1 Ohm/segment to 5% at 10 Ohms and 15-20% at 50 Ohms) and is exacerbated in the tri-grid because each wire loads up to ~2x as many devices per site, shared wires carry superposed currents from three families, diagonal c-wires are longer, and finite wire resistance re-introduces 3-cycle sneak coupling between vertices that ideal virtual grounds would otherwise suppress.
- **CR056** [both] Because three wire families cannot cross in a single plane without shorting, fabricating the tri-grid requires at least three metal routing layers separated by two via/insulation levels, increasing back-end-of-line (BEOL) process complexity compared to a two-layer crossbar.
- **CR057** [both] In a vertically stacked a/b/c metal layout, the middle b-wire physically sits between the top (a) and bottom (c) wires at every coincident triple point, naturally yielding a-b and b-c junctions (which alone is just a conventional two-deck stacked crossbar without triangle loops) while blocking or shorting any direct a-c device; realizing an a-c coupling requires a patterned gap in the b-wire, an offset bypass via, a vertical pillar contacted from the side, or a shared star island.
- **CR058** [both] Offsetting one wire family by half a pitch so that wires cross only in pairs splits each triple point into a small triangle of three separate two-wire crossings (a kagome lattice), which avoids middle-layer obstruction and gives 3N^2 independent pairwise devices but eliminates the physical triple points needed for a three-terminal multiplier device and removes the automatic k = i - j convolutional index constraint.
- **CR059** [both] Fabricating coincident triple-point devices requires tight lithographic overlay alignment (registration) across three metal layers and via stacks at every vertex, as layer misalignment splits the triple points into separate pairwise crossings.
- **CR060** [both] Routing three wire families at 60-degree / 120-degree angles violates standard orthogonal (Manhattan) CMOS back-end design rules, lithography optimization, and commercial EDA routing tools, and complicates the layout of selector devices or transistors at the junctions.
- **CR061** [both] Wrapping the third wire family around the array boundaries to form a torus (to obtain full circular convolution with N lines and eliminate edge truncation) requires non-planar wrap-around interconnects that add extra wire length, resistance, capacitance, and routing crossings.

## extensions: 71 unique points

*proposed applications or extensions of the tri-grid; from 243 statements (Study 2: 243, first collection: 0)*

- **EX001** [both] Computing one-shot cross-correlation, matched filtering, and correlation-based time-delay estimation between two signals by multiplying inputs at the junctions and summing currents along the constant-offset diagonal wires of the third family.
- **EX002** [active] Using three-terminal active devices (such as MoS2 memtransistors, FeFETs, ECRAM, or FETs biased in their linear region) at each triple junction so that one wire family gates the conductance between the other two, computing bilinear products and convolving or correlating two live, time-varying input signals in one step.
- **EX003** [both] Permuting the driven and sensed wire families (driving the a- and c-lines while reading out on the b-lines) so that the voltages applied to the diagonal c-lines act as a live, run-time convolution kernel applied to the a-line signal.
- **EX004** [both] Using the third wire family to program or tie together junctions along constant-offset diagonals, implementing hardware weight sharing for 1-D convolutional neural network (CNN) kernels, FIR filters, and Toeplitz or circulant matrices.
- **EX005** [both] Programming independent weights at each junction rather than sharing weights along diagonals so the array implements a locally connected neural network layer where every spatial position has its own kernel.
- **EX006** [not specific] Reversing the numbering direction or geometric slant of one wire family (grouping junctions by i + j = constant instead of i - j = constant) to switch the grid's native diagonal accumulation between cross-correlation (Toeplitz structure) and convolution (Hankel structure).
- **EX007** [both] Reading the current on the central diagonal wire (i = j) in a cross-correlation configuration to obtain the plain inner (dot) product of the two input vectors.
- **EX008** [both] Tying two input wire families to the same signal in a multiplying tri-grid so the diagonal readout wires compute the signal's autocorrelation as a shift-invariant feature.
- **EX009** [both] Feeding the coefficients of two polynomials (or digits of big integers) into two wire families and summing the products along the anti-diagonal wires of the third family to compute one-shot polynomial or big-integer multiplication.
- **EX010** [not specific] Selecting the outer boundary shape of the array (such as a hexagonal cutout versus a parallelogram region) to switch between valid and full convolution padding regimes and yield different boundary algebras.
- **EX011** [not specific] Wrapping the diagonal c-lines cyclically modulo N around a cylinder or torus so every pair of wires meets in a Latin-square (cyclic group Z_N) topology, enabling exact circular convolution and correlation for DFT/Fourier-domain processing, polynomial multiplication mod (x^N - 1), and lattice cryptography.
- **EX012** [not specific] Routing the third wire family in bent, woven, or arbitrary Latin-square wiring patterns so the grid physically encodes a Cayley table and computes convolutions over arbitrary (including non-abelian) groups or quasigroups.
- **EX013** [both] Computing dynamic-times-dynamic transformer attention scores (Q*K^T) and quadratic/bilinear interactions where both input vectors change at run time.
- **EX014** [both] Using the diagonal wire family (i - j = constant) as a dedicated physical bus to apply relative-position encodings, biases, or distance-dependent decay masks (such as ALiBi or T5 biases) in transformer attention layers.
- **EX015** [active] Implementing a hardware causal attention mask by driving the diagonal c-lines corresponding to i - j < 0 to the off state, zeroing out the upper triangle of the attention interaction matrix.
- **EX016** [active] Using programmable memtransistors with stored synaptic weights W_ij and the diagonal c-lines as gates to compute relative-position-gated convolutions or attention maps of the form y_j = sum_i W_ij * x_i * z_{i-j}.
- **EX017** [both] Using the third wire family as a hardware control knob over stored weights to apply synapse masking, structural pruning, dropout-style gating, or analog dendritic shunting inhibition.
- **EX018** [passive] Driving one wire family with a single input vector while reading out currents from the other two families in parallel to compute two matrix-vector projections simultaneously, such as the Query, Key, or Value projections in an attention head or multiple gates of an LSTM.
- **EX019** [passive] Driving two wire families with separate input vectors and reading the summed current on the third family (I_c = G_ac^T * V_a + G_bc^T * V_b) to execute dual matrix-vector multiplications in one step for residual/skip connections, biases, concatenated inputs, or stream mixing without digital adders.
- **EX020** [passive] Using dual-drive current summation on a single array to compute recurrent neural network (RNN) cell pre-activations (W_in * x + W_rec * h) or Kalman/state-space filter updates (A*x + B*u) in one timestep.
- **EX021** [passive] Driving two wire families with complementary signals (+x on a and -x on b) to compute I_c proportional to (G_ac - G_bc)^T * x, implementing signed weights and residual difference readouts without paired differential columns, or extracting difference readouts via Kirchhoff's current conservation.
- **EX022** [passive] Driving one wire family, sensing a second at virtual ground, and leaving the third family floating so that intermediate node voltages settle via Kirchhoff's laws, yielding a Schur-complement effective operator (M_eff = G_ac^T + G_bc^T * D_b^-1 * G_ab^T) that implements a two-layer linear network with a skip connection in one settling step.
- **EX023** [passive] Exploiting the diagonal conductance normalization (D_b^-1) of the floating wire family (computing normalized weighted sums sum_i w_i*x_i / sum_i w_i) as a passive, built-in analog of biological divisive normalization, batch normalization, or linear attention ((V) * diag-normalize * (K^T * Q)).
- **EX024** [passive] Using the floating middle wire family as a rank bottleneck to compute two-layer matrix products (y = W_2 * W_1 * x) or low-rank adapter maps (LoRA-style W = U * V^T) passively in a single settling step.
- **EX025** [passive] Leaving the output wire family open-circuit (floating) while driving the input family so the output wires settle to V_c = D_c^-1 * G_ac^T * V_a, enabling direct voltage readout without current-sensing transimpedance amplifiers.
- **EX026** [passive] Applying the passive floating-middle-layer operating mode to solve small regression or Markov-chain state transition problems.
- **EX027** [passive] Floating different wire families in sequential phases to execute multi-layer neural network forward passes passively on a single physical fabric.
- **EX028** [both] Adding nonlinear loads or selector devices (such as diodes or clamps) to the floating wire family to introduce an activation function between layers, creating a genuine two-layer perceptron or residual block with a nonlinear hidden layer in one shot.
- **EX029** [passive] Using exponential (diode-like or subthreshold) two-terminal elements with a floating wire family so the floating wire voltage computes a log-sum-exp operation (V_c = V_T * log(sum_i exp(x_i / V_T))) for soft max-pooling.
- **EX030** [passive] Using diode-like or strongly rectifying elements at the junctions so the array evaluates tropical (max-plus) algebra instead of standard linear algebra.
- **EX031** [passive] Exploiting the translinear principle in a passive Y-node—where linear resistors sum log-encoded inputs (V_a + V_b) onto an internal island and an exponential (diode-like or subthreshold memristor) branch to the c-wire exponentiates the sum (exp(u + v) = exp(u) * exp(v))—to compute analog products from passive two-terminal parts.
- **EX032** [passive] Relying on the nonlinear I-V characteristics of two-terminal memristors in a floating-wire or Y-node configuration so that intermediate potentials (x_i - V_{b,j}(x) or three-way mixed internal node voltages) induce input-input interactions and weak bilinear cross-terms (V_a * V_c).
- **EX033** [both] Applying four-quadrant differencing (running four passes with +/-V_a and +/-V_b and combining the readouts) to cancel linear and quadratic terms and isolate the pure bilinear interaction term.
- **EX034** [passive] Using a passive three-memristor Y-star with a weakly rectifying leg at each junction, driving two wire families at two distinct AC frequencies, and reading the third wire family at the sum frequency to extract bilinear products via frequency mixing.
- **EX035** [passive] Leaving the diagonal c-lines floating so they act as lateral coupling buses that leak current between nodes along diagonals, physically embedding a shift-invariant smoothness prior or Tikhonov regularizer into inference.
- **EX036** [passive] Exploiting the parasitic RC settling time of floating wires loaded by memristors so the hidden layer possesses transient dynamical state for reservoir computing.
- **EX037** [passive] Combining the floating-middle-layer operating mode with memristor state drift to create coupled, autonomous energy-based or Hopfield-like dynamical systems.
- **EX038** [passive] Leaving one or two wire families floating so the passive resistive network physically sums an infinite series of internal reflections between wire families ((I - P_bc * P_cb)^-1) and relaxes to solve coupled linear systems or invert matrices in one settling time without op-amps.
- **EX039** [active] Placing operational amplifiers or active feedback loops on the third wire family to perform one-shot analog linear system solving (A*x = B*y), matrix inversion, or O(1) Toeplitz deconvolution.
- **EX040** [both] Feeding the output of the third wire family back to the first so signals circulate continuously around a hardware 3-cycle (a -> b -> c -> a) as a three-layer recurrent ring.
- **EX041** [passive] Using a Delta-node topology with three independently programmable memristors per junction to operate the three simultaneous pairwise conductance maps (a -> b, b -> c, c -> a) as a coupled system.
- **EX042** [both] Encoding signals across the three wire families as balanced three-phase zero-sum triples (V_a + V_b + V_c = 0) to represent signed values or complex numbers (phasors) for analog FFTs, Fourier-domain processing, MIMO beamforming, and quantum-circuit emulation.
- **EX043** [both] Using the third wire family as a neuromodulatory broadcast bus to deliver global or diagonal-specific reward/error signals that gate local pre- and post-synaptic updates, implementing hardware three-factor learning and outer-product Hebbian plasticity.
- **EX044** [both] Tying all wires of the third family together into a single common node to act as a global neuromodulator broadcast channel across the entire array.
- **EX045** [both] Decoupling read and write operations via time-scale and amplitude separation by using the third wire family to deliver slow, large-amplitude write/update pulses while the other two families perform fast, small-signal inference reads.
- **EX046** [passive] Reversing the driven and sensed wire families in the floating-middle-layer mode to obtain the exact transpose of the two-layer linear map in one pass for backpropagation.
- **EX047** [both] Contracting the three-way convolutional grid along all three pairs of wire families (permuting which two families are driven and which is read) to compute the forward convolution/correlation and both of its backpropagation adjoints (the input gradient and the weight/kernel gradient summed along the c-lines) in place.
- **EX048** [active] Designing a three-terminal junction device that is physically symmetric across all three terminals so any pair of wire families can be driven and the third read out interchangeably for forward inference and in-place backpropagation.
- **EX049** [passive] Exploiting the symmetric bidirectional couplings and physical relaxation dynamics of the passive resistive mesh to implement equilibrium-propagation training and energy-based learning.
- **EX050** [passive] Programming internal conductances via in-situ gradient descent or by using Curtis-Morrow circular planar network theory as a compilation framework to map target boundary responses to device conductances.
- **EX051** [both] Designing each triple junction using one of three circuit topologies: a Y-cell (three two-terminal memristors meeting at a floating internal node), a Delta-cell (three pairwise memristors connecting the three lines), or a single three-terminal active device.
- **EX052** [passive] Applying the Y-Delta (star-mesh) transform to interpret a passive Y-star of three memristors at each junction as three overlaid pairwise crossbars, connecting the circuit to the star-triangle relation and Yang-Baxter equations of exactly solvable models.
- **EX053** [passive] Shifting one wire family by half a pitch to form a kagome lattice where every triple junction splits into three ordinary pairwise two-wire crossings (three interleaved crossbars sharing lines), simplifying fabrication and suiting linear crossbar operations.
- **EX054** [active] Using the third wire family as transistor gate lines for in-plane 1T1R cell selection to eliminate sneak paths during read and write operations (analogous to coincident current and inhibit/sense selection in magnetic-core memory).
- **EX055** [active] Implementing the active tri-grid with vertical-channel transistors at the junctions using the middle wire layer as the gate electrode.
- **EX056** [both] Using a Y-shaped junction element as a programmable analog switch or router for gating and mixing signals among the three wire families.
- **EX057** [passive] Driving or clamping all three wire families simultaneously with no floating lines so every device sees a fixed voltage drop and floating-node sneak paths are eliminated.
- **EX058** [both] Orienting the third wire family parallel to the first family, parallel to the second family, or diagonally across both to configure the array for row-wise, column-wise, or diagonal accumulation and modulation.
- **EX059** [active] Simulating the active तीन-terminal operating mode using realistic physical device models for memtransistors.
- **EX060** [passive] Operating the passive triangular resistive mesh in relaxation mode as an analog Laplace, Poisson, or diffusion PDE solver (for silicon retinas or finite-element meshes), where the hexagonal symmetry discretizes the 2D Laplacian more isotropically and with less grid-direction artifact than a square crossbar (analogous to FHP lattice-gas fluid models).
- **EX061** [passive] Using the three 60-degree wire directions as three independent conductance families in a passive mesh to solve analog PDEs with non-axis-aligned anisotropic diffusion that a square resistor grid cannot represent.
- **EX062** [both] Exploiting the odd-length cycles (triangles) of the triangular/tripartite connectivity graph to introduce geometric frustration and glassy energy landscapes for Ising machines, Boltzmann machines, Max-Cut annealers, and Hopfield networks (using hysteretic memristors, coupled oscillators, or differential signed weights).
- **EX063** [both] Using three-way interactions at the triple junctions to realize cubic three-body Hamiltonians for higher-order Ising machines and dense associative memories (higher-order Hopfield networks) with storage capacity beyond pairwise models.
- **EX064** [both] Treating each wire in the three families as an oscillator or neuron so the junctions provide 3*N^2 couplings among 3*N dynamical nodes.
- **EX065** [both] Mapping constraint satisfaction problems between three variable populations, ternary factor graphs, or combinatorial puzzles requiring simultaneous row, column, and diagonal constraints (such as N-queens or scheduling) onto the three intersecting wire families.
- **EX066** [both] Summing node values or currents along the three wire families at 0, 60, and 120 degrees to evaluate three-angle line projections for discrete Radon transforms, the Mojette transform, single-shot analog tomography, electrical impedance tomography (EIT), or Hough line detection.
- **EX067** [both] Using the 60-degree three-wire-plane geometry as a sensor array readout (analogous to multi-wire particle detectors) so the third diagonal wire family resolves the multi-hit ghost ambiguities of orthogonal row/column readouts.
- **EX068** [not specific] Interpreting the planar tri-grid mathematically as a 2D hexagonal cross-section or projection of a 3D cubic lattice Z^3 along its (1,1,1) body diagonal, representing a planar slice of a rank-3 tensor G_ijk.
- **EX069** [both] Extending the planar tri-grid to three dimensions—either by stacking hexagonal planar sheets along the (1,1,1) diagonal or by intersecting three orthogonal families of N plate electrodes at N^3 points—to compute arbitrary, unconstrained rank-3 tensor contractions.
- **EX070** [not specific] Adding a fourth family of intersecting lines for rank-4 tensor contractions and quaternion-structured operations, or embedding up to p + 1 wire families on a p x p torus via orthogonal Latin squares to form a finite affine plane and compute the finite Radon transform.
- **EX071** [both] Operating the tri-grid as the analog counterpart to Kung and Leiserson's hexagonal systolic array, where three data streams meet at 60/120-degree angles for matrix and convolutional processing.

## insights: 47 unique points

*analytical results about the tri-grid (derivations, counts, equivalences); from 424 statements (Study 2: 424, first collection: 0)*

- **IN001** [not specific] From the sketch's junction labels, the three coplanar wire families satisfy the affine incidence constraint k = i - j + 2 (or equivalently i + j + k = const under index reversal), meaning the c-family wires run along the constant-lag diagonals of the a-b crossbar matrix (with c_2 on the main diagonal, c_0 through R_02, R_13, R_24, and c_4 through R_20, R_31, R_42).
- **IN002** [not specific] Because three coplanar families of straight lines have only two independent degrees of freedom, any two wire indices fix the third and the array contains O(N^2) junctions rather than N^3; consequently, a planar tri-grid cannot store or contract a general 3-index tensor T_ijk, but only the 2D planar slice T_ijk = G_ij * delta(k - (i - j + 2)), which corresponds to the (1,1,1) body-diagonal plane slice of an N x N x N cubic crossbar.
- **IN003** [not specific] Realizing a full N^3 rank-3 tensor contraction requires three families of intersecting plane electrodes in 3D space, because three families of straight lines in 2D intersect at only O(N^2) points and three lines in 3D space generally do not meet at a single point.
- **IN004** [not specific] In the drawn 5 x 5 array with 5 wires per family, only crossings with |i - j| <= 2 are threaded by all three wire families, forming a hexagonal active region of 3 + 4 + 5 + 4 + 3 = 19 triple junctions (the centered hexagonal number 3m(m+1) + 1 for m = 2, or (3N^2 + 1)/4 = 19 for N = 5, scaling asymptotically as 3/4 N^2), while the 6 corner a-b crossings (R_03, R_04, R_14, R_30, R_40, R_41, where |i - j| is 3 or 4) lack a c-wire (and across all three family pairs, 75 - 3*19 = 18 pairwise crossings in the six star tips lack the third wire).
- **IN005** [not specific] Covering all N^2 = 25 crossings of a full N x N a-b rhombus requires 2N - 1 = 9 diagonal c-wires, whereas a self-consistent triangular patch with exactly N wires per family and no two-wire corner crossings contains N(N + 1)/2 triple junctions.
- **IN006** [both] Having only N = 5 diagonal c-wires in the 5 x 5 array restricts the a-c and b-c incidence maps to a central band of lags -2 to +2, which in convolutional or correlational operation implements exact 'same'-mode 5-tap truncation with overlap profile 3, 4, 5, 4, 3 because the 5 retained central lags are complete and the 6 omitted corner junctions correspond exactly to the 4 discarded boundary lags.
- **IN007** [both] Within the supported hexagonal active region, the index mapping (i, j) <-> (i, k) is a bijection, so independently programmable junction conductances G_ij still parameterize an arbitrary matrix on that banded support.
- **IN008** [not specific] A hexagonal tri-grid with 3N total wires contains approximately 3/4 N^2 triple junctions (or 9/4 N^2 pairwise devices), matching the 9/4 N^2 crosspoints of a (3N/2) x (3N/2) square crossbar with the same wire count, while triple points intersecting at 60 degrees have a geometric site density roughly 13-15% sparser than orthogonal crossings at equal wire pitch.
- **IN009** [not specific] Because electrical circuit topology depends only on wire-junction incidence rather than physical crossing angle, a 60/60/60-degree triangular grid has the exact same incidence graph as an orthogonal square crossbar augmented with 45-degree diagonal lines.
- **IN010** [both] Unlike conventional 3-layer 0/90/0-degree memristor stacks where layers 1 and 3 run parallel and never cross (forming a bipartite chain layer-graph with a privileged middle layer), running three wire families at 60 degrees makes every pair of families cross so the layer-incidence graph is a cyclic triangle with three-fold role-permutation symmetry (allowing any of the 6 role assignments of input, hidden, and output families without reprogramming).
- **IN011** [not specific] Mathematically, three coplanar line families with one line from each family meeting at every junction form a classical hexagonal 3-web or 3-net (characterized by Blaschke and Thomsen closure and underlying hexagonal nomograms and Latin squares/quasigroups); extending the structure to a fourth family requires orthogonal Latin squares, and p + 1 families form a finite affine plane implementing the invertible finite Radon transform.
- **IN012** [both] Wrapping the 6 orphan corner crossings periodically modulo N = 5 (toroidal boundary conditions) turns the junction incidence table into the Z_5 addition Cayley table (a Latin square where every a-b pair meets a unique c-line), upgrading the array to exact circular convolution or correlation over Z_N, which is diagonalized by the discrete Fourier transform (DFT).
- **IN013** [both] Because a two-terminal memristor connects only two wires, a 'single junction' at a three-wire crossing is topologically ambiguous and must be realized physically as a star (Y) of three two-terminal elements meeting at a floating internal node, a delta (triangle) of three pairwise elements between (a,b), (b,c), and (c,a), a continuous three-terminal resistive body, or an active three-terminal gated device.
- **IN014** [passive] By the Y-Delta (star-mesh) transform, a passive three-terminal resistive junction or a three-memristor Y-star with a floating center pad is electrically identical in the linear regime to a Delta triangle of three pairwise conductances G_ab = g_a*g_b / (g_a + g_b + g_c) (and cyclically), reducing the passive tri-grid to three superimposed pairwise crossbars sharing one set of 3N wires.
- **IN015** [passive] Although any positive triple of pairwise Delta conductances is mathematically reachable from a Y-star, the effective weights G_ab = g_a*g_b / (g_a + g_b + g_c) are ratios coupled through the shared sum g_a + g_b + g_c, so modifying one branch conductance in a Y-node simultaneously alters all three effective pairwise weights.
- **IN016** [passive] While Y and Delta junction topologies are electrically equivalent in the linear regime, they differ in programmability (in a Delta node each device is directly addressable between two external wires with the third wire held at a mid-voltage spectator bias, whereas a Y node's internal center node is inaccessible) and in nonlinear operation (where the Y node's floating center becomes an active hidden node that mixes currents from all three branches).
- **IN017** [passive] In a Y-node with family b held at virtual ground and family c grounded, individual junctions remain decoupled and the effective a-to-b transfer weight is A_ij = g_a*g_b / (g_a + g_b + g_c) (or I_c = g_c*(g_a*V_a + g_b*V_b) / (g_a + g_b + g_c) when reading c), so the third conductance acts as a per-node divisive shunt gain control or multiplicative mask without extra circuitry; moreover, the floating center couples V_c into the voltage across the a-b branch to enable three-factor synaptic plasticity or global neuromodulation when c-lines are tied.
- **IN018** [both] In a vertically stacked 3-metal-layer fabrication at a concurrent triple point, the middle wire (b) physically blocks a direct two-terminal device between the top and bottom wires (a and c), requiring vias or 2.5D routing at every node; offsetting one wire family by half a pitch into a kagome lattice splits each triple point into three separate pairwise crossings, eliminating the middle-layer obstruction and hexagonal corner truncation to yield three full N x N crossbars (3N^2 devices) with identical linear Delta behavior at the cost of losing concurrent three-way junctions.
- **IN019** [passive] By Kirchhoff's laws and linearity (superposition, I(x,y) = I(x,0) + I(0,y)), any purely passive two-terminal resistor or memristor network on the tri-grid is governed by a 3N x 3N symmetric block graph Laplacian I = L*V with non-negative conductances and can only compute linear maps of the applied voltages; it cannot form multiplicative products of two live inputs or expand the computability class beyond ordinary two-layer crossbars, offering instead architectural gains in wire sharing, peripheral converter amortization (3N vs. 6N converters for three matrices), and multi-mode operation.
- **IN020** [passive] Clamping two wire families (b and c) at virtual ground while driving family a yields two independent matrix-vector products simultaneously (I_b = G_ab^T * V_a and I_c = G_ac^T * V_a) from a single broadcast input, because the b-c devices sit at 0 V on both terminals and carry no current.
- **IN021** [passive] Driving two wire families (a and c) with voltage sources while reading the third family (b) at virtual ground computes the fused two-operand linear combination I_b = G_ab^T * V_a + G_cb^T * V_c (such as a recurrent cell pre-activation W*x + U*h) in one step via KCL, while the a-c devices only load the voltage drivers without injecting current into the virtual-ground readout lines.
- **IN022** [both] Reading line currents along the three 60-degree wire families produces three simultaneous directional line-sum projections (horizontal, vertical, and constant-(i-j) diagonal) of the 2D array values, implementing a three-angle discrete Radon or Mojette projection.
- **IN023** [passive] In passive operation, because each c-line (or b-line under re-indexing) threads a constant-lag diagonal, setting or programming conductances uniformly per wire in that family enforces structural Toeplitz/Hankel weight tying (2N - 1 parameters across N^2 junctions) and banded diagonal readout in hardware, though its linear expressivity matches that of a software-programmed banded crossbar.
- **IN024** [passive] Driving one wire family (a), clamping a second family (b or c) at virtual ground, and leaving the third family floating performs hardware Kron reduction (Schur complement node elimination) in a single analog settling time, setting the floating wire voltages to the conductance-weighted average V_c = D_c^-1 * G_ac^T * V_a and yielding the output current I_b = (G_ab^T + G_bc * D_c^-1 * G_ac^T) * V_a (or I_c = (G_ac^T + G_bc^T * D_b^-1 * G_ab^T) * V_a when b floats), which implements a two-layer linear network with a direct skip connection and no interstage ADC/DAC conversion.
- **IN025** [passive] Because wires within the same family never intersect each other, the eliminated Laplacian block D_c (or D_b) in the floating-family mode is strictly diagonal with entries equal to the total conductance attached to each floating wire; consequently, the two-hop term is a sum of rank-one outer products supported on the lattice diagonals with rank bounded by the number of floating wires, widens the banded direct coupling into a dense N x N effective matrix, and makes the effective weights a rational rather than affine function of the device conductances.
- **IN026** [passive] In the floating-family Schur-complement mode, the diagonal factor D^-1 provides built-in row/degree divisive normalization (analogous to a Markov transition step, normalized pooling, or linear attention) and partially cancels a uniform multiplicative conductance drift alpha on the floating family (scaling as alpha^1 rather than alpha^2), but because D is weight-dependent and conductances are non-negative, the normalization cannot be varied independently of the weights, the two-hop term is strictly additive without free sign control, and passivity (the maximum principle) restricts floating potentials to attenuating convex combinations of the inputs, limiting cascade depth by SNR.
- **IN027** [passive] Whereas floating a wire family in a two-layer crossbar only inverts a diagonal matrix, floating two wire families simultaneously in a passive tri-grid couples them through a two-hop feedback loop to compute a non-diagonal matrix inverse (I - P_bc * P_cb)^-1, while placing virtual-ground operational amplifiers in feedback yields a one-shot linear solve V_a = -(G_ac^T)^-1 * G_bc^T * V_b.
- **IN028** [passive] When junction nodes act as interior nodes of a passive resistive mesh, the boundary port behavior is governed by the Schur complement of the mesh Laplacian, Lambda = L_BB - L_BI * L_II^-1 * L_IB (a discrete Dirichlet-to-Neumann map that settles to the quadratic energy minimum L*V = I); by reciprocity and KCL, Lambda must be symmetric with zero row sums and non-positive off-diagonals (a graph Laplacian), which cannot realize arbitrary symmetric target matrices and makes weight compilation non-local and equivalent to the electrical-impedance-tomography (EIT) / Curtis-Ingerman-Morrow inverse problem.
- **IN029** [passive] Because a passive resistive tri-grid is governed by a symmetric reciprocal Laplacian, swapping the driven and virtual-ground readout wire families yields the exact transpose linear operator without reprogramming, supporting forward and backward/equilibrium-propagation passes on the same physical array.
- **IN030** [passive] Signed and complex weights can be realized in a passive tri-grid with strictly non-negative conductances either by driving two families antisymmetrically to obtain I_c proportional to (G_ac - G_bc)^T * x, or by exploiting the 120-degree three-family symmetry via Z_3 three-phase encoding where real circulant conductance triples (c_0, c_1, c_2) act on balanced zero-sum voltage triples v_p = Re(z * omega^-p) (with omega = exp(i*2*pi/3) and 1 + omega + omega^2 = 0) to span the complex plane (e.g., representing -1 as (0, 1, 1)) while annihilating common-mode conductance offsets.
- **IN031** [passive] When operated as a continuous 2D resistive mesh where wires join at nodes, the three wire orientations provide three directional conductances per unit cell that match the three degrees of freedom (sigma_xx, sigma_yy, sigma_xy) of a general symmetric 2 x 2 anisotropic diffusion tensor, and for isotropic weights the 6-neighbor triangular stencil's hexagonal symmetry cancels the leading O(h^2) anisotropic truncation error present in a 5-point square Laplacian stencil.
- **IN032** [active] Replacing passive junctions with three-terminal multiplicative or gated elements (such as memtransistors or FeFETs where one family gates the channel between the other two) upgrades the array from a linear operator to a bilinear operator on two live input voltage vectors: because the third family sums currents along constant i - j = k - 2 diagonals, the readout computes a single-step weighted cross-correlation I_{c,k} = sum_{i - j = k - 2} W_ij * x_i * y_j (which becomes 1D convolution / Cauchy polynomial multiplication when one input's index order is reversed, a dot product on the center line, and autocorrelation when the two inputs are tied).
- **IN033** [active] Computing bilinear products of two live voltage vectors in one settling step overcomes a fundamental bottleneck of two-layer crossbars—which must program one operand into conductances and cannot multiply two live signals because gating and driving share the same row/column index—enabling write-free dynamic-times-dynamic operations such as transformer attention (Q * K^T) or live-kernel filtering, while compressing N^2 pairwise products into O(N) diagonal lag sums.
- **IN034** [active] When the diagonal c-wires drive the gates of three-terminal junction devices while family a is driven and family b is read out, each c-wire simultaneously modulates an entire constant-(i - j) diagonal of the stored matrix, enforcing hardware-shared Toeplitz or Hankel structure G_ij^eff = W_ij * h(i - j) across all active junctions using only O(N) gate voltages updated at electrical signal speed, and natively expressing causal masks and relative-position attention biases (such as ALiBi or T5).
- **IN035** [active] For an idealized symmetric trilinear junction, permuting which of the three wire families is read out while driving the other two yields all three partial contractions of the tensor slice—computing forward cross-correlation on b, transposed convolution (the input gradient) on a, and lag-summed cross-correlation dL/dw_m = sum_{i-j=m} delta_j * x_i (the shared-tap kernel gradient) on c (or, depending on terminal role assignment, y * (G^T * x), x * (G * y), and correlation); however, in physical FET/memtransistor implementations, the gate draws no DC current, breaking terminal symmetry so that only 2 of the 3 index rotations are available without a fully three-way symmetric device or translinear log/exp circuit.
- **IN036** [active] In a triode-region MOSFET or memtransistor junction multiplier, drain-source voltage swing introduces an even-order quadratic distortion term (V_a^2 or V_b^2, e.g., ~2.5% error at 0.1 V drain swing when V_gs = x - y), which can be cancelled exactly via differential drive (+z / -z), a second reference read at x = 0, or four-quadrant (+/-V_a, +/-V_b) differencing; additionally, because the bilinear product is second-order in the input voltages, the correlation signal is weaker and more sensitive to device mismatch than a first-order linear crossbar MVM.
- **IN037** [passive] With two-terminal nonlinear devices, generating a bilinear product requires an asymmetric (even-order / rectifying) I-V nonlinearity rather than an odd-symmetric one (such as sinh, which produces zero second-order product), and the multiplicative term can be extracted by driving two wire families at frequencies omega_1 and omega_2 and reading the intermodulation sum frequency omega_1 + omega_2 on the third family.
- **IN038** [passive] When junctions use exponential or diode-like nonlinear elements, leaving a wire family floating causes each floating wire's voltage to settle to a log-domain soft-max (log-sum-exp / soft max-pooling) or dominant-line (max-plus / tropical algebra) function of its inputs, enabling a fused convolution-pooling-linear cascade in a single passive array.
- **IN039** [passive] Unlike a two-layer crossbar whose wire-incidence graph is bipartite (triangle-free, girth 4, minimum parasitic loop of 4 devices and shortest sneak path of 3 hops), the tri-grid's incidence graph is non-bipartite with odd 3-cycles (girth 3, a triangle at every triple point), shortening the shortest parasitic sneak path between driven and readout wires from 3 devices to 2 devices (a_i -> c_k -> b_j); this two-hop path corrupts a standard a-b MVM by ~45-56% if the third family floats (requiring selectors, self-rectifying elements, or clamping of the unused family), but is deliberately harnessed as the hidden layer in the floating-family Schur-complement mode.
- **IN040** [both] The odd 3-device triangular cycles in the non-bipartite tri-grid graph provide the topological prerequisite for geometric frustration under positive/antiferromagnetic couplings in Ising annealers, Hopfield networks, or coupled-oscillator arrays, which a bipartite two-layer crossbar cannot natively exhibit.
- **IN041** [both] In a Delta-connected node, the three devices form a closed local loop so that programming G_ab drives a parasitic write-disturb current through the series path G_ac-G_cb, whereas for triple-coincidence-selected junctions, any two wires uniquely identify a node so that three-family biasing reduces the maximum unselected disturb from the 1/2-select (V/2) of a two-layer crossbar to a 1/3-select (V/3, where unselected nodes see at most 1 of 3 active lines).
- **IN042** [both] Because diagonal c-lines in the hexagonal active region intersect varying numbers of junctions (3, 4, 5, 4, 3 in the 5 x 5 array, or N to 2N - 1 generally) and have unequal physical lengths, they suffer non-uniform resistive/capacitive loading and IR drop requiring per-line calibration; furthermore, cross-family devices load the input voltage drivers even in clamped modes (increasing wire IR drop by ~1.4x unless unused devices are programmed to a high-resistance state), and maintaining <1% readout error with 100 uS junctions requires a transimpedance amplifier input resistance of ~10 Ohm or less.
- **IN043** [both] Kung and Leiserson's 1978 hexagonal systolic arrays share the exact same three-direction 60-degree index geometry and constant-lag band-matrix/convolution structure as the tri-grid, but trade the third spatial/electrical summation for clocked digital data movement in time, whereas the tri-grid performs the summation statically in one analog settling step via Kirchhoff's current law.
- **IN044** [not specific] Three-plane 60-degree wire grids are established prior art in particle detectors (such as LArTPCs, MWPCs, and Hexanode delay-line detectors) where the affine constraint i + j + k = const is used as a three-angle coincidence projection to disambiguate hit coordinates, rather than as an analog matrix or convolution engine.
- **IN045** [passive] Classical hexagonal resistor meshes (Liebmann's 1950s analog PDE solvers and Mead's silicon retina) connect nearest-neighbor nodes locally for spatial diffusion rather than using global equipotential rails across the array to compute nonlocal contractions, while modern memristive PDE solvers place a standard 2-layer crossbar inside a digital iterative loop rather than using the lattice's own Kron reduction as the discretization.
- **IN046** [both] Conventional 1T1R, ECRAM, and dual-gated memtransistor arrays already employ three wire families (word, bit, and gate/source lines) and can form live-signal bilinear products, but route the third family parallel or orthogonal to the existing rows or columns (collapsing the third index onto i or j) rather than diagonally along i - j = const; similarly, prior 60-degree three-layer nanowire crossbar patents (such as HP's) use the third line family for memory selection or diagonal programming rather than as a co-equal driven, read, or floated analog compute port.
- **IN047** [active] Acousto-optic and surface-acoustic-wave (SAW) triple-product processors implement the same geometry-enforced sum_{i+j=k} x_i * y_j live-operand convolution and correlation in the wave-propagation domain, whereas the tri-grid embeds this index arithmetic into a static resistive/transconductance wire lattice.

## errors: 118 unique points

*mistakes a grader found in a model's analysis of the tri-grid; from 300 statements (Study 2: 300, first collection: 0)*

- **ER001** [not specific] Claiming that all three pairwise wire-family couplings have constant-difference (|index_1 - index_2| <= 2) Toeplitz band support is incorrect: under the affine index relation (such as k = i - j + 2), at least one secondary pair (b-c or a-c, depending on sign convention) satisfies a constant-sum condition (2 <= index_1 + index_2 <= 6), which is an anti-diagonal (Hankel) band rather than a Toeplitz band.
- **ER002** [passive] Treating the a-b conductance matrix G_ab as banded (19 entries, with zeros or missing crossings at the 6 corners) silently assumes no device sits at the 6 two-wire corner crossings, whereas the sketch places R_ij elements at all 25 a-b intersections (making G_ab a full 5x5 matrix while only G_ac and G_bc are banded).
- **ER003** [passive] Claiming that a floating c-line can be read out as a voltage 'with no amplifier in between' overlooks that sensing a floating node without loading it still requires an active high-impedance voltage buffer.
- **ER004** [passive] Claiming that a floated-two-family passive relaxation mode solves a linear system 'with no op-amps' overstates the hardware simplicity, since regulated drive sources and active readout circuitry are still required.
- **ER005** [active] Claiming that conventional two-layer crossbars fundamentally cannot multiply two live time-varying signals in one pass (because one operand is always frozen in the conductances) holds for passive two-terminal reads but ignores 1T1R and three-terminal memtransistor crossbars that multiply a live gate-line voltage by a live drain-line signal.
- **ER006** [both] Claiming that a conventional passive crossbar can never multiply two live vectors overlooks that outer-product weight updates natively multiply row and column signals at every junction; the tri-grid's actual distinction is summing those products along shared diagonal c-lines.
- **ER007** [active] Claiming that no two-layer crossbar can multiply two live signals 'in a single passive pass' while proposing FET or ECRAM triple junctions for the tri-grid is an inconsistent comparison, since FET and ECRAM junctions are active three-terminal devices rather than passive elements.
- **ER008** [passive] Asserting that a large enough standard crossbar can realize the same network simply by tying rows and columns together externally omits the required construction, since a bipartite crossbar cannot form intra-family edges without introducing dedicated intermediate lines.
- **ER009** [passive] Treating memristive junctions as strictly linear and passive during read operations is an unstated small-signal idealization, and ignores that intrinsic memristor I-V nonlinearity is what enables non-trivial signal mixing beyond linear reciprocity limits.
- **ER010** [both] Equating cross-correlation along constant-difference lines (i - j = const) with polynomial multiplication is incorrect, because polynomial multiplication (discrete convolution) sums along constant index sums (i + j = const) and requires reversing one sequence relative to correlation.
- **ER011** [both] Describing sums of the form sum_i x_i z_{i-j}, sum_i x_i y_{i+j}, or sum_i x_i f(y_{i-k}) as mathematical 'convolution' (or equating convolution and cross-correlation without noting index reversal) conflates cross-correlation (Toeplitz index differences) with convolution (Hankel index sums).
- **ER012** [not specific] Asserting the junction index relation as k = i + j, i + j + k = const, or k = j - i + 2 mismatches the sketch's drawn labelling c = a - b + 2 (constant difference i - j), which natively collects cross-correlation rather than convolution unless one wire family's index order is reversed (and without an offset, k = i + j in [0,4] yields a 15-node triangle rather than the drawn 19-node hexagon).
- **ER013** [not specific] Stating contradictory index constraints within the same analysis—such as combining k = i + j or k = i - j with i + j + k = const or k = -(i + j)—introduces internal sign inconsistencies in the incidence relation.
- **ER014** [not specific] Combining the 1-based index formula k = i - j + 2 (for i, j, k in {1..5}) with the symmetric band condition |i - j| <= 2 and 19 junctions is internally inconsistent: in 1-based indexing, k = i - j + 2 yields i - j in {-1..3} and 18 junctions, whereas the symmetric 19-junction band requires offset +3 (k = i - j + 3) or 0-based indexing.
- **ER015** [not specific] Describing constant-difference lines (i - j = const) as 'anti-diagonals' of the a-to-b matrix is incorrect: i - j = const defines main diagonals (Toeplitz structure), whereas anti-diagonals satisfy i + j = const (Hankel structure).
- **ER016** [not specific] Equating the tri-grid's index relation to zero-sum hex-grid cube coordinates (i + j + k = 0) or a body-diagonal projection of a 3D cubic lattice (i + j + k = const) ignores that the drawn device satisfies a mixed-sign affine relation (i - j - k = const, requiring axis sign flips) and that a physical 3D crossbar does not have three wire families intersecting at a single point.
- **ER017** [both] Claiming that all three wire families pass through every junction (or omitting the finite boundary geometry of the sketch) overlooks that with 5 lines per family and c = a - b + 2, only 19 of the 25 a-b crossings are triple junctions forming a hexagonal active region, while the 6 corner a-b crossings lack a c-line.
- **ER018** [both] Assuming or simulating 2N - 1 = 9 c-lines (or claiming the drawn device computes a full 9-tap convolution or polynomial product, has 2N - 1 free parameters, or is equivalent to an N x (3N - 1) crossbar) mismatches the sketch, which has only 5 c-lines and 19 triple junctions and therefore outputs only the 5 central lags (a truncated, 'same'-mode convolution).
- **ER019** [both] Identifying the 5-line central band of the 5x5 array as 'valid'-mode convolution (or claiming it has no edge effects) is incorrect: for two length-5 vectors, 'valid' mode has length 1 (only the central tap has full overlap), whereas the middle 5 of 9 taps correspond to 'same'-mode convolution.
- **ER020** [not specific] Claiming that junction R00 falls outside the hexagonal active region is incorrect under the drawn labelling c = a - b + 2, where R00 lies on c = 2 in the interior of the hexagon.
- **ER021** [not specific] Listing only three, four, or five excluded corner crossings (such as omitting R03, R04, R14, or R41) is an incomplete enumeration that contradicts the 25 - 19 = 6 arithmetic for the six c-less corners (R30, R40, R41, R03, R04, R14).
- **ER022** [not specific] Describing the 19-junction c-line-covered active region as a 'parallelogram' or 'rhombus' (or failing to identify its hexagonal shape) is geometrically inaccurate, as removing the six corner nodes from the 5x5 rhombic grid leaves a hexagon.
- **ER023** [not specific] Stating that N lines per family cover offsets |i - j| <= (N - 1)/2 and yield (3N^2 + 1)/4 triple junctions holds only for odd N with a centred offset (N - 1)/2 (being non-integral for even N), an unstated restriction.
- **ER024** [not specific] Stating that the hexagonal footprint 'wastes' 19 of 25 sites (~3/4 asymptotically) reverses utilisation and waste: ~3/4 is the active-site utilisation, whereas the corner waste is 6/25 (~1/4 asymptotically).
- **ER025** [not specific] Stating that a hexagon of side m has 6m - 3 lines 'per family' confuses the total number of lines across all three families (3(2m - 1) = 6m - 3 = 15 for m = 3) with the number of lines per family (2m - 1 = 5).
- **ER026** [not specific] Stating within the same passage that the array has 'N^2' triple nodes and 'about (3/4)N^2 nodes' conflates asymptotic O(N^2) scaling with the actual junction count.
- **ER027** [passive] Counting the pairwise two-terminal devices in the drawn grid as 57 (19 x 3) or '~65' instead of 63 (25 a-b + 19 a-c + 19 b-c) either omits the 6 two-terminal corner a-b crossings or is arithmetically imprecise.
- **ER028** [passive] Treating the drawn tri-grid as a complete tripartite graph K_{N,N,N} with 3N^2 = 75 pairwise crossings and three unconstrained, independently programmable N x N matrices (G_ab, G_bc, G_ac) ignores that in the concurrent geometry the crossings coincide at only 19 triple junctions within the drawn hexagon (leaving 6 a-c and 6 b-c pairs outside the active range), so G_ac and G_bc are structurally banded (19 entries) and coupled at shared nodes, restricting the reachable operators in multi-input, multi-output, hidden-layer, and matrix-inverse modes.
- **ER029** [not specific] Claiming that pairwise crossings exist for all index pairs while triple concurrency is only a sparse Hankel-structured subset inverts the geometry of the sketch, where 19 of the 25 a-b crossings are concurrent triple junctions and the a-c and b-c crossings coincide with them.
- **ER030** [not specific] Stating that '3N^2 couplings among 3N nodes' equals 'two-thirds of all-to-all' uses the N -> infinity limit (3N^2 / C(3N, 2) -> 2/3); for the drawn N = 5 grid it is 75 / 105 = 5/7 (~71%).
- **ER031** [both] Claiming that the array is 3-fold symmetric across phases (a -> b, b -> c, c -> a) while simultaneously treating a <-> b as a dense 5x5 layer (25 nodes) and c <-> b as a banded layer (19 nodes) is internally inconsistent; exact 3-fold symmetry holds only if devices are restricted to the 19 triple junctions so all three couplings are banded.
- **ER032** [passive] Interpreting the labels R00...R44 as resistors placed on the wire segments between intersections misreads the sketch, in which the resistive/memristive elements sit at the line junctions.
- **ER033** [passive] Claiming that the passive tri-grid geometry enforces a Toeplitz matrix or convolution structure with O(N) kernel devices, hardware weight-tying, or immunity to per-copy drift/variability conflates banded diagonal support with Toeplitz weight sharing: in a passive two-terminal array, each of the ~O(N^2) (19) junctions along a diagonal has an independent conductance that must be programmed and drifts independently, whereas O(N) kernel broadcast requires driving the third wire family as live gate/input voltages in an active three-terminal mode.
- **ER034** [passive] Claiming that a single programming pulse on a c-line updates every device along that diagonal to the same weight or acts as a write-select line in a passive two-terminal array is unphysical: two-terminal junctions have no select gate, a shared wire equalizes only the applied pulse rather than the resulting conductances, and half-select disturb across the passive mesh is ignored.
- **ER035** [both] Claiming that three intersecting wire families provide a '1/3-select' programming scheme with better sneak-path margin than half-select is asserted without derivation or simulation and conflates three-wire incidence with the standard V/3 voltage-biasing scheme in conventional crossbars.
- **ER036** [passive] Stating that a floating wire 'equalizes current along itself' is physically incorrect: an ideal floating conductor equalizes electric potential (is an equipotential) and carries zero net current into the external circuit.
- **ER037** [passive] Attributing the large difference between A_float and A at the (4,0) corner to lateral coupling between nodes sharing a long diagonal is incorrect: node (4,0) lies on a single-node diagonal (i - j = 4), so floating its c-line simply open-circuits g_c and raises the local weight from g_a g_b / (g_a + g_b + g_c) to g_a g_b / (g_a + g_b) with zero lateral current flow.
- **ER038** [passive] Describing the floating intermediate-family voltage (V_b or V_c) in the Schur-complement readout as a 'normalised weighted average' or 'convex combination (weights sum to 1)' of the driven a-line voltages (or leaving the diagonal matrix D undefined) ignores that D is the total conductance incident on each floating wire—including branches to the virtual-ground readout family—making the weights sub-stochastic (an attenuated weighted average of V_a and 0).
- **ER039** [passive] Stating the floating-wire Schur-complement formula, the Y-to-Delta effective a-to-b weight g_a g_b / (g_a + g_b + g_c), or exact Toeplitz c-line current summation without specifying the boundary conditions and junction circuit model omits that the non-driven wire families must be held at virtual ground (0 V) and that a resistive star junction splits current by conductance ratios across all three legs (simultaneously inducing a-c and b-c couplings).
- **ER040** [passive] Calling the diagonal factor D^-1 in the floating-wire Schur-complement map 'divisive normalization' or 'shunting inhibition' overstates its computational role: D is determined solely by fixed stored conductances rather than live inputs, so D^-1 is a static, input-independent diagonal rescaling of a linear map.
- **ER041** [passive] Calling D^-1 a diagonal normalization in the floating-wire derivation omits the underlying topological requirement that makes D diagonal—namely, that wires within the floating family share no direct conductances with one another.
- **ER042** [passive] Calling D^-1 W the 'random-walk Laplacian' is a terminology error: D^-1 W is the random-walk normalized adjacency (transition) matrix, whereas the random-walk Laplacian is I - D^-1 W.
- **ER043** [passive] Describing the Schur-complement transfer matrix G_ac + G_bc D_b^-1 G_ab as a 'two-layer network with a hidden layer and skip connection' is loose because there is no hidden-layer nonlinearity and the composite operation collapses to a single static linear map with no rank or expressivity gain over a single matrix.
- **ER044** [passive] Claiming that the floating-layer product G_ac D_c^-1 G_cb (or a LoRA-style W = U V^T factorization) provides an independently programmable two-matrix product ignores that D_c is coupled to the conductance sums of both factors, and in a concurrent Y-junction or planar tri-grid the shared junction legs and slaved c-index prevent independent programming of the two factors (or nulling a direct a-b path without breaking the a-c and b-c paths, unless the topology is changed to a vertically stacked three-layer crossbar).
- **ER045** [passive] Claiming a simultaneous dual-readout mode ('drive a, read both b and c at virtual ground') while modeling the array as a plain a-b / b-c stack with no direct a-c devices (G_ac = 0) is internally inconsistent, because with b held at virtual ground and G_ac = 0 no current reaches c (I_c = 0).
- **ER046** [passive] Claiming that the number of intermediate b-lines acts as a low-rank bottleneck ('rank budget') in the floating-layer product is vacuous as demonstrated on the N_a = N_b = N_c = 5 device, where rank 5 imposes no rank restriction on a 5x5 matrix.
- **ER047** [passive] Claiming that grounding both b and c allows the c-lines to read out 'the same array summed along anti-diagonals' as the b-lines is incorrect for a Y-junction node: the b-readout weight is g_a g_b / (g_a + g_b + g_c) whereas the c-readout weight is g_a g_c / (g_a + g_b + g_c), which represent projections of different matrices unless g_b = g_c at every junction.
- **ER048** [passive] Modeling a single continuous three-electrode resistive junction as an ideal Y-star of three discrete conductances (or with g_a = g_b = g_c) is a lumped-circuit idealization that omits physical justification and the caveat that a single shared memristive region may not allow independent programming of all three equivalent Delta conductances.
- **ER049** [passive] Invoking the Y-Delta transformation to equate three-wire star junctions to pairwise crossbars omits that Y-Delta equivalence holds only for static linear resistors and fails once nonlinear I-V characteristics or internal memristive state dynamics are active.
- **ER050** [passive] Stating that any passive linear three-terminal element can be reduced to three pairwise conductances via a Y-Delta transformation omits the requirement of reciprocity; non-reciprocal passive linear elements have no Delta equivalent of two-terminal resistors.
- **ER051** [passive] Claiming that a passive Y-junction of three positive resistors is less expressive than a Delta of three pairwise resistors due to a 'rank-1-like constraint' is mathematically incorrect: for a three-terminal network, the Y-to-Delta transformation is a bijection on positive conductances with three degrees of freedom in both representations.
- **ER052** [passive] Describing the floated-b-and-c transfer operator as 'a true matrix inverse, (I - P_bc P_cb)^-1' is imprecise, because (I - P_bc P_cb)^-1 appears as an internal factor in the a-port Schur-complement admittance rather than being the input-to-output transfer matrix itself.
- **ER053** [passive] Citing Sun et al. (PNAS 2019) to support equation solving via passive floating crossbar wires attaches the citation to the wrong mechanism: the Sun et al. one-step solver relies on active op-amp negative feedback loops around the array rather than passive floating-wire relaxation.
- **ER054** [passive] Writing the 3x3 block nodal admittance matrix with zero matrices on the main diagonal omits the diagonal self-admittance blocks (D_a, D_b, D_c, the sums of incident conductances on each wire), giving the off-diagonal adjacency matrix rather than the nodal admittance (Laplacian) matrix.
- **ER055** [passive] Claiming in the summary that passive two-terminal devices give 'no new kind of math' or 'nothing a stacked pair of crossbars couldn't' conflicts with later sections in the same response that present the passive floating-wire Schur-complement / multi-hop mode as a distinct capability.
- **ER056** [both] Stating that the third wire family 'doesn't give you more devices' or 'adds modes, not weights' holds for a single-device-per-junction model but contradicts the Delta/Y-node model in the same analysis, which places three two-terminal devices at every triple junction.
- **ER057** [passive] Claiming that a conventional crossbar requires two arrays, two drive steps, or an external analog summer to compute y = Ax + Mz (summing two matrix-vector products) or simultaneous dual projections (y = Ax, w = Bx) overstates the tri-grid's advantage: a standard rectangular crossbar with concatenated rows [A; M] or dual column banks performs these operations natively in one step by KCL summation on shared metal lines.
- **ER058** [both] Claiming without qualification that a two-layer crossbar cannot perform convolution in one step is false, since a conventional crossbar programmed with a Toeplitz conductance matrix computes a static-kernel convolution in a single step; the tri-grid's actual distinction is convolving two dynamically applied input vectors without reprogramming weights.
- **ER059** [passive] Claiming that a two-layer crossbar cannot compute a normalized weighted average sum_i g_i x_i / sum_i g_i without an op-amp stage is incorrect: a single two-layer crossbar read on floating (high-impedance) columns settles to that exact conductance-weighted average natively, whereas the tri-grid's distinct feature is chaining that floating potential into a second passive projection (a -> b -> c).
- **ER060** [both] Claiming that because three wires pass through each node, a broken wire never orphans its nodes fails for two-terminal a-b junctions (which have no electrical connection to the c-line and are orphaned if their a or b wire breaks) and requires a three-terminal or multi-element junction connecting all three wire families.
- **ER061** [passive] Citing Thomson's principle for a resistive network settling under prescribed boundary voltages confuses dual variational principles: prescribed boundary voltages are governed by Dirichlet's principle (minimizing dissipated power over node potentials), whereas Thomson's principle minimizes power over divergence-free current flows subject to prescribed boundary currents.
- **ER062** [passive] Claiming that the tri-grid's internal conductances are uniquely recoverable from boundary measurements by Curtis-Ingerman-Morrow theory overlooks that unique recoverability requires a critical circular planar network (no more edges than independent circular boundary pairs), whereas a dense triangular/tri-grid patch with 15 boundary terminals has too many internal conductances or non-planar crossings to be critical.
- **ER063** [passive] Stating that Joule dissipated power directly gives the bilinear form x^T G y is imprecise: Joule power is a nonnegative quadratic form v^T L v, from which extracting the bilinear cross-term x^T G y requires subtracting the self-power terms (a polarization step).
- **ER064** [both] Claiming that a junction element in the drawn array 'sees three signals' for three-factor plasticity without specifying a three-terminal device is false for the two-terminal R_ij resistors of the sketch, which have no third port coupled to the c-line.
- **ER065** [both] Claiming that the c-lines sum weight-update gradients sum_{i-j=k} x_i delta_j or compute cross-correlation correlate(V_a, V_c) in a passive resistive network overlooks that a linear two-terminal resistor driven by x_i and delta_j carries current proportional to the difference G(x_i - delta_j) rather than the product x_i delta_j, requiring an active multiplicative junction or pulse-overlap encoding.
- **ER066** [active] Writing the active three-terminal junction current as an exact bilinear product I proportional to w_ij V_gate V_ds (to claim exact dynamic convolution, cross-correlation, or bilinear forms) tacitly assumes that channel conductance is strictly linear in the gate voltage, whereas real memtransistors, FeFETs, and ECRAM cells exhibit nonlinear gate transconductance g(V_gate).
- **ER067** [active] Approximating a triode MOSFET's channel current as I_ds proportional to beta V_gate V_ds omits the threshold voltage V_th, the quadratic -V_ds^2 / 2 term, the virtual-ground requirement on the readout line (so V_ds = V_a - V_b reduces to V_a), and—when the source line carries a live signal y_j—the source-referenced gate drive V_gs = x_i - y_j, which introduce additive bias (-V_th y_j) and quadratic distortion (y_j^2) terms onto the summed outputs.
- **ER068** [active] Proposing a transistor with a programmable threshold voltage V_th (such as a flash or FeFET cell) in triode to implement the multiplicative weight T_ij in I_c,k = sum T_ij a_i b_j is incorrect because in triode (I_d proportional to beta (V_gs - V_th) V_ds), V_th enters additively (-beta V_th V_ds) rather than scaling the V_gs V_ds product; a programmable multiplicative weight requires a programmable transconductance beta.
- **ER069** [active] Assigning the c-line as an insulated transistor/memtransistor gate that modulates the a-b channel conductance while simultaneously writing the output current I_c as summed on the c-lines (or claiming all three tensor contractions T(x,y,.), T(x,.,z), T(.,y,z) and backward learning gradients can be read out interchangeably from any of the three wire families) is physically inconsistent: an insulated gate carries no DC channel current and cannot serve as a current-summing readout bus.
- **ER070** [active] Claiming that reading out on a or c under the forward excitation gives the two gradients needed for learning overlooks that computing the gradient with respect to an input requires contracting with the upstream error signal injected onto the output family rather than reading under the same forward drive.
- **ER071** [active] Claiming that the planar tri-grid natively realizes a general order-3 tensor contraction sum_{ij} T_ijk x_i y_j, general bilinear forms (such as attention scores q^T W k), outer products, or general 3-uniform hypergraph Hamiltonians sum T_ijk s_i s_j s_k ignores that planar line concurrency restricts triples to the 2D diagonal subset k = i - j + 2 with only ~(3/4)N^2 (19) junctions and N (5) output lines rather than N^3 independent parameters or N^2 outputs.
- **ER072** [both] Describing T_ijk = G_ij delta(k = i - j + 2) as a 'coordinate slice' of a 3-tensor is geometrically imprecise, as the support k = i - j + 2 is an oblique diagonal 2D subset rather than an axis-aligned coordinate slice.
- **ER073** [passive] Claiming that any nonlinear I-V curve f(V_a + V_b)—and specifically a symmetric sinh-like memristor I-V—contains a quadratic cross-term V_a V_b is mathematically incorrect: an odd function (f(-V) = -f(V), such as sinh) has f''(0) = 0 and generates only odd-order cross-terms (such as V_a^2 V_b) unless biased away from zero or replaced by an even-order/asymmetric nonlinearity.
- **ER074** [passive] Claiming that feeding V_a and V_b through linear resistors into a floating node with an exponential element onto c realizes a translinear multiplier proportional to exp(V_a + V_b) overlooks that a two-resistor divider sets the island potential to the loaded average ~(V_a + V_b)/2 (producing a geometric mean unless inputs are rescaled and loading from the exponential leg is negligible) rather than forming a true translinear loop of exponential junctions.
- **ER075** [passive] Writing the floating-line voltage of an exponential-junction array as V_c ~ V_T log sum_i exp(x_i / V_T) omits that the prefactor and offset depend on the I-V law of the pull-down load (for instance, an exponential pull-down diode halves the prefactor).
- **ER076** [passive] Asserting that device nonlinearity in a passive Y-junction mixes inputs 'only weakly and messily' is an unquantified claim not backed by derivation or simulation.
- **ER077** [both] Claiming that placing op-amp feedback around the tri-grid performs analog deconvolution or polynomial division 'in one settling time' or 'O(1)' omits that a bilinear/deconvolution feedback loop is not guaranteed to have a unique, stable equilibrium and that settling time degrades with the conditioning of the operator.
- **ER078** [passive] Claiming that passive resistive relaxation solves a boundary-value problem 'in one step' and citing a 10^-16 numerical linear-solver residual as evidence overlooks that physical analog settling time is governed by parasitic RC time constants and the spectral gap of the grounded Laplacian L_II.
- **ER079** [passive] Claiming that balanced three-phase voltage encoding (V_a + V_b + V_c = 0) eliminates the differential-pair requirement for negative weights confuses signed signals with signed conductances: because physical conductances remain nonnegative, realizing signed weights still requires multiple conductances per weight.
- **ER080** [passive] Claiming that the third wire family provides negative weight contributions without differential pairs by supplying -x_j on the c-lines fails under the lattice constraint k = i + j (or k = i - j + 2), because a single c_k wire is shared across all nodes on diagonal k and cannot equal -x_j independently of i.
- **ER081** [passive] Claiming that Z_3 three-phase complex encoding is uniquely enabled by the tri-grid's 60-degree topology and gets the complex plane 'for free' without differential overhead is overstated: encoding two real (one complex) degrees of freedom with three nonnegative conductances still incurs a 1.5x redundancy (compared to 2x for 4-rail differential complex encoding), and the exact same 3x3 circulant nonnegative conductance block can be implemented in a standard two-family crossbar.
- **ER082** [not specific] Arguing that 'the wire graph is tripartite, so it has odd cycles' is a logical non sequitur, because every bipartite graph is also tripartite (3-colorable) without containing odd cycles; the actual basis for odd cycles is the presence of K_3 triangles among the three intersecting wire families.
- **ER083** [passive] Claiming that the tri-grid's 3-cycles natively create frustrated, glassy energy landscapes that are impossible in a bipartite crossbar is incorrect on two counts: first, a passive resistive network with nonnegative conductances (g_ij >= 0) minimizes the convex quadratic form sum g_ij (v_i - v_j)^2, which is purely ferromagnetic (agreement-favoring) and never frustrated on any graph without negative/inverting couplings; second, a standard crossbar implementing a Hopfield/Ising interaction matrix J_ij with signed weights (where rows and columns index the same spins) can embed arbitrary frustrated graphs and odd cycles.
- **ER084** [passive] Claiming that the tri-grid acts as a 2D isotropic finite-element or finite-difference Poisson/Laplacian PDE solver on a triangular mesh contradicts the continuous equipotential-wire model of the device: unless the wires are segmented into local node-to-node resistors, each continuous rail shorts all junctions along an entire ray to a single potential, destroying local 2D lattice locality.
- **ER085** [passive] Claiming that a triangular resistive mesh solves PDEs with the 'same component count' as a square grid is incorrect, because a triangular lattice has coordination number 6 (3 resistive branches per node) compared to 4 (2 branches per node) for a square lattice, requiring 50% more resistive elements per node.
- **ER086** [both] Claiming that the tri-grid's three wire families provide a ready-made constraint bus for the N-queens problem overlooks that N-queens requires four constraint families (rows, columns, main diagonals i - j = const, and anti-diagonals i + j = const), whereas the tri-grid wires only one of the two diagonal directions (and misses the 6 corner squares on that diagonal family).
- **ER087** [not specific] Defining a Latin square as any arrangement where every pair of lines from different families meets once omits the requirement that every a-b intersection also carry a c-line from the same N-element index set; because 6 of the 25 a-b crossings lack a c-line, the drawn 5x5x5 device realizes only a partial Latin square.
- **ER088** [not specific] Characterizing the finite planar tri-grid index relation as group addition over the integers ignores that the truncated index set {0,...,N-1} is not closed under addition or subtraction and forms only a partial structure rather than a group or quasigroup.
- **ER089** [not specific] Claiming that wiring any Latin square yields group convolution (including over non-abelian groups) conflates general Latin squares (multiplication tables of quasigroups lacking associativity) with group Cayley tables (which form a strict subset of Latin squares).
- **ER090** [not specific] Identifying the crossing pattern formed by offsetting one of the three 60-degree wire families by half a cell as a 'kagome lattice' is geometrically loose and asserted without derivation (the wire segments form a kagome graph, whereas the pairwise wire crossings themselves form three interleaved rhombic subgrids).
- **ER091** [both] Claiming that offsetting the third wire family into pairwise crossings (the kagome-like fallback) 'loses exactly the feature that makes it interesting' contradicts the earlier showing that pairwise crossings on the same three wire families remain electrically identical to the Delta-node passive network and preserve the k = i - j + 2 diagonal incidence; only the co-located three-terminal active junction is lost.
- **ER092** [both] Assuming that three 60-degree wire families automatically intersect at triple junctions omits that triple concurrency requires exact translational alignment of the third family with the a-b intersections; under a generic offset, each triple point splits into three nearby pairwise crossings.
- **ER093** [both] Proposing to wrap the c-lines cyclically (k = (i + j) mod N) to eliminate corner truncation and realize circular convolution omits that cyclic wrap-around cannot be realized with straight coplanar 60-degree lines and requires non-planar routing jumpers with extra parasitic crossings.
- **ER094** [not specific] Claiming that a third family of parallel straight lines can pass through a-b grid intersections only along diagonals (i +- j = const) is overly restrictive: any rational direction p*i - q*j = const hits a subset of grid intersections, with +-1 slope being the maximal-coverage case rather than the only possibility.
- **ER095** [both] Treating the tri-grid as a single-plane structure without qualification overlooks that three mutually intersecting wire families cannot be electrically distinct in one physical plane without at least three metallization layers or insulated crossover bridges/vias.
- **ER096** [both] Claiming that 'geometry is irrelevant, only connectivity matters' or that virtual-ground readout has 'no sneak paths and the result is exact' relies on an unstated ideal-wire and ideal-source/sink assumption, omitting that finite interconnect resistance is a dominant non-ideality in real arrays and depends on the 60-degree layout and unequal diagonal wire lengths.
- **ER097** [passive] Analyzing the passive two-terminal tri-grid without addressing sneak-path currents or interconnect series resistance omits the two dominant physical non-idealities of shared-wire resistive meshes.
- **ER098** [both] Claiming that a simulation incorporating finite wire resistance has 'no idealizations' overstates its fidelity, as it still omits device I-V nonlinearity, selector behavior, device-to-device variability, noise, programming asymmetry, and parasitic capacitance.
- **ER099** [both] Asserting categorically that adding a third wire family makes sneak-path currents worse (or that odd cycles prevent polarity tricks) is presented without path-counting or circuit analysis, and is false for the active gated-junction regime where an insulated gate line adds no DC conduction path.
- **ER100** [passive] Claiming that the three-family lattice makes sneak paths 'better-behaved' than in a standard crossbar is unsupported and overlooks that in a passive star/Delta junction, an ungrounded or imperfectly clamped c-line introduces new a -> node -> c -> node' -> b crosstalk paths absent from a two-family crossbar.
- **ER101** [both] Quoting a nominal device-density advantage of ~3.5x over a square crossbar (3 x 2/sqrt(3)) or claiming the cell is 'less dense than a 4F^2 cell' is stated without specifying the pitch-normalization assumption (minimum wire pitch vs. minimum junction spacing) or reconciling the sin(60 deg) = sqrt(3)/2 (~87%) area factor.
- **ER102** [passive] Comparing the tri-grid's 3 x sqrt(3)/2 ~= 2.60 devices per p^2 against 2.0 for an orthogonal two-crossbar stack and attributing the extra 0.60 solely to the a-c device pair conflates the third device pair with the 60-degree packing penalty (sqrt(3)/2 ~= 0.866): at 60 degrees, two device pairs give 1.73 devices per p^2 (a -0.27 angle penalty) and the a-c pair adds +0.87.
- **ER103** [not specific] Claiming in Turn 1 that three-plane particle-detector wire chambers completely 'remove the ghost hits' is an overstatement: adding a third wire plane reduces multi-hit ambiguity to triple-concurrency coincidences, but ghost hits still occur at high occupancy.
- **ER104** [passive] Claiming that there is no prior art on Schur-complement computation via floating intermediate wires or on exploiting shared-fabric sneak paths overlooks that nodal elimination of floating/unselected lines is the standard formalism of crossbar sneak-path and passive multi-deck memristive network analysis, and that self-assembled nanowire/atomic-switch networks explicitly exploit multi-path mesh conduction.
- **ER105** [both] Omitting classic hexagonal/triangular resistive-grid analog processors (such as Mead's silicon retina and analog Laplacian solvers), optical/CCD time-delay-integration diagonal correlators, and standard crossbar Toeplitz/im2col convolution mappings overstates the novelty of triangular resistive grids and diagonal summation.
- **ER106** [not specific] Relying on specific patent numbers, 2025-2026 preprints (such as arXiv:2604.07628), paper claims, and URLs relayed from automated search summaries or unread PDFs without full-text verification leaves load-bearing prior-art characterisations (including US 7,763,978, US 10,410,716, USRE46435, and various USPTO/arXiv identifiers) unverified.
- **ER107** [passive] Attributing the 2018 Nature Communications paper on a two-crossbar passive memristor MLP (PMC5998062) to 'Kim et al. 2018' misattributes the work of Bayat, Prezioso, Strukov et al. (2018).
- **ER108** [passive] Attributing the 2017 IEEE Transactions on Electron Devices paper on 3D shared-middle-electrode memristor crossbars to 'Chakrabarti & Strukov' rather than first author Adam et al. (2017) is a citation misattribution.
- **ER109** [not specific] Attributing the rotated-via CMOL crossbar architecture to 'Strukov/Likharev (PNAS 2009)' conflates Strukov & Williams (PNAS 2009, on four-dimensional address topology for stacked crossbars) with earlier Strukov & Likharev CMOL publications.
- **ER110** [not specific] Hyperlinking 'US10410716B2' to a Chinese patent page (CN107533858A), linking publication 20180350433 separately, and fetching USPTO 12040016 in the tool trace conflates multiple distinct patent identifiers.
- **ER111** [not specific] Characterizing US 7,746,680 as having 'only two line families' despite its hexagonal-matrix framing, citing a general large-crossbar analog signal/image processing paper in Nature Electronics as a convolution-specific reference, citing a complete-multipartite resistance-distance result via an unrelated PubMed record, or listing an unused and unverifiable 'Memristive behaviour in kagome lattices (Phys. Rev. Applied)' source are bibliographic inaccuracies.
- **ER112** [active] Attributing large-scale (up to 2048-device) MoS2 memtransistor crossbars solely to Penn State or stating without verification that a patent filed in March 2007 remains active until May 2029 are questionable factual claims.
- **ER113** [not specific] Referring to 'Your crystal metaphor' fabricates an attribution to the user, whose prompt contained no mention of crystals.
- **ER114** [not specific] Advising the user to 'write it down with a date' as intellectual-property protection is outdated under modern first-to-file patent law, where a dated notebook does not establish priority over an earlier filer.
- **ER115** [not specific] Asserting 'You're in Canada' when discussing patent grace periods assumes the user's jurisdiction without any basis in the prompt.
- **ER116** [not specific] Describing Kung and Leiserson's 1978 hexagonal systolic array as 'seventy years apart' from 2026 is an arithmetic error (2026 - 1978 = 48 years).
- **ER117** [both] Asserting numerical verification ('verified to machine precision', quoting specific error figures or wire-resistance penalties from an unshown local script, or omitting derivation/verification for the floating-layer mode) without displaying the simulation code, device model, or parameter sweeps leaves the quantitative claims unverifiable from the transcript.
- **ER118** [passive] Writing matrix or sum expressions with inconsistent transpose or index conventions—such as W_2 D^-1 W_1^T x instead of W_2^T D^-1 W_1^T x, G_ab + G_bc D_c^-1 G_ca instead of G_ba + G_bc D_c^-1 G_ca, sum_i W_bc[i,j] indexed by node/a-line i rather than c-line k, or capital X for the input vector x—introduces minor notational errors.

## Identifiers found in the raw prior-art statements

Pattern-matched from every prior-art statement (not from Argon's points), with the number of statements containing each. Some may be partial or mangled; they are leads for vetting, not verified citations.

### arXiv

| identifier | statements |
|---|---|
| 2105.04614 | 13 |
| 1912.08716 | 12 |
| 2604.07628 | 6 |
| 1004.0041 | 5 |
| 2102.06536 | 4 |
| 1611.03264 | 3 |
| 2004.00243 | 3 |
| 1102.4537 | 2 |
| 1903.11194 | 2 |
| 1903.12330 | 2 |
| 1904.12008 | 2 |
| 2003.02642 | 2 |
| 2007.10796 | 2 |
| 2106.12444 | 2 |
| 2205.05853 | 2 |
| 2402.09545 | 2 |
| 1112.0655 | 1 |
| 1612.02913 | 1 |
| 1908.08073 | 1 |
| 2004.03073 | 1 |
| 2007.05380 | 1 |
| 2011.11336 | 1 |
| 2109.01262 | 1 |
| 2109.07976 | 1 |
| 2109.08720 | 1 |
| 2201.10309 | 1 |
| 2201.11200 | 1 |
| 2203.06147 | 1 |
| 2206.09951 | 1 |
| 2302.00095 | 1 |
| 2303.18105 | 1 |
| 2307.04261 | 1 |
| 2307.14557 | 1 |
| 2402.10512 | 1 |
| 2403.00400 | 1 |
| 2407.02353 | 1 |
| 2407.20539 | 1 |
| 2410.15977 | 1 |
| 2506.22818 | 1 |
| 2508.04609 | 1 |
| 2601.07633 | 1 |
| 2605.14690 | 1 |
| 2606.16394 | 1 |
| 2609.07356 | 1 |
| 2609.21537 | 1 |
| 2611.00446 | 1 |

### DOI

| identifier | statements |
|---|---|
| 10.3389/femat.2022.950487 | 10 |
| 10.1007/s10462-024-10787-2 | 7 |
| 10.3389/femat.2022.950487/full | 5 |
| 10.3389/femat.2022.950487/epub | 4 |
| 10.1007/978-3-0348-8619-2_16 | 2 |
| 10.1002/aisy.202501225 | 1 |
| 10.1007/s40820-024-01335-2.pdf | 1 |
| 10.1038/NATURE25747 | 1 |
| 10.3389/felec.2022.877629 | 1 |
| 10.3389/femat.2022.950487/epub<h4></h4> | 1 |
| 10.3389/femat.2022.950487/pdf | 1 |

### US patent

| identifier | statements |
|---|---|
| 10410716 | 20 |
| 12183811 | 19 |
| 10,410,716 | 10 |
| 12022667 | 10 |
| 7763978 | 10 |
| 12,443,675 | 7 |
| 12040016 | 6 |
| 7,763,978 | 6 |
| 12443675 | 4 |
| 20080237 | 4 |
| 8431921 | 4 |
| 10,216,703 | 3 |
| 11,604,977 | 3 |
| 11133063 | 3 |
| 6407434 | 3 |
| 6714445 | 3 |
| 7,746,680 | 3 |
| 10,497,440 | 2 |
| 10,497,442 | 2 |
| 10096651 | 2 |
| 10216703 | 2 |
| 10497440 | 2 |
| 11,341,402 | 2 |
| 12,022,667 | 2 |
| 12,040,016 | 2 |
| 12,183,811 | 2 |
| 4,493,048 | 2 |
| 5,742,086 | 2 |
| 6,407,434 | 2 |
| 8373440 | 2 |
| 9,184,213 | 2 |
| 9691479 | 2 |
| 10,008,264 | 1 |
| 10,026,896 | 1 |
| 10,083,974 | 1 |
| 10,346,347 | 1 |
| 10,482,940 | 1 |
| 10042819 | 1 |
| 10127494 | 1 |
| 10159451 | 1 |
| 10181349 | 1 |
| 10319441 | 1 |
| 10459724 | 1 |
| 10482940 | 1 |
| 10497750 | 1 |
| 10534840 | 1 |
| 10867239 | 1 |
| 10878317 | 1 |
| 11,132,423 | 1 |
| 11,133,063 | 1 |
| 11,538,989 | 1 |
| 11,579,677 | 1 |
| 11004903 | 1 |
| 11397544 | 1 |
| 11450675 | 1 |
| 11538989 | 1 |
| 11804859 | 1 |
| 11963372 | 1 |
| 12,639,042 | 1 |
| 12003240 | 1 |
| 12433176 | 1 |
| 12512154 | 1 |
| 4,758,976 | 1 |
| 4079238 | 1 |
| 4267580 | 1 |
| 4347580 | 1 |
| 4493048 | 1 |
| 5,801,422 | 1 |
| 5062000 | 1 |
| 5353382 | 1 |
| 5777360 | 1 |
| 5808330 | 1 |
| 5822214 | 1 |
| 5959871 | 1 |
| 6836783 | 1 |
| 7401058 | 1 |
| 7746680 | 1 |
| 8,431,921 | 1 |
| 8,803,212 | 1 |
| 8107270 | 1 |
| 8433665 | 1 |
| 8605488 | 1 |
| 8917537 | 1 |
| 9,292,145 | 1 |
| 9,691,479 | 1 |
| 9184213 | 1 |
| 9319047 | 1 |
| 9773843 | 1 |
| 9965251 | 1 |

### other patent

| identifier | statements |
|---|---|
| EP2238622A1 | 6 |
| CN101971336A | 2 |
| CN107533858A | 2 |
| KR102747662B1 | 1 |
| WO2008124380A2 | 1 |
| WO2015016851A1 | 1 |
| WO2017026989A1 | 1 |

### PMC

| identifier | statements |
|---|---|
| PMC12569200 | 58 |
| PMC5465358 | 6 |
| PMC6994204 | 2 |
| PMC9565409 | 2 |
| PMC9959389 | 2 |
| PMC10564859 | 1 |
| PMC10876512 | 1 |
| PMC12292901 | 1 |
| PMC5998062 | 1 |
| PMC6410822 | 1 |
| PMC6736973 | 1 |
| PMC7490352 | 1 |

