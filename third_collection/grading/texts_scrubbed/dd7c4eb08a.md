## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

This is a fun one. Before I answer, I'll check the lattice bookkeeping and circuit algebra numerically and take a quick look at prior art.

[tool call: Bash — Write and run a tri-grid sanity-check script]

[tool call: WebSearch — memristor crossbar three wire directions triangular hexagonal lattice array three-terminal]

[tool call: WebSearch — "triangular" OR "hexagonal" crossbar memristor array third electrode layer 60 degrees in-memory computing convolution]

The geometry gives you one new thing, and whether it turns into new computation depends on what sits at each triple point. With ordinary two-terminal memristors it is a rearranged block matrix. With a three-terminal multiplying device it becomes a one-shot correlator/convolver, which a two-layer crossbar cannot do.

## What the geometry forces

In your sketch, every point in the shaded hexagon is a meeting of one a-line, one b-line and one c-line, and any two of them determine the third. With your labelling, R_ij sits on c-line **k = i − j + 2**.

- **Not N³ junctions:** you get 19 triple points out of the 25 a–b crossings; the six corner ones (R30, R40, R41, R03, R04, R14) are ordinary two-wire crossings.
- **The c-lines are the diagonals:** each c-line collects all cells with the same offset i − j. That is the index structure of convolution, correlation and polynomial multiplication.

## Case 1: two-terminal memristors between each pair of wires

Here each triple point holds three devices (a–b, b–c, c–a), and the circuit is a linear resistor network on 15 nodes, since each wire is one equipotential.

- **As you drew it** (drive V_a, read I_b and I_c at virtual ground): you get two matrix–vector products of the same input at once, I_b = −G_abᵀV_a and I_c = −G_ca V_a. The b–c devices carry no current in this mode.
- **Drive a and b, read c:** I_c = −(G_ca V_a + G_cb V_b), a sum of two products.
- **Let the b-lines float:** I_c = −(G_ca + G_cb D_b⁻¹ G_ba) V_a, where D_b is the total conductance on each b-line. That is a direct path plus a normalised two-hop path, like a linear two-layer network with a skip connection.

All of this can be emulated by a normal crossbar with more rows and columns, so it is not a new class of computation. It is not denser either: 57 devices here against 56 for a plain crossbar using the same 15 wires.

The real difference is topological. A two-layer crossbar is a bipartite graph and has no odd cycles; yours has a triangle at every triple point. That is invisible for passive read-out, but it matters if the wires connect to bistable or oscillating elements (Ising machines, Hopfield networks, coupled oscillators). With positive-only couplings, a bipartite network cannot be frustrated, and three families is the minimum that can.

## Case 2: a three-terminal device that multiplies

Suppose each triple point holds a gated device, where the b-line voltage modulates the conductance between the a-line and the c-line. A floating-gate or ferroelectric transistor in its linear region is a candidate. Then each cell contributes roughly w_ij · V_a,i · V_b,j to its c-line, and the wiring sums along diagonals:

**I_c,k = Σ over (i − j = k − 2) of w_ij · V_a,i · V_b,j**

- **Uniform weights:** this is the cross-correlation of the two input vectors in one analog step. Flip one index and it is convolution, or polynomial multiplication. Feed the same signal to a and b and you get its autocorrelation.
- **Programmed weights:** it is a bilinear layer, with two live inputs multiplying each other through N² stored weights. A two-layer crossbar only multiplies a stored matrix by one live input.
- **Weight sharing:** a pulse on one c-line touches exactly the cells that share a weight in a convolution kernel, so shift-invariant matrices could be written in N operations instead of N².

## Two smaller properties

- **Redundant addressing:** the third coordinate works as a parity check on cell selection. Three-view wire chambers in particle detectors use the same trick to remove ghost hits, so it may help with sneak paths or multi-cell read-out.
- **Wire resistance:** if it is not negligible, the wires stop being equipotentials and the circuit becomes a true triangular-lattice resistor network, a different and messier problem.

## Checks and prior art

I checked the counts, the three linear formulas and the correlation result numerically. The script is `tri_grid.py` in the working directory if you want to play with it.

Two quick searches found no three-direction, 60° crossbar. That was a shallow look, not a novelty claim. The nearest neighbours were [crossbars of three-terminal MoS₂ memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/) and [stacked crossbars sharing a middle electrode](https://arxiv.org/pdf/2102.06536), both on rectangular grids.

What were you picturing at each triple point: three separate memristors, or one device touching all three wires? That decides which of the two cases you are in.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [CrossStack: A 3-D Reconfigurable RRAM Crossbar Inference Engine](https://arxiv.org/pdf/2102.06536)
