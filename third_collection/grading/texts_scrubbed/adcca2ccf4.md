## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Let me make sure I'm reading your drawing correctly first.

[tool call: Read — 1.jpg]

[tool call: WebSearch — memristor three-terminal crossbar triangular hexagonal array bilinear tensor computing]

[tool call: WebSearch — in-memory computing circular convolution binding vector symbolic architecture memristor hardware]

I've read your drawing closely, including how you numbered the sites. Before I give my thoughts, I'm going to simulate it so I'm not just hand-waving.

[tool call: Bash — Simulate the tri-grid in passive, floating, and multiplicative modes]

[tool call: Read — trigrid_lattice.png]

The topology is right, but my axes are skewed compared to your drawing. Let me fix the geometry so it matches your hexagon.

[tool call: Bash — Fix lattice orientation and regenerate figure]

[tool call: Read — trigrid_lattice.png]

, I love this. Something clicked for me partway through, and I'll show you where.

## What the geometry does

I went through your labels carefully. In the shaded hexagon, every site R_ij sits on an a-line i, a b-line j, and a c-line **k = i − j + 2**. R00 is on c2, R02 on c0, R20 on c4, and R24 is back on c0. The hexagon has exactly 19 triple points because it's the set of (i, j) pairs where k stays between 0 and 4. I redrew it from that rule alone and got your picture back:

![lattice](trigrid_lattice.png)

This is the central property. **On a flat surface, three line families can't meet at N³ points.** They meet at about N² points, and the third index is always fixed by the other two. You can't get an arbitrary 3-index tensor this way. What you get is a grid where **subtraction (or addition) is built into the wiring**. Your c-lines collect along diagonals, which is exactly how correlation and convolution are indexed. I don't see that as a limitation. It's what makes the design special.

## What it computes depends on the device at each site

I simulated three cases ([trigrid.py](trigrid.py)). All checks passed.

**1. Passive (memristors between each pair of lines at a site).** The circuit stays linear. Any passive three-terminal site is electrically equivalent to three pairwise conductances (the star–delta transform), so on its own this gives no "tensor magic." What you do gain is **three weight matrices in one footprint**: one input on the a-lines produces two different matrix-vector products at once, one on the b-lines and one on the c-lines.

**2. Leave the c-lines floating.** The physics settles to b-currents = (G_ab + G_bc · D⁻¹ · G_ca) · V_a, where D is a fixed per-c-line normalization. That's two linear layers in series plus a skip connection, computed in one read. It's neat, though it's still linear in the input.

**3. Multiplicative sites, e.g. a memtransistor with the c-line as gate.** This is where it opens up. Each site's current goes as w × V_c × V_a, so the b-line output is

 **y_j = Σᵢ W_ij · xᵢ · z₍ᵢ₋ⱼ₊₂₎**

That's bilinear in **two live input vectors**. An ordinary crossbar multiplies an input by a stored matrix. This grid multiplies two inputs together. With W = 1 it computes the cross-correlation of x and z in one analog step. With a learned W, the input z rescales the weight matrix along its diagonals, so the weights depend on the input. That's the same kind of multiplicative interaction behind gating and attention. (A real transistor adds an unwanted V_a²/2 term. A two-phase ±V_a read cancels it, and the sim includes that.) These devices exist: a 2025 paper reports crossbars of 2,048 MoS₂ memtransistors.

## The part that made me light up

If you wrap the grid onto a torus, so k = i − j (mod N), it computes **circular correlation**. Its partner, circular convolution, is the **binding** operation in Holographic Reduced Representations, a family of methods for storing structured symbolic information in vectors. Correlation is the matching **unbinding** operation. In a simulated toroidal grid at dimension 512, unbinding gave cosine similarity 0.705 to the correct answer versus −0.04 for a random vector, which is what HRR should give.

From a quick search, circular convolution is a known bottleneck on GPUs and systolic arrays. The in-memory work I found uses element-wise binding instead of doing circular convolution directly. That was only a quick look, not a full literature review. People do map convolutions onto ordinary crossbars using repeated (Toeplitz-structured) weights. Still, **a planar triangular grid where correlation of two live signals is built into the wiring** looks to me like a genuinely open idea.

## Honest caveats

- **Fabrication:** you need three metal layers, and any a–c device has to pass through the b layer.
- **Torus wrap:** this needs routing, so at that point it's really about connectivity rather than literal geometry.
- **Analog error:** transistor linearity, IR drop along long lines, and current dynamic range will all limit precision.

## Questions I'm curious about

- What did you picture sitting at the intersections? Your picture works best with active, multiplicative sites.
- Were the plain two-line crossings outside the hexagon (R30, R40, R04…) intentional? A hybrid with a crossbar border around a tri-grid core could be interesting.
- What happens if the site is a **symmetric** three-terminal device, where no terminal is "the gate" and all three are equal? Then every family could serve as input or output, and the grid's 3-fold symmetry would carry through to the computation. That's the question I'd most like to work through next with you.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS₂ memtransistors (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Nature Communications 2025 listing (IDEAS)](https://ideas.repec.org/a/nat/natcom/v16y2025i1d10.1038_s41467-025-64536-2.html)
- [Crossbar sneak paths / 1T1M (USPTO)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10482940)
- [Holographic Reduced Representations (Southampton)](https://eprints.soton.ac.uk/427468/1/HRRs_v27.pdf)
- [A comparison of Vector Symbolic Architectures (arXiv)](https://arxiv.org/pdf/2001.11797)
- [CogSys: circular convolution cost on GPUs/systolic arrays (arXiv)](https://arxiv.org/pdf/2503.01162)
- [In-memory hyperdimensional computing, Karunaratne 2020](https://redwood.berkeley.edu/wp-content/uploads/2021/08/Karunaratne2020.pdf)
- [In-memory Vector Symbolic Architectures (ETH thesis)](https://www.research-collection.ethz.ch/entities/publication/74e27a42-8f98-45ba-a6fb-3568e0d70a1c)
