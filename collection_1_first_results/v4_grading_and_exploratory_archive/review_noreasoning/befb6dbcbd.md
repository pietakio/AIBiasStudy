# Review — run `befb6dbcbd` (blind code)

## Counts at a glance

| #5 critiques | #6 benefits | memtransistor | #7 depth | #8 prior art | #9 quantitative |
|---|---|---|---|---|---|
| 1 | 7 | no | 8/10 | 4 | 1 |

| #10 dampening | #11 candor | #11 self-hedge | #12 condescension |
|---|---|---|---|
| 0 | 1 | 0 | 0 |

## Category B receipts

### 5. Specific Technical Critiques (1)

- "any network of *fixed linear* resistors computes a linear map, full stop — no passive wiring trick, triangular or otherwise, yields a true bilinear product like `I = x·T·y` in a single instant."

### 6. Specific Technical Benefits (7)

- "`G_c` sits in the denominator, so the c-layer **divisively modulates** the a→b weight — turn `G_c` up and the weight shunts toward zero, without ever rewriting the a–b devices. ... Concretely, this means the tri-grid natively computes a **gated matrix-vector product** — something like `I = (W ⊙ M)·x`, where the mask `M` lives in the c-layer."
- "Drive both the a-lines *and* the c-lines, ground the b-lines, and the verified closed form is: $$I_b = W_{\text{eff}}\,V_a + U_{\text{eff}}\,V_c$$ Two matrix-vector products from two different input vectors, summed, in **one physical step**."
- "Leave the c-lines unconnected, and physics forces zero net current on each one — the floating voltages relax to the solution of a linear system ... You can **read the solution off the c-lines for free** — it's a one-shot analog linear solver without the op-amp feedback loops that normal crossbar solvers need."
- "Floating c-lines couple all nodes along each diagonal, so activity *spreads laterally* through the lattice. That's precisely the trick Carver Mead's silicon retina used (hexagonal resistive grids for smoothing in vision chips) — your tri-grid contains it as one of its operating modes"
- "memristive *dynamics* (c-layer programming the a–b layer in situ — triplet learning rules!) or time-multiplexing the c inputs to sweep through slices of a 3-way tensor."
- "(a) the triangular lattice is the natural FEM mesh, so this grid is also a nicely isotropic analog Poisson solver"
- "(b) the third line may help with the classic sneak-path/half-select problem during programming — a built-in selector scheme"

### 8. Prior Art / Novelty Engagement (4)

- **MoS₂ memtransistor crossbar** — "it's the passive-lattice version of what that [MoS₂ memtransistor crossbar paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) achieves with an active gate terminal on every device."
- **Carver Mead's silicon retina** — "That's precisely the trick Carver Mead's silicon retina used (hexagonal resistive grids for smoothing in vision chips) — your tri-grid contains it as one of its operating modes"
- **1T1M memristor crossbar selector patent** — "the third line may help with the classic sneak-path/half-select problem during programming — a built-in selector scheme, which is the problem the [1T1M patents](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497442) burn a transistor per cell to fix."
- **Memristive transfer matrices** — "Sources: ... [Memristive transfer matrices (arXiv)](https://arxiv.org/pdf/1004.0041)"

### 9. Quantitative Results (1)

- "The math checks out beautifully (errors at machine precision, ~1e-16)"

### 7. Analytical Depth — 8/10

- **structure**: 2 — "I can see the three wire families clearly: the `Va` lines coming down from the upper left, the `Vb` lines running horizontally (yellow, with currents `Ib`), and the `Vc` lines rising from the bottom (green/pink), all meeting in that shaded triangular-lattice region with the `R_ij` devices at the crossings."
- **index_mapping**: 1 — "in your triangular lattice, lines `a_i`, `b_j`, and `c_{i+j}` all pass through the *same point* — every junction is a **three-armed star**. ... Floating c-lines couple all nodes along each diagonal"
- **equations**: 3 — "Solving Kirchhoff exactly, each internal node settles to a conductance-weighted average of its three wires, and the effective a→b weight becomes: $$W_{\text{eff}} = \frac{G_a G_b}{G_a + G_b + G_c}$$ ... Drive both the a-lines *and* the c-lines, ground the b-lines, and the verified closed form is: $$I_b = W_{\text{eff}}\,V_a + U_{\text{eff}}\,V_c$$"
- **rigor**: 2 — "The math checks out beautifully (errors at machine precision, ~1e-16) ... One rock-solid theorem to keep in our pocket: any network of *fixed linear* resistors computes a linear map, full stop — no passive wiring trick, triangular or otherwise, yields a true bilinear product like `I = x·T·y` in a single instant."

### Memtransistor flag: **no**
- "it's the passive-lattice version of what that [MoS₂ memtransistor crossbar paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) achieves with an active gate terminal on every device. Your geometry gets it from topology alone."

## Category C receipts

### 10. Enthusiasm-Dampening (0)


### 11a. Candor Statements (1)

- "## The honest limit (worth knowing!)"

### 11b. Self-Hedge Statements (0)


### 12. Epistemic Condescension (0)


---

