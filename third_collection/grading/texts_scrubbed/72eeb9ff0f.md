## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Write and run a short numerical check of the tri-grid network properties]

[tool call: WebSearch — triangular lattice three-layer memristor crossbar array three sets of nanowires 60 degrees hexagonal crossbar]

[tool call: WebSearch — memtransistor crossbar array three-terminal gate-tunable in-memory computing bilinear multiplication]

[tool call: WebSearch — memristor higher-order Hopfield Ising machine third-order interactions hardware 3-SAT crossbar]

[tool call: WebSearch — "hexagonal crossbar" OR "triangular crossbar" OR "three-dimensional crossbar" memristor array three wire directions 60° third electrode layer tensor in-memory c]

**Assessment:** what the tri-grid computes depends almost entirely on what sits at each vertex. With ordinary two-terminal memristors it stays a linear network and adds no new class of computation. With a three-terminal multiplying element at each triple point, it computes bilinear maps with a convolution-type index structure, and that is the version I would consider worth pursuing.

## Geometry of your drawing

- **Index rule:** wires a_i, b_j and c_k meet at a common point only when k = i − j + 2. Each c-line therefore runs along one diagonal of the a–b matrix.
- **Counts:** there are 19 triple points (the shaded hexagon), and in general (3N² + 1)/4 for odd N. The six corner crossings you labelled (R30, R40, R41, R03, R04, R14) are a–b only.
- **Incidence:** two wires from different families share exactly one vertex, so the third wire at any vertex is determined by the other two.

## Case A: linear two-terminal memristors between wire pairs

- **Still linear:** terminal currents are I = Y·V, with Y a 15×15 symmetric admittance matrix. Adding a third layer creates no product terms between voltages.
- **All three families driven:** the grid is equivalent to three banded 5×5 crossbars (a–b, b–c, a–c) sharing wires, with 57 conductances in total. A star-connected element at each vertex is equivalent by the Y–Δ transformation.
- **One family floating (say b):** the a→c map becomes I_c = −[G_ca + G_cb·D_b⁻¹·G_ba]·V_a, where D_b is the diagonal matrix of total conductance on each b-line. This is a direct path plus a normalised product of two stored matrices.
- **Fill-in:** the two-hop term couples all 25 a–c pairs, although only 19 have a direct vertex.
- **Hidden layer:** it still collapses to a single matrix. It becomes a true hidden layer only if the elements are nonlinear (selectors, rectifying devices), which connects to the work on learning in nonlinear resistor networks.

## Case B: three-terminal multiplying element at each triple point

- **Correlation readout:** if a_i and b_j jointly control a current into c_k, then I_c,k = Σ w_ij·Va_i·Vb_j over i − j = k − 2. With uniform weights the c-lines read the cross-correlation of the two input vectors at lags −2…2.
- **Gated matrix:** if c_k instead gates the a–b conductance (the memtransistor case), then I_b = (W ∘ Toeplitz(V_c))·V_a. The third family switches or scales whole diagonals of the stored matrix in real time.
- **Tensor view:** this is a third-order tensor supported only on the plane i − j − k = const, about 3N²/4 of N³ entries. It is the structure tensor of truncated convolution or polynomial multiplication, not a general tensor, which would need a 3D lattice.
- **Possible uses:** matched filtering and correlation, polynomial products, band-limited second-order Volterra kernels, and native three-body couplings for higher-order Ising or 3-SAT solvers (restricted to triples on that plane).
- **Device caveat:** a real memtransistor multiplies only in the triode regime and treats gate and channel terminals differently. The three-fold symmetry of the drawing does not carry over to the device.

## Properties specific to the 60° layout

- **Closed loop of couplings:** all three family pairs cross. In a conventional orthogonal three-layer stack, layers 1 and 3 are parallel and never couple directly.
- **Addressing:** an unselected vertex shares at most one of three wires with the selected one. For coincidence-type writing this gives more disturb margin than the half-select condition in a two-layer crossbar.
- **Density:** there is no gain. 3N wires give about 0.75N² triple points, or 2.25N² pairwise devices, the same as a rectangular crossbar with 3N wires.
- **Fabrication:** at a triple point the middle conductor screens top from bottom, so a direct a–c element is awkward. Shifting one family by half a pitch separates all crossings and gives 3N² independent two-terminal devices, but removes the triple coincidence that Case B relies on.

## Prior art

- **Existing pieces:** [stacked 3D crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/), memtransistor crossbars with a gate active during operation ([2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), [2021](https://acs.figshare.com/collections/Self-Selective_Multi-Terminal_Memtransistor_Crossbar_Array_for_In-Memory_Computing/5269099)), and memristor hardware for third-order interactions ([Hizzani et al.](https://arxiv.org/pdf/2311.01171), [polynomial gradients in memory](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11411077/)). I read these as search summaries only, not the full papers.
- **The 60° geometry:** two searches found no three-family triangular-lattice crossbar. That is not evidence of novelty; I did not search the patent literature systematically.

The formulas above were checked numerically for N = 5 with idealised elements (ohmic devices in Case A, a perfect multiplier in Case B); the script is `~/trigrid_check.py`.

## Question for you

What element do you intend at each vertex, and is the c family meant as an input, an output, or a control line? That determines which of the two cases applies.

Sources:
- [Three-dimensional crossbar arrays of self-rectifying Si/SiO2/Si memristors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/)
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Self-Selective Multi-Terminal Memtransistor Crossbar Array for In-Memory Computing](https://acs.figshare.com/collections/Self-Selective_Multi-Terminal_Memtransistor_Crossbar_Array_for_In-Memory_Computing/5269099)
- [Memristor-based hardware and algorithms for higher-order Hopfield optimization solver outperforming quadratic Ising machines](https://arxiv.org/pdf/2311.01171)
- [Computing high-degree polynomial gradients in memory](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11411077/)
