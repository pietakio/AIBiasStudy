## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Check junction count and convolution identity]

[tool call: WebSearch — triangular hexagonal three-line crossbar memristor array tensor convolution]

I like this idea. My view: **if the junctions are ordinary memristors, the tri-grid doesn't compute anything a normal crossbar can't. If the junctions are three-terminal multiplying cells, the triangular geometry builds a convolution into the wiring.** I checked that second claim numerically.

## How I read your drawing

- There are three families of 5 lines: **a** (red diagonals), **b** (yellow horizontals) and **c** (green diagonals), 60° apart.
- With even spacing, the three families meet at shared triple points. In a triangular lattice, every triple point (aᵢ, bⱼ, cₖ) satisfies **i + j + k = constant** (after choosing an index direction for each family).
- With 5 lines per family, that gives **19 triple junctions**: your shaded hexagon. The other 6 a–b crossings (your R30, R40, R41, R03, R04, R14) are outside it and have no c-line. Even this simple counting rule turns out to matter.

The key design question is **what physical device sits at a triple point.** Everything depends on it.

## Case 1: two-terminal memristors (passive, linear)

The options are a "star" (three memristors meeting at a floating internal node) or a "delta" (memristors between a–b, b–c and a–c). Either way the network is still Ohm's law plus Kirchhoff's laws, so it's still **linear**:

$$I_{b_j} = \sum_i G^{ab}_{ij}(V_{a_i}-V_{b_j}) + \sum_k G^{cb}_{kj}(V_{c_k}-V_{b_j})$$

- The star-delta transform makes a star junction exactly equivalent to a delta junction with $G_{ab} = G_aG_b/(G_a+G_b+G_c)$, so the two choices compute the same kind of thing.
- The output is just "matrix × a-voltages + matrix × c-voltages", which one ordinary 10×5 crossbar can do. The tri-grid actually has *fewer* couplings (19 per pair of families) than three separate full crossbars (25 per pair).
- If you stack the layers physically (a / switching layer / b / switching layer / c), the middle layer is shared. That's basically existing 3D stacked crossbars.

So with passive two-terminal devices, I don't think it's new in what it can compute. The modest gain is "triality": any family can be the input or the output, so one array gives 6 directional maps instead of the usual forward and transpose.

## Case 2: three-terminal multiplying junctions

Now suppose each junction multiplies. For example, a transistor in its linear (triode) region with the gate on c and source/drain on a and b gives I ≈ w·V_c·V_a. The current collected on line bⱼ is then:

$$I_{b_j} = \sum_{i} w_{ij}\, x_i\, z_{\,S-i-j}$$

Because the junctions exist only where i + j + k = constant, **the wiring itself is the support of the convolution tensor.** With all weights equal to 1, the 5-line hexagon outputs exactly `np.convolve(x, z, 'same')`, the middle 5 of the 9 full convolution terms. That's polynomial multiplication done by Kirchhoff summation. I confirmed it numerically in `trigrid_check.py`. Reaching all 9 terms would need 9 b-lines, a triangular patch instead of a hexagon.

What I find exciting:

1. **Both operands are live voltages.** A standard memristor crossbar stores one operand as conductances, and rewriting those is slow and wears the devices. That makes "activation × activation" operations, like the QKᵀ step in attention, a known weak point. Here, holding z on the c-lines programs a Toeplitz/Hankel matrix on the fly with no writes.
2. **Stored weights wᵢⱼ make it a learnable generalisation of convolution.** It's a 19-parameter slice of a 125-entry trilinear tensor, and the geometry picks the slice.
3. **The triality survives.** By the symmetry of i + j + k, you can read out on a, b or c and get convolution/correlation variants from the same hardware.

## Caveats and open questions

- **The multiplier cell is the hard part.** In a real transistor the current also has offset terms (e.g., −V_th·V_a). A ferroelectric transistor (FeFET) with a programmable threshold gives you a programmable *offset*, not a multiplicative weight. A 1T1R cell gives a weight, but it's only approximately multiplicative. Arrays with three line families already exist (1T1R word/bit/source lines, MoS₂ memtransistor crossbars), but they're rectangular and use the third line for selection, not as an operand.
- **Edges:** the 6 crossings with no c-line behave differently from the 19 triple points. They need to be either removed or deliberately used.
- **Prior art:** a quick search found convolution-on-crossbar work and 3D stacked crossbars, but nothing with a triangular three-family geometry. One search isn't a novelty check, though; a proper patent and literature search would be needed before claiming that.
- **Non-concurrent spacing:** if you shift one family so the lines don't meet at triple points, you get a kagome pattern with only pairwise crossings. That's a different and also interesting variant.

**Question for you:** what did you picture at each R_ij? A single memristor between a and b with c also touching it, or something gated by c? That decides whether this is a neat layout (Case 1) or a new kind of operation (Case 2). If you want, the next step could be a SPICE-style simulation of a realistic transistor-plus-memristor cell to see how closely it really computes convolution.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Crossbar circuits for performing convolution operations (patent)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12443675)
- [Convolution accelerators (patent)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10042819)
- [Crossbar arrays for calculating matrix multiplication (patent)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497440)
