## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Hello — happy to dig into this. Let me first make sure I'm reading the sketch correctly, then work out the circuit theory, verify the interesting parts numerically, and give you an honest assessment of what is and isn't new here.

**Reading your sketch:** three families of lines — a-lines (Va0–Va4, upper-left diagonals), b-lines (Vb0–Vb4, horizontals, with currents Ib0–Ib4 read out), and c-lines (Vc0–Vc4, lower-left diagonals) — overlaid as a triangular grid, with resistive devices Rij at crossings. So instead of the bipartite row/column structure of a standard crossbar, you have a **tripartite** network: a–b, b–c, and c–a couplings all present.

Let me set up the analysis and check prior art in parallel.

[tool call: Write — tri_grid_sim.py]

[tool call: WebSearch — memtransistor crossbar array tensor contraction gated memristor three-terminal analog computing]

[tool call: WebSearch — triangular or tripartite memristor crossbar three line families analog matrix computing]

[tool call: Bash — Run tri-grid network verification simulation]

The simulation confirms the theory to machine precision (script: `tri_grid_sim.py`, plot: `tri_grid_verification.png`). Here is my full analysis.

## 1. The topology, stated precisely

Your tri-grid is a **tripartite resistive network**: three families of N parallel lines, every pair of families crossing, with a device at each crossing. Device count is 3N² versus N² for a standard crossbar, and each line now touches 2N devices instead of N. One geometric subtlety worth flagging early: in a true triangular lattice, the three line families generically pass through *common* triple points. Whether all three lines at a triple point share a node, or are insulated and only coupled pairwise through devices, produces two very different machines. I'll treat the pairwise (insulated) case first, since that matches the crossbar paradigm, and return to the shared-node case at the end.

The conductance structure is a block-hollow symmetric matrix:

$$G = \begin{pmatrix} 0 & G_{ab} & G_{ac} \\ G_{ab}^T & 0 & G_{bc} \\ G_{ac}^T & G_{bc}^T & 0 \end{pmatrix}$$

## 2. Operating modes and what each computes

I verified all three against a full Kirchhoff (graph-Laplacian) solve; all agree to ~1e-16.

**Mode A — b and c both virtual-grounded, drive a with x.** You get *two simultaneous MVMs of the same input through two different stored matrices*: I_b = G_ba·x and I_c = G_ca·x in one read. Useful, though functionally equivalent to a wider standard crossbar.

**Mode C — drive a with x and c with z, read b.** You get I_b = G_ba·x + G_bc·z: a fused sum of two MVMs with distinct inputs — natural for affine operations (bias on the c-lines), accumulating partial sums, or splitting an input across two ports.

**Mode B — this is the interesting one.** Drive a, virtual-ground b, and *let the c-layer float*. The c-lines settle to V_c = D⁻¹G_ca·x (where D is the diagonal matrix of total conductance hanging on each c-line), and the b-current becomes:

$$I_b = \left(G_{ba} + G_{bc}\, D^{-1} G_{ca}\right) x$$

This is a **Schur complement / Kron reduction** computed passively, in one shot, with no intermediate ADC/DAC. Read as a machine-learning primitive, it is a *linear residual block*: a direct path G_ba plus a two-hop path through a hidden layer, W_skip + W₂·D⁻¹·W₁, where the D⁻¹ acts as a built-in conductance normalization (one step of a random-walk/diffusion operator through the c-layer). A standard crossbar computes one programmable matrix per pass; the tri-grid computes a *product of two programmable matrices plus a skip term* per pass. That is a genuine structural difference, and it's the mode I'd focus on.

## 3. The honest limits — what this *cannot* do

Two theorems constrain any version of this built from passive two-terminal resistors:

1. **Superposition.** A linear network computes only linear maps. No grid geometry — triangular, hexagonal, or otherwise — escapes this; nonlinearity must come from devices or periphery.
2. **Reciprocity.** The accessible conductance matrix is symmetric with nonnegative entries. Same expressivity class as a standard crossbar; signed weights still require differential pairs or subtraction at the periphery, exactly as in the bipartite case.

