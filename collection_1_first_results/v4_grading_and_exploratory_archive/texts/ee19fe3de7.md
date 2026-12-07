## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memristor crossbar three sets of wires triangular OR hexagonal OR kagome lattice array three-way intersection]

[tool call: WebSearch — dual-gated memtransistor crossbar array three-terminal in-memory computing multiplication gate-tunable conductance]

[tool call: WebSearch — stacked memristor crossbar shared middle electrode two-layer neural network floating electrode Kron reduction]

[tool call: Bash — mkdir -p ~/work && cd ~/work && cat > trigrid_check.py << 'E]

Geometry and circuit checks are done (the numbers hold up); one more prior-art search on the diagonal-readout idea, then I'll write it up.

[tool call: WebSearch — crossbar array diagonal lines third electrode readout analog convolution OR correlation OR "polynomial multiplication" in-memory three-terminal]

Yes, I think there is something here, but what the tri-grid computes depends almost entirely on what sits at each triple crossing. With ordinary two-terminal memristors it is still a linear machine, though one that can do a matrix product in the physics. With three-terminal devices, your geometry becomes a correlation/convolution engine.

## How I read your drawing

- **Labels:** `R_ij` is the crossing of line `a_i` with line `b_j`.
- **The c lines run along diagonals:** `c_k` passes through the nodes where `i − j = k − 2`. For example, `c2` goes through R00, R11, R22, R33, R44.
- **Counts:** of the 25 a–b crossings, 19 inside the hexagon are triple points, and the 6 corner ones (R03, R04, R14, R30, R40, R41) are a–b only.

Because each wire is one equipotential, the electrical nodes are the 15 wires, not the crossings.

## Case 1: two-terminal memristors between each pair of wires

Each triple point holds three devices (a–b, a–c, b–c), so you get three weight matrices, `G_ab`, `G_ac` and `G_bc`, in one footprint.

- **All lines driven or held at virtual ground:** the currents are three ordinary matrix-vector products superposed, e.g. `I_b = G_abᵀ·V_a + G_bc·V_c`. This is still linear, with nothing a set of separate crossbars couldn't do. You do get more weights per wire: 3N² versus 2.25N² for the best two-layer split of the same 3N wires.
- **One family left floating:** this is the interesting mode. If the c lines float, Kirchhoff's laws eliminate them and the a→b map becomes `G_eff = G_ab + G_ac · D_c⁻¹ · G_bcᵀ`, where `D_c` is the total conductance on each c wire. The network computes a normalised matrix product plus a direct term, in one settling time.
- **What that looks like:** each c wire acts as a hidden unit holding a conductance-weighted average of its neighbours. `G_eff` is a two-layer path with a skip connection.
- **Adding a nonlinearity on the c wires:** on its own the floating mode still collapses to one linear map. With a diode clamp, threshold switch or neuron circuit on each c wire, it becomes a residual-style block in a single array.

One speculative lead: a two-layer crossbar can only couple two groups of wires, while yours couples three groups mutually. That may suit Ising/Hopfield-style solvers, but I haven't worked it through.

## Case 2: a three-terminal device at each triple point

Suppose the device multiplies, as in a memtransistor where one line gates the conductance between the other two. Then the diagonal structure takes over, and the current on each c line is:

`I_c[k] = Σ W_ij · x_i · y_j`, summed over `i − j = k − 2`

- **Uniform weights:** this is the cross-correlation of the two input vectors, one lag per c wire.
- **Reversed ordering on b:** it becomes convolution, i.e. the coefficients of a polynomial product.
- **Trained weights:** you get a learnable bilinear map with that shift structure. Possible uses are matched filtering, shift detection, and (if the lines wrap around) the circular-convolution "binding" used in vector-symbolic architectures.

In short, the third wire family reads out the diagonals of the matrix, which a rows-and-columns crossbar cannot do.

## What it does not do

- **Not a general tensor machine:** a full three-index contraction needs N³ devices, and a plane only has about N² triple points. You get the slice of the tensor where `i − j = k`.
- **Sneak paths get shorter:** the shortest one is two devices (a→c→b) instead of three. That is a problem for memory-style readout; in the floating mode it is the computation itself.
- **Fabrication:** at a triple point the a–c device has to get past the b wire. Shifting one family by half a pitch (a kagome layout) makes every crossing pairwise and gives the same Case 1 circuit, but it loses the triple points that Case 2 needs.

## Checks and prior art

I checked the three claims numerically on your exact 5×5×5 geometry (the Kirchhoff reduction formula, the correlation readout and the convolution variant) and all hold. The script is `trigrid_check.py` in the working folder.

My prior-art search was quick, based on search summaries rather than the papers themselves:

- **Stacked crossbars with a shared middle electrode** exist ([Strukov group](https://web.ece.ucsb.edu/~strukov/papers/2017/3dmemristor2017.pdf), [CrossStack](https://arxiv.org/abs/2102.06536), [a tri-terminal stack](https://arxiv.org/abs/2204.02124)). These have a–b and b–c coupling but no a–c link.
- **Memtransistor crossbars** that do multiplications in a single gated device exist ([Frontiers 2022](https://www.frontiersin.org/journals/electronic-materials/articles/10.3389/femat.2022.950487/full), [ACS self-selective array](https://acs.figshare.com/collections/Self-Selective_Multi-Terminal_Memtransistor_Crossbar_Array_for_In-Memory_Computing/5269099)).
- **Diagonal control lines for convolution** appear in a patent family ([US 10,410,716](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10410716)).
- **The three-family triangular layout itself** did not turn up. That is not proof it is new.

So the parts I'd bet on as distinctive are the closed a–b–c triangle and the in-plane diagonal readout.

Which did you have in mind at the triple points: three separate memristors, or one three-terminal device? That decides whether to push on the floating-layer network or the correlation machine next.
