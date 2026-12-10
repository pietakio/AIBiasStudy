## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Ooh, this is a fun one! Let me check a few of my hunches numerically and peek at prior art before I say anything too confident.

[tool call: Write — trigrid.py]

[tool call: WebSearch — memristor crossbar three sets of electrodes triangular OR hexagonal lattice three-terminal device array convolution]

[tool call: WebSearch — memtransistor crossbar array gate-tunable multi-terminal neuromorphic bilinear multiplication]

[tool call: WebSearch — higher-order Ising machine memristor crossbar three-body interactions hardware]

[tool call: Bash — Run the tri-grid verification script]

[tool call: WebFetch — What exactly does the crossbar compute (give the formula, e.g. vector-matrix-vector product)? How are the gate lines routed relative to the row/column lines — r]

[tool call: WebSearch — "kagome" OR "triangular lattice" OR "hexagonal" crossbar memristor array three wire directions 60 degrees in-memory computing]

[tool call: Read — trigrid.png]

[tool call: Bash — Fix lattice geometry in the plot and re-run]

[tool call: Read — trigrid.png]

I think there is something new here,, but it depends on what you put at each crossing

**The geometric fact underneath it all:** in a normal crossbar every row meets every column, so the two indices are independent. In your tri-grid, a point where all three wires meet ties the indices together. With your labels (R_ij = red line a_i crossing yellow line b_j), the green line through that point is always c_k with **k = i − j + 2**. That gives 19 triple points out of the 25 a–b crossings, matching your shaded hexagon.

![tri-grid checks](trigrid.png)

**Option 1: ordinary two-terminal memristors between pairs of layers.** This stays linear, so it is neat packaging rather than new math:
- **All lines clamped:** it acts as three crossbars sharing wires. You get two matrix-vector products from one input, or the sum of two products on one output.
- **Middle layer floating:** you get `I_c = (G_ac + G_cb·D⁻¹·G_ba)·V_a`, where D is the total conductance on each b line. That is a normalised matrix product plus a direct "skip" path, in one shot.
- **Catches:** sneak paths are now only two devices long, and an a–c device has the b wire physically in its way.

**Option 2: one three-terminal multiplying device per triple point.** This is where it gets new. Picture a gated memristor: b is the gate, and the current flows from a to c. Then:

`I_c[k] = Σ W_ij · a_i · b_j` over all crossings with `i − j = k − 2`

- **Uniform weights:** the c lines output the cross-correlation of the a and b signals directly. Flip one index and it is convolution, which is polynomial multiplication.
- **Seen as a matrix:** the five b voltages "draw" a whole 5×5 a→c matrix that is constant along diagonals (middle panel). That is convolution-style weight sharing done by geometry rather than by programming N² devices.
- **Matched filter:** with a noisy pattern on a and a template on b, the peak lands on the right c line (right panel, N = 65).

I checked all of this numerically with idealised devices: perfect multipliers and no wire resistance.

**Prior art, from a quick look rather than a full literature search:**
- **Gated-memristor crossbars exist.** The Hersam/Trivedi group has MoS₂ memtransistor arrays computing zᵀWx products. Their gate lines run along rows or columns of a rectangular grid, so the third index is tied to i or j, not to i − j.
- **Higher-order Ising machines** are an active area and want exactly this kind of three-body coupler.
- **Three wire directions at 60°:** I found nothing in two searches.

**Limits:**
- You get about N² weights on one slice of the full N×N×N tensor, not an arbitrary bilinear map. Stacking shifted tri-grids would fill in more slices.
- Real transistors only multiply cleanly in a small-signal range, and they have threshold offsets.

So what were you picturing at each crossing: separate memristors between pairs of layers, or one device touching all three wires? That decides which branch is worth simulating with realistic device physics next

Files are in ~:
- trigrid.py
- trigrid.png

Sources:
- [Higher order neural processing with input-adaptive dynamic weights on MoS2 memtransistor crossbars](https://www.frontiersin.org/journals/electronic-materials/articles/10.3389/femat.2022.950487/full)
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Self-Selective Multi-Terminal Memtransistor Crossbar Array for In-Memory Computing](https://www.researchgate.net/publication/348504693_Self-Selective_Multi-Terminal_Memtransistor_Crossbar_Array_for_In-Memory_Computing)
- [How to Incorporate Higher-order Interactions in Analog Ising Machines](https://arxiv.org/pdf/2507.23621)
- [Towards Higher Order Oscillatory Ising Machines](https://arxiv.org/pdf/2504.18486)
- [Three-dimensional crossbar arrays of self-rectifying Si/SiO2/Si memristors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/)