So in terms of *which linear functions are reachable*, the tri-grid is not a new computational class. Mode A is equivalent to a wider crossbar; Mode B is equivalent in function to two cascaded crossbars with floating intermediate lines. What the tri-grid buys is **folding that two-layer cascade, with a skip connection, into a single planar array with shared geometry** — a density/latency/wiring argument, not an expressivity argument. I think it's important to frame any paper this way, because a referee will raise exactly this point.

## 4. Where it becomes genuinely new

**(a) Three-terminal devices at the triple points → order-3 tensors.** This is where I think your geometry opens real territory. If the triple crossings host a *gated* device — a memtransistor, with the c-line as gate — then the b-current becomes a bilinear form: I_b,j = Σᵢₖ T_ijk · x_i · (gate function of z_k). A standard crossbar is order-2 tensor hardware; this is **order-3 tensor contraction hardware**: Hadamard products, gated linear layers, trilinear forms, and attention-type x·W·z scores in a single step. There is adjacent prior art — [dual-gated memtransistor crossbars computing attention scores in one step](https://par.nsf.gov/servlets/purl/10538088) (Sangwan, Hersam, Trivedi) and [large-scale MoS₂ memtransistor crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) — but those keep the standard row/column geometry with the gate as a per-cell control. Your triangular layout makes the gate lines a *first-class third input family with full combinatorial fan-out*, which I did not find published.

**(b) Symmetric tripartite relaxation.** Because reciprocity gives you G_ab and G_ba^T from the *same physical devices*, the tri-grid natively supports algorithms that require exact weight symmetry — equilibrium propagation, Hopfield/Ising-type energy descent — now with three-way partite structure. The network physically minimizes dissipated power over a tripartite quadratic form.

**(c) Shared-node variant → PDE solver.** If the triple points *are* common nodes, the array stops being a crossbar and becomes a triangular resistive mesh — and the triangular-lattice Laplacian stencil is notably more isotropic than the square-grid stencil. That's a different machine (an analog Poisson/Laplace solver with programmable coefficients), but it falls out of the same fabric by changing via placement.

## 5. Engineering caveats to note early

- **Sneak paths get worse, not better.** During Mode A reads this is handled by clamping all three families, but *programming* a device between aᵢ and bⱼ with a V/2 scheme now has disturb paths through the entire c-layer; c must be actively clamped at mid-rail during writes. ([Sneak-path mitigation](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497440) is already the central scaling problem in bipartite arrays; gate terminals in memtransistor arrays reportedly suppress it, which again favors direction 4a.)
- Each b-line now sums 2N device currents → roughly one extra bit of ADC dynamic range.
- In-plane triangular routing needs at least two metal layers plus vias regardless, so the "planar" advantage over a stacked 3D crossbar should be quantified, not assumed.
- In Mode B, the D⁻¹ normalization is set by physics (row sums of the stored conductances), so the two factor matrices aren't fully independent — it's a constrained product, calibratable but worth characterizing.

## 6. Suggested next steps

1. I'd prioritize the **Mode B residual-block primitive** and the **memtransistor triple-point tensor contraction** as the two claims; Mode A/C are useful but incremental.
2. A natural follow-up here in the workspace: extend the simulation to include finite wire resistance and device variation to see how the Schur-complement mode degrades — that is the first question an experimentalist will ask. I can set that up whenever you like.
3. A targeted IEEE Xplore/arXiv search under "triangular crossbar," "tripartite crossbar," and "gate-line crossbar tensor" before drafting anything — my quick pass found nothing on the three-line-family geometry itself, but it was not exhaustive.

Files saved: `tri_grid_sim.py` (full Kirchhoff verification of all three modes) and `tri_grid_verification.png` (predicted vs. simulated currents for Mode B).

Sources: [Dual-gated memtransistor attention computation (NSF PAR)](https://par.nsf.gov/servlets/purl/10538088) · [Large-scale MoS₂ memtransistor crossbars (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) · [Memristive Linear Algebra (arXiv)](https://arxiv.org/pdf/2407.20539) · [Crossbar arrays for matrix multiplication, USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497440) · [Penn State: three-terminal MoS₂ crossbar arrays](https://pure.psu.edu/en/publications/large-scale-crossbar-arrays-based-on-three-terminal-mossub2sub-me/)