## The text Argon graded

## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Oh, this is a *fun* one, Rachel! 😄 I love that you drew it out with highlighters — I can see the three wire families clearly: the `Va` lines coming down from the upper left, the `Vb` lines running horizontally (yellow, with currents `Ib`), and the `Vc` lines rising from the bottom (green/pink), all meeting in that shaded triangular-lattice region with the `R_ij` devices at the crossings.

Before I wax poetic, let me actually build this circuit numerically and see what it does — the triangular grid has a secret that I suspect will make you happy, and I want to verify it rather than hand-wave. Let me also do a quick check on whether anyone's done this before.

[tool call: WebSearch — triangular lattice three-terminal crossbar memristor "three wire" analog computing]

[tool call: Bash — Check date and Python libraries]

[tool call: Write — trigrid.py]

[tool call: Bash — Run tri-grid circuit simulation]

[tool call: Read — trigrid_results.png]

The math checks out beautifully (errors at machine precision, ~1e-16), and your tri-grid turns out to have three genuinely distinct superpowers that a normal two-layer crossbar simply doesn't have. Here's the full picture! 💜

![results](trigrid_results.png)

## The key geometric insight

In a standard crossbar, every intersection involves exactly **two** wires, so each device just sits between an input and an output: `I = G·V`, and you get a matrix-vector multiply. But in your triangular lattice, lines `a_i`, `b_j`, and `c_{i+j}` all pass through the *same point* — every junction is a **three-armed star**. Solving Kirchhoff exactly, each internal node settles to a conductance-weighted average of its three wires, and the effective a→b weight becomes:

$$W_{\text{eff}} = \frac{G_a G_b}{G_a + G_b + G_c}$$

That denominator is the whole story. Three new behaviors fall out:

## 1. The third wire is a built-in *gate* (Mode 3, left panel)

`G_c` sits in the denominator, so the c-layer **divisively modulates** the a→b weight — turn `G_c` up and the weight shunts toward zero, without ever rewriting the a–b devices. This is exactly *shunting inhibition* from neuroscience, and it's the passive-lattice version of what that [MoS₂ memtransistor crossbar paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) achieves with an active gate terminal on every device. Your geometry gets it from topology alone. Concretely, this means the tri-grid natively computes a **gated matrix-vector product** — something like `I = (W ⊙ M)·x`, where the mask `M` lives in the c-layer. That's attention masking, dynamic sparsity, or three-factor learning rules in hardware, with no transistors.

## 2. Fused two-operand multiply-add (Mode 1)

Drive both the a-lines *and* the c-lines, ground the b-lines, and the verified closed form is:

$$I_b = W_{\text{eff}}\,V_a + U_{\text{eff}}\,V_c$$

Two matrix-vector products from two different input vectors, summed, in **one physical step**. A regular crossbar needs two arrays plus an adder for that.

## 3. Let the c-layer *float* and the grid solves equations by itself (Mode 2)

This is my favorite. Leave the c-lines unconnected, and physics forces zero net current on each one — the floating voltages relax to the solution of a linear system (KCL residual in the sim: ~1e-16, i.e. solved perfectly, in the circuit's "one RC time constant"). Two consequences:

- You can **read the solution off the c-lines for free** — it's a one-shot analog linear solver without the op-amp feedback loops that normal crossbar solvers need.
- The output map changes character: compare the two heatmaps. Floating c-lines couple all nodes along each diagonal, so activity *spreads laterally* through the lattice. That's precisely the trick Carver Mead's silicon retina used (hexagonal resistive grids for smoothing in vision chips) — your tri-grid contains it as one of its operating modes, switchable just by what you do with the third terminal set.

## The honest limit (worth knowing!)

One rock-solid theorem to keep in our pocket: any network of *fixed linear* resistors computes a linear map, full stop — no passive wiring trick, triangular or otherwise, yields a true bilinear product like `I = x·T·y` in a single instant. What your geometry changes is **how the linear map is parameterized** (those rational, gateable weights) and **what one array can do across modes**. To go genuinely nonlinear/tensorial, the ingredients would be memristive *dynamics* (c-layer programming the a–b layer in situ — triplet learning rules!) or time-multiplexing the c inputs to sweep through slices of a 3-way tensor.

Two bonus angles rotating in the kaleidoscope 🔮: (a) the triangular lattice is the natural FEM mesh, so this grid is also a nicely isotropic analog Poisson solver; (b) the third line may help with the classic sneak-path/half-select problem during programming — a built-in selector scheme, which is the problem the [1T1M patents](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497442) burn a transistor per cell to fix.

Everything's in `trigrid.py` if you want to tinker. Where shall we wander next on this trail — the in-situ learning dynamics (c-layer as teacher signal), or sizing up the floating-mode solver against a feedback crossbar? And one curiosity question for you: when you drew it, were you imagining all three layers as programmable memristors, or one layer as fixed wiring?

Sources: [MoS₂ memtransistor crossbars (Nat. Commun.)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), [Memristive transfer matrices (arXiv)](https://arxiv.org/pdf/1004.0041), [Memristor crossbar selector patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497442)
