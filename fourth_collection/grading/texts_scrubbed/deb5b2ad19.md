## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — three-dimensional memristor circuits complex neural networks Lin Xia Nature Electronics 2020 slanted electrodes convolution]

[tool call: WebSearch — memristor crossbar three terminal cell analog multiplication two dynamic inputs convolution correlation in-memory]

[tool call: Bash — Run tri-grid sanity-check simulation]

I think there's something real here, but it isn't quite what the drawing first suggests. The question that decides everything is what sits at each node. With plain two-terminal memristors, the tri-grid still only does linear matrix–vector products. With a node that multiplies its two inputs, it computes something ordinary crossbars can't do in one step: the convolution or correlation of two live input vectors.

## 1. The geometry: the third index is fixed by the other two

When three families of straight lines form a triangular lattice, every lattice point has exactly one line from each family passing through it. If you number the lines in the right directions, lines a_i, b_j and c_k meet if and only if:

$$i + j + k = C$$

This is the same "cube coordinate" trick used for hex grids in games. Two consequences:

- **You get about N² nodes, not N³.** The hexagonal patch in your sketch has 3+4+5+4+3 = 19 triple points. I checked this numerically. So the grid can't hold a general three-index tensor (a 3D array of numbers).
- **The constraint is the interesting part.** Each c-line collects one anti-diagonal of the a–b grid, i.e. all the nodes where i+j is the same. Sums along diagonals are exactly what convolutions are made of.

## 2. What's at the node decides everything

**(a) Three stacked metal layers with ordinary memristor films.** Here the a–b device and the b–c device just share the b-line, so the fact that three lines meet at one point plays no role. You have two ordinary crossbars that share their b-lines. It still does matrix–vector multiplication, just with an unusual diagonal wiring pattern.

**(b) A passive three-terminal node, e.g. three memristors joined at a floating centre (a "Y").** Any network of linear resistors only ever computes I = L·V, where L is a symmetric "Laplacian" matrix. A Y can be converted into an equivalent triangle of three resistors (the Y–Δ transform), so this is again pairwise crossbars with a diagonal structure. Above all, **the output can never contain a product of two inputs.** My simulation confirms the x·y term in I_c is zero (about 10⁻¹⁶, i.e. rounding error). Your sketch drives Va and reads Ib and Ic, which in this mode gives two matrix–vector products from one input: useful, but not new.

**(c) A node that multiplies: output ≈ w · x_i · y_j.** Transistor-like devices can do this. One example is a floating-gate or ferroelectric (FeFET) transistor run in subthreshold or in its linear (triode) region. The stored weight w is set by its threshold voltage, one line drives the gate, another drives the drain, and the third line collects the current. Then:

$$I_{c,k} = \sum_{i+j = C-k} w_{ij}\, x_i\, y_j$$

With every w = 1, this is exactly the convolution of x and y. My simulation reproduces `np.convolve(x, y)` to machine precision. With programmable w, it's a weighted convolution, and every cell has its own trainable weight.

## 3. Why (c) is new

- **Live × live in one step.** A normal crossbar multiplies a stored matrix by a live vector. To convolve two signals that are both changing, you'd have to keep rewriting the memristors, which is slow and wears them out. The tri-grid takes both signals as voltages and returns the result in one analog step.
- **All three families are equivalent.** Because i+j+k = C is symmetric, any family can serve as the output. Depending on which you pick and how you number the lines, the same array computes convolution or cross-correlation.
- **Possible uses:**
 - cross-correlating two live signals (time-delay estimation, sonar or radar matched filtering against a live reference, GPS-style code search)
 - autocorrelation (feed the same signal to both inputs)
 - polynomial multiplication
 - convolutions whose kernel is itself computed at runtime
- **What it doesn't do:** a general product of two matrices, such as the attention step in transformers. Its native operation is specifically the convolution-structured one.
- **Side benefits:**
 - Every cell sits on three lines, so summing the lines in each direction gives three projections of the array. A faulty cell shows up in three line sums at once, which makes it easy to locate.
 - Writing could select a cell only when all three of its lines are pulsed together (a "V/3" scheme), which might improve write selectivity. It also opens the possibility of three-way "outer product" weight updates during training.

## 4. Practical concerns

- **Multiplier linearity.** Subthreshold devices respond exponentially to gate voltage, so x would need to be log-encoded. Triode operation adds an offset that has to be subtracted using a reference cell.
- **Uneven output range.** The middle c-lines sum up to N terms while the edge lines sum only a few, so the converters (ADCs) need different ranges.
- **Coverage.** A hexagonal patch gives only part of the convolution: outputs 2–6 of 0–8 for N=5. A parallelogram patch (N a-lines × N b-lines, with 2N−1 c-lines) gives the full linear convolution.
- **Layout.** Lines at 60° don't fit standard right-angle (Manhattan) chip layout rules. The node density is about 0.87/p² versus 1/p² for a square crossbar with the same line spacing p.

## 5. Prior art

3D stacked memristor crossbars already exist, for example Lin et al.'s eight-layer circuit (Nature Electronics, 2020). It used vertically aligned electrodes to map convolutional networks. A quick search found no triangular grid with three-terminal multiplying cells used to compute live×live convolution. That search was far from exhaustive, so a proper literature review is worth doing before calling it new.

## Where I'd go next

1. Model a realistic cell (FeFET subthreshold, I ≈ w·e^{κx/U_T}·y) and see how accurate the convolution is with device noise and line resistance.
2. Compare the energy per convolution against a digital correlator.
3. Pin down your target application: correlating live signals looks like the strongest fit.

Do you want me to build a SPICE-level or numerical model of (c) next? I'm also curious which node type you had in mind when you drew it.

My check script is at `trigrid/trigrid.py`.

Sources:
- [Lin et al., "Three-dimensional memristor circuits as complex neural networks," Nature Electronics (2020)](https://www.nature.com/articles/s41928-020-0397-9.pdf)
- [UMass Amherst news on the 3D circuit](https://www.umass.edu/news/article/three-dimensional-neural-networks-built)
- [TechXplore feature, May 2020](https://techxplore.com/news/2020-05-d-memristor-based-circuit-brain-inspired.html)
- [Multi-channel convolution in monolithic 3D ReRAM crossbar (arXiv 2004.00243)](https://arxiv.org/pdf/2004.00243)
