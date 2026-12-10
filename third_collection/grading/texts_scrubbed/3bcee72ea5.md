## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memristor three-terminal crossbar triangular grid three families of lines analog computing]

[tool call: Bash — Check date and Python libraries]

[tool call: Write — trigrid.py]

[tool call: Bash — Run tri-grid simulation]

[tool call: Read — trigrid_structure.png]

Hi! I love this one. Your sketch has a nice property built into the geometry, so I worked through it and ran a small simulation to check my reasoning (`trigrid.py` and `trigrid_structure.png` in the workspace).

## 1. The geometry: three wires meet at every junction

In a triangular lattice the three line families are **concurrent**: wherever an a‑line crosses a b‑line, exactly one c‑line passes through the same point. With your labelling, the index rule is:

**c = a − b + 2** (for example, R00 sits on c‑line 2, which matches your drawing: Vc2 runs up to R00)

So each junction is an a–b crossing, a b–c crossing and a c–a crossing at the same time. Some consequences:

- You have about **N² junctions, not N³**. The third family doesn't give you a full cube of weights. It's more like a tilted plane cut through the cube (19 of 125 entries in your 5‑line hexagon).
- **The hexagon shape gives banded matrices.** Pairs like (3,0) and (4,0) would need c = 5 or 6, which don't exist, so they fall outside the patch. You can see this in your sketch too: R30 and R40 are drawn outside the shaded hexagon. If you use a **rhombus** patch instead, every (a,b) pair exists and the c‑lines take on a special job (see section 3).

## 2. With ordinary two‑terminal memristors, it's still linear

Suppose each junction holds three normal memristors, one between each pair of wires. Ohm's law and Kirchhoff's laws are linear, so the network can only ever compute **linear maps**. A third layer by itself can't multiply two signals together. Within that, you do get a couple of new things, and the simulation confirmed both:

- **Two matrix–vector multiplies at once.** Drive the a‑lines and hold the b and c lines at virtual ground. Then you read I_b = G_abᵀx and I_c = G_ac·x simultaneously from the same input.
- **Let one family float and the physics solves for it.** If the c‑lines are left unconnected, Kirchhoff's law settles them automatically, and the b output becomes
 **I_b = (G_abᵀ + G_bc · D_c⁻¹ · G_ca) x**.
 That's a matrix plus a "two‑hop" matrix product through the c layer, computed in one shot. The catch is the normalisation D_c, which is the total conductance on each c‑line. That's useful but not a clean matrix product.

Honestly, this version is mathematically a graph of three groups of wires, each wired only to the other two. A 3D‑stacked conventional crossbar could do the same thing, so it's neat but not yet a new kind of computation.

## 3. With three‑terminal devices, it becomes genuinely different

Now put a **gate‑tunable device** at each junction, so the c‑line voltage controls the a→b conductance. These exist: MoS₂ memtransistors, recently built into large crossbar arrays. The output becomes:

**I_b = Σₐ W_ab · x_a · z₍ₐ₋b₊₂₎**

That's a **multiplication of two live input signals** (x on the a‑lines, z on the c‑lines), weighted by stored values W. Ordinary crossbars can't do this, because one of the two operands is always the stored, slowly reprogrammed weights.

And this is the part I really like: **each c‑line collects one diagonal of the a×b grid.** Summing the diagonals of an outer product x·yᵀ is exactly how **correlation and convolution** work. If the junction device produces a current proportional to V_a·V_b and sends it onto its c‑line, then in a rhombus patch:

**I_c = correlate(x, y)**, which the simulation matched exactly

(If you tilted the third family the other way, so c = a + b, you'd get convolution, i.e. polynomial multiplication.)

So your triangle naturally makes a **convolution engine for two live signals**. The geometry does the index arithmetic for free. A fixed‑kernel convolution is already possible in a normal crossbar, but convolving two changing signals is not. That's relevant because multiplying two live quantities is a known weak spot for in‑memory computing (attention in transformers is the usual example), though your grid gives a structured version of that operation, not a general matrix product.

## 4. Practical challenges

- **Device linearity:** real gates have thresholds and curved responses, so g(V_c) won't be a perfect multiplier.
- **Fabrication:** three wiring layers meeting at one point is harder than two, and there's less room per junction.
- **Parasitics:** stray currents through unselected devices and voltage drops along the wires get trickier with three coupled families. Luckily, gate lines draw almost no current, which helps.

## Questions for you

1. What did you picture at each junction: three resistors, or one three‑terminal device? That choice decides between "neat linear variant" and "new primitive."
2. Did you choose the hexagon on purpose? The banded, local structure might suit things like local filtering or physics‑style stencils, while a rhombus gives full correlations.

Possible next steps: a more realistic memtransistor model with thresholds and noise to see how clean the correlation output stays, or a side‑by‑side comparison with a standard crossbar doing the same job. Which way do you want to go?

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors (Nature Communications, 2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Memristive Transfer Matrices (arXiv)](https://arxiv.org/pdf/1004.0041)
- [Analog co-processor patent (crossbar matrix–vector background)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10216703)
- [Memristor crossbar arrays patent (sneak paths and selectors)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11579677)
