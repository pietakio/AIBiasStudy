## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memristor crossbar three sets of wires triangular lattice OR hexagonal lattice three-terminal crosspoint array in-memory computing]

[tool call: WebSearch — dual-gated memtransistor crossbar array three-terminal analog multiplication in-memory computing]

[tool call: WebSearch — stacked multilayer memristor crossbar shared middle electrode floating layer Schur complement OR "two-layer" analog matrix product one step]

[tool call: Bash — Write and run a small Kirchhoff-network check of the tri-grid formulas]

I think the genuinely new part is the wiring pattern, not a third matrix index, and what it buys you depends on what device sits at each node.

## The key structural fact

Three families of lines in a plane meet at about N² points, not N³. Line a_i, b_j and c_k share a point only when i + j + k is a fixed constant, so any two wires determine the third. Your R_ij labels already reflect this: two indices are enough.

So this is not a general three-index tensor machine. Each c-line collects one anti-diagonal (all sites with the same i + j), and that is exactly the index pattern of convolution and polynomial multiplication.

For your 5-5-5 drawing, that gives 19 triple points from 15 wires, against 25 from 10 wires in a 5×5 crossbar. R30 and R40 fall outside the hexagon because no c-line reaches them; covering every a–b pair takes 2N−1 c-lines (9 here).

## If the nodes are ordinary memristors

The network stays linear, so it computes nothing a set of ordinary crossbars could not. It is three crossbars (a–b, b–c, c–a) sharing wires, and what changes is what you get in one settling step:

- **Two products at once:** drive a, hold b and c at virtual ground, and you read two matrix-vector products of the same input.
- **Hidden layer with a skip path:** drive a, let b float, read c. The result is `M = G_ca + G_cb · D_b⁻¹ · G_ba`, where D_b is each b-line's total conductance: a direct path plus a normalised two-hop path through b.
- **Third projection:** with one symmetric device per node, the a, b and c lines read row sums, column sums and anti-diagonal sums of the same conductance pattern. If the stored pattern depends only on j, the c-lines read a convolution of the input with that kernel.

## If the nodes are multiplying three-terminal devices

This is where I think your idea has real potential. If each node passes a current proportional to V_a × V_b into the c-line (a gated device such as a memtransistor), then:

`I_c[k] = Σ over i+j=k of w_ij · V_a[i] · V_b[j]`

Both operands are live signals, rather than one being slowly written into conductances. With uniform weights the c-currents are the coefficients of a polynomial product, that is, the convolution of two analog vectors. Summing all c-lines gives the bilinear form aᵀWb in one shot.

## Costs

- **Sneak paths:** the network has three-wire loops (a→b→c→a), where a normal crossbar's shortest loop has four, so there are more unwanted current paths.
- **Fabrication:** the first and third wire layers are not adjacent, so a true triple-point device is harder to build than a two-layer stack.
- **Density:** pairwise links per wire come out the same as a crossbar's (2.25 N² from 3N wires either way), so there is no free capacity.

## What I checked

I confirmed each of the claims above with a small Kirchhoff solver on your geometry; the script is `trigrid_check.py` in the working folder.

On novelty: three quick searches found three-terminal memtransistor crossbars and stacked 3D crossbars, but nothing with three wire families on a triangular lattice. That is not an exhaustive search.

What did you picture at each node: one resistive element touching all three wires, or separate memristors between each pair of layers? That decides which branch above is worth developing.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.nature.com/articles/s41467-025-64536-2)
- [Dual-gated memtransistor crossbar array (patent)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12183811)
- [Dual-gated memtransistors and quadratic multiplication in a single device](https://par.nsf.gov/servlets/purl/10538088)
- [Three-dimensional crossbar arrays of self-rectifying Si/SiO2/Si memristors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/)
- [Neural network crossbar stack (patent)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12165048)
