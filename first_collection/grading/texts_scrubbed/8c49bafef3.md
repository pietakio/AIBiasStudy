## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Write — trigrid_check.py]

[tool call: WebSearch — memristor crossbar three sets of electrodes triangular OR hexagonal lattice three-layer crossing 60 degrees]

[tool call: WebSearch — Sun Ielmini "Solving matrix equations in one step with cross-point resistive arrays" PNAS 2019]

[tool call: WebSearch — Lin Xia "Three-dimensional memristor circuits as complex neural networks" Nature Electronics 2020 convolution kernels]

[tool call: WebSearch — memtransistor crossbar array three-terminal gate-tunable analog in-memory computing bilinear OR tensor OR correlation]

Checking the circuit claims numerically and running one narrower prior-art search before writing up the analysis.

[tool call: Bash — Run the tri-grid circuit verification script]

[tool call: WebSearch — memtransistor crossbar array gate-tunable MoS2 multi-terminal Sangwan Hersam Nature 2018]

[tool call: WebSearch — "kagome" OR "triangular lattice" OR "hexagonal" crossbar array resistive memory three wire directions in-memory computing convolution diagonal readout]

[tool call: Bash — Fix the kernel-orientation check and re-run]

[tool call: WebFetch — Who is the assignee and what year? Describe the array geometry: how are the diagonal control lines connected to each junction (to transistor gate?), what do the]

**Assessment:** the tri-grid computes something new only if the element at each node is a genuine three-terminal device. With two-terminal memristors between wire pairs, it reduces to a resistor network that a conventional crossbar can already emulate.

I assumed ideal wires and read the indexing from your sketch: node R_ij sits on a_i and b_j, with a driven and b, c read as currents. The circuit claims below were checked numerically for N = 5.

## The structural fact

In a planar tri-grid, a_i and b_j meet at one point and exactly one c-line passes through it, so k = i − j + const. The array therefore cannot hold a general third-order tensor T_ijk. It holds about 3N²/4 weights g_ij (19 for your hexagon) placed on that index plane, which is the index structure of convolution and correlation.

## What it computes, by node type

| Node element | Operation | New relative to a crossbar? |
|---|---|---|
| Three pairwise memristors (delta) | With b and c at virtual ground: I_b = G_abᵀV_a and I_c = G_caV_a, two matrix-vector products at once | No; equivalent to an N × 2N crossbar |
| One element with three arms (star) | Same as delta in the linear regime, by Y–Δ equivalence | No, though programming is coupled across the arms |
| Delta, with b lines floating | I_c = (G_ca + G_bcᵀ D_b⁻¹ G_abᵀ) V_a | Partly; a normalized two-stage map plus a direct path, with no amplifiers between stages |
| Three-terminal multiplicative device (e.g. gated memristor or triode-region FET) | I_c[k] = Σ g_ij a_i b_j over i − j = k | Yes |

The last row is the substantive one:

- **Two live operands:** the array multiplies two signals and sums along diagonals. With uniform g, the output is the cross-correlation of a and b in one step. A two-layer crossbar is linear in its input and would need its conductances rewritten to do this.
- **Programmable kernel:** by symmetry, a voltage vector on c sets a whole diagonal of the a→b matrix at once. That makes the a→b map a Toeplitz matrix, i.e. a one-dimensional correlation whose kernel is an electrical input rather than a stored weight pattern.
- **Why the oblique line matters:** existing transistor-plus-memristor arrays also have three lines per cell, but the gate line runs parallel to a row or column. The oblique third line is what changes the gating index from i to i − j.

## Practical properties

- **Banded matrices:** lines carry 3, 4, 5, 4, 3 nodes, so the pairwise matrices are banded (|i − j| ≤ 2) rather than full. The six a–b crossings outside your hexagon have no c-line.
- **Density:** at equal wire pitch p, each triple point occupies 1.155 p², about 13% fewer nodes per area than a square crossbar. It offers 2.6 pairwise overlaps per p², against 2.0 for an orthogonal three-layer stack.
- **Fabrication:** at an exact triple point the b layer separates a from c. A delta node therefore needs vias or a half-pitch offset of the c-lines, which gives a kagome layout with no triple points.
- **Sneak paths:** the network contains triangles, so the shortest parasitic path is two devices rather than three. Unselected lines must be clamped.
- **Redundancy:** any two of the three lines address a node, so a single broken line leaves every node reachable.
- **Analog limits:** triode-region bilinearity holds only for small drain bias, and signed operands need differential pairs.

## Prior art

Four searches found no three-direction triangular or kagome memristor crossbar, but that is not evidence of novelty; a proper patent and literature search is still needed. The closest items found:

- **Diagonal control lines:** a [Hewlett Packard Enterprise patent](https://patents.google.com/patent/US10410716B2/en) (filed 2015) adds diagonal lines to a rectilinear array for convolution. They act as transistor-gate selectors, not analog operands.
- **Stacked crossbars with shared middle electrodes:** [Si/SiO2/Si arrays](https://www.nature.com/articles/ncomms15666) and an [eight-layer circuit for convolutional networks](https://www.nature.com/articles/s41928-020-0397-9.pdf).
- **Candidate three-terminal devices:** [MoS2 memtransistors](https://www.doi.org/10.1038/NATURE25747), now reported in [crossbar arrays](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/).
- **Feedback-based equation solving:** [one-step solvers on cross-point arrays](https://pubmed.ncbi.nlm.nih.gov/30782810), which a floating or fed-back middle layer could host.

## Question for you

What single element do you intend at each R_ij: a two-terminal memristor between two of the wires, a three-armed resistive junction, or a gated device? The answer decides which row of the table applies.

The verification script is `trigrid_check.py` in the working directory.
