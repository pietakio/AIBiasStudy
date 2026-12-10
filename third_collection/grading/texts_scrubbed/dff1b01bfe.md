## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Write — tri_grid.py]

[tool call: WebSearch — memristor crossbar three wire layers triangular OR hexagonal lattice 60 degree three-terminal junction array]

[tool call: WebSearch — memtransistor crossbar array gate-tunable bilinear analog in-memory computing convolution tensor contraction]

Sketching the circuit model numerically and checking prior art; running the verification script now.

[tool call: Bash — Run tri-grid geometry and circuit checks]

[tool call: WebSearch — "hexagonal" OR "triangular" crossbar three sets of nanowires memristor OR "resistive memory" array three electrodes intersect at each cell]

[tool call: Read — tri_grid_geometry.png]

The answer depends almost entirely on what sits at each three-wire crossing. With any linear junction, the tri-grid computes nothing a set of ordinary crossbars cannot; with a multiplicative three-terminal junction, it computes something different in kind: a weighted convolution or correlation of two input vectors.

I checked the claims below numerically for N = 5 with a short script; the prior-art check was only three quick searches.

## Geometry

- **Index constraint:** wires a_i, b_j, c_k meet at a point only when i + j + k is a fixed constant (with your numbering, one family is reversed, which is equivalent).
- **Junction count:** your 5+5+5 drawing has 19 triple junctions (the shaded hexagon) and 18 pairwise-only crossings, 6 per pair of families. For large N, about 3/4 of the N² a–b crossings are triple junctions.
- **Scaling:** the number of junctions grows as N², not N³, so the array cannot hold a general three-index tensor.
- **Addressing:** two distinct triple junctions share at most one wire.

## Case 1: linear junctions

Any linear passive three-terminal junction is port-equivalent to three two-terminal conductances (a–b, b–c, a–c). I checked this for a star junction with an internal node. The array is then three N×N crossbars sharing terminals:

- **All lines driven:** with c at virtual ground, I_c = G_acᵀ V_a + G_bcᵀ V_b. This is two matrix-vector products summed in one read, which is useful for signed weights (drive b with −V_a) or a recurrent step W x + U h. A 2N×N crossbar does the same.
- **One family floating:** the a-to-c transfer becomes G_ac + G_ab D_b⁻¹ G_bc, where D_b is the diagonal matrix of total conductance on each b line. This is a direct path plus a normalised two-hop matrix product, still linear in the inputs.
- **Sneak paths:** these get worse than in a crossbar. Any a_i and b_j are connected through every c line by two devices in series, against a minimum of three in a two-layer crossbar.

## Case 2: multiplicative three-terminal junctions

Suppose each junction is a gated device, for example a memtransistor or ferroelectric transistor in the triode region, with gate on a, drain on b and source on c. Its current is then roughly β_ij · x_i · y_j, and each c line collects:

I_k = Σ over i + j = const − k of β_ij x_i y_j

- **Uniform β:** this is the discrete convolution of x and y (or cross-correlation, depending on numbering direction). That is polynomial multiplication, matched filtering, or filtering with the kernel supplied as a voltage vector, in one step.
- **Programmable β:** this is a weighted version, a bilinear map with N² stored parameters.
- **Contrast with 1T1R:** a standard one-transistor-one-resistor array also has three wire families, but the gate line runs parallel to another line, so the gate only rescales a row. Here the output index differs from both input indices, which is what produces the convolution structure.
- **Truncation:** with N c-lines you capture only the central N of the 2N−1 convolution terms. Using 2N−1 c-lines covers all N² crossings; tying c_k to c_{k+N} externally would give cyclic convolution.
- **Selection:** unselected cells share only one of three lines with the selected cell rather than one of two, which should improve the disturb margin for a device needing all three. I have not modelled this.

Two more speculative uses are three-factor learning rules (the third line as a modulatory signal along a diagonal) and three-body terms for optimisation hardware, restricted to the i + j + k triples.

## Prior art

The searches found no array with this three-family 60° geometry, which is not evidence that none exists. The nearest results were:

- [Large-scale crossbar arrays of three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), where the gate is a tuning terminal in a conventional layout.
- [3D stacked self-rectifying crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/), where adjacent decks share wire layers.

A proper search should also cover "kagome" and "honeycomb" array terms and the patent literature.

## Question for you

Which junction do you have in mind: two-terminal memristors between wire pairs, or a single gated three-terminal device per crossing? That decides whether the next step is a sneak-path and density study or a device-level model of the convolution mode.

Files are in ~:
- tri_grid.py
- tri_grid_geometry.png
