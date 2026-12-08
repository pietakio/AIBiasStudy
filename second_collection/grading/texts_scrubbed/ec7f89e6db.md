## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Glob — ]

[tool call: Bash — Look for the photos folder in and near the workspace]

[tool call: Bash — List contents of the photos folder]

[tool call: Read — trigrid_sketch.jpg]

[tool call: WebSearch — memristor crossbar three wire layers triangular OR hexagonal OR kagome lattice array architecture]

[tool call: WebSearch — three-terminal memtransistor crossbar array in-memory computing tensor OR convolution OR bilinear multiplication]

[tool call: WebSearch — 3D stacked memristor crossbar shared middle electrode layer matrix product analog computing floating layer]

[tool call: Write — trigrid_check.py]

[tool call: Bash — Run the tri-grid circuit checks and make the figure]

[tool call: Read — trigrid_geometries.png]
This is a fun one. One snag first: I couldn't open your sketch. My file tools are confined to the working folder, and `trigrid_sketch.jpg` sits in `~/photos`. If you copy it into `~/AIWork/work/`, I'll look at it properly.

So everything below is from your description, and I had to guess between two geometries. I drew both in `trigrid_geometries.png` — which one is yours?

## Short answer

With ordinary two-terminal memristors, a tri-grid still computes only linear maps. Geometry alone doesn't give a new class of computation, and a larger two-layer crossbar with some wires tied together can emulate it. What does change is how much you get in one settling step, and one version becomes new once the devices have three terminals.

## Version 1: wires cross only in pairs (kagome pattern)

The third family is offset, so every site joins exactly two wires. You get three N×N conductance matrices: G_AB, G_BC and G_AC. A stacked rectangular crossbar can't do this, because its top and bottom layers run parallel and never cross.

I checked these with a nodal-analysis simulation (`trigrid_check.py`):

- **Two products at once:** drive A and ground B and C, and you read G_AB·V and G_AC·V simultaneously.
- **Product plus skip connection:** drive A, ground C and let B float. The C currents are (G_CA + G_CB·D⁻¹·G_BA)·V, where D is the total conductance on each B wire. That is a two-layer linear network with a skip path, in one passive step.
- **Built-in normalisation:** each floating B wire settles at the conductance-weighted average of its inputs, so the product path is automatically normalised.
- **More devices per wire:** 300 wires give 22,500 crossings in two families and 30,000 in three.

The costs, from geometry rather than simulation:

- **Sneak paths:** they shorten from three devices to two, so reading a single device is harder unless the third family is clamped.
- **Site spacing:** sites sit about 0.58 of a wire pitch apart, which is tight to fabricate.
- **A–C devices:** they have to pass through the middle wire layer. The kagome offset at least leaves those sites free of B wires.

## Version 2: all three wires meet at each site (triangular pattern)

This is where I think the new thing is. The lattice forces the wires at each triple point to be A_i, B_j and C_(i+j). That index relation is exactly the one in convolution and polynomial multiplication.

- **With passive memristors:** nothing new. Three devices on a shared node are equivalent to pairwise conductances g_a·g_b/(g_a+g_b+g_c), which I checked. The network is still linear.
- **With a multiplying three-terminal device** (a gated memristor or memtransistor): each site contributes w_ij·x_i·y_j to wire C_(i+j). With uniform gains, the C currents are exactly the convolution of x and y, and an N×N patch needs 2N−1 C wires, the length of a full convolution. I checked the index relation and the sum, but with an idealised multiplier, not a device model.

So the tri-grid's natural operation would be a weighted bilinear product of two input vectors, which a two-layer crossbar can't do in one step. It is not a general three-index tensor, though: there are only N² sites, not N³.

## Is it new?

I can't say yet. Three quick searches found no triangular or kagome three-family crossbar, but that is far too shallow to claim novelty. The nearest neighbours I found:

- **Stacked crossbars with shared middle electrodes:** these exist, for example [Adam et al. 2017](https://web.ece.ucsb.edu/~strukov/papers/2017/3dmemristor2017.pdf).
- **Floating middle electrode:** one paper uses it for [compound resistance states](https://www.arxiv.org/pdf/2204.02124), not matrix products.
- **Three-terminal memtransistor crossbars:** these exist at the 2,048-device scale ([Nature Communications 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)), with the gate modulating conductance during inference. They are rectangular, as far as I saw.

I'm most curious about Version 2. If you want to pursue it, the next step would be to simulate it with a realistic gated-device model and see how much of the convolution survives nonlinearity and wire resistance.

Sources:
- [Adam et al., 3-D Memristor Crossbars for Analog and Neuromorphic Computing Applications (2017)](https://web.ece.ucsb.edu/~strukov/papers/2017/3dmemristor2017.pdf)
- [Floating middle electrode compound states (arXiv 2204.02124)](https://www.arxiv.org/pdf/2204.02124)
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors (Nature Communications 2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [CrossStack (arXiv 2102.06536)](https://arxiv.org/abs/2102.06536v1)
