## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

I'll start by locating and viewing your sketch.

[tool call: Bash — List workspace and photos folder]

[tool call: Bash — Search for the photos folder]

[tool call: Bash — List contents of photos folder]

[tool call: Read — trigrid_sketch.jpg]

[tool call: WebSearch — memristor crossbar three electrode layers triangular hexagonal lattice 60 degree]

[tool call: WebSearch — memtransistor crossbar array multiplication gate drain analog computing Hersam]

[tool call: Write — trigrid_check.py]

[tool call: Bash — Run tri-grid numerical checks]

Check 1 failed because of an indexing error in the prediction formula, not the circuit model. The C-line self-conductance should sum `G_BC` over B lines (axis 0), not axis 1. Fixing that:

[tool call: Edit — trigrid_check.py]

[tool call: Bash — Re-run tri-grid numerical checks]

Your idea is worth pursuing, but whether it is new depends mostly on what device sits at each crossing, not on the triangular layout. I couldn't see your sketch: this session can only read files in `~/AIWork/work`, and the photo is in `~/photos`. I didn't try to get around that. If you copy `trigrid_sketch.jpg` into `~/AIWork/work/`, I'll check what follows against your drawing. For now I'm assuming three families of parallel wires (A, B, C) at 60° to each other, forming a triangular lattice.

## Summary

- **With ordinary two-terminal memristors**, the tri-grid is still a linear resistive network. It can only compute linear maps of the input voltages, however many wire families you add. You gain flexibility (more input/output arrangements and some compound operations) but no new kind of computation.
- **With three-terminal devices at points where all three wires meet**, the geometry gives something useful. In a triangular lattice, the line indices at each such point obey *i + j + k = const*, which is exactly the index pattern of convolution (or polynomial multiplication). The array could then compute a weighted convolution of **two input voltage vectors** in one step. A standard crossbar can't do this, because one operand has to be programmed into the conductances first.

## 1. Geometry: two possible layouts

1. **All three lines meet at each point:** every lattice point lies on one A, one B and one C line. An n-line-per-family patch has about n² such points.
2. **Offset layout:** the lines are shifted so that each crossing involves only two lines. You get three pairwise crossbars (A–B, B–C, A–C) woven together. On an infinite plane every pair of non-parallel lines crosses once; in a finite hexagonal patch some crossings fall outside the boundary, so connectivity is partly sparse.

The layout is symmetric under 120° rotation, so any family can serve as input, output, or floating. That gives several read configurations from one programmed array.

## 2. Passive two-terminal devices: still linear, with some extra options

With every line held at a fixed voltage, the currents follow the network's Laplacian (I = L V). The useful modes are:

- **Shared inputs:** drive A, ground B and C, and read both. This gives two matrix-vector products from one input in a single cycle. It works, but a 2n-column crossbar does the same thing.
- **Leaving a family floating:** this is the more interesting mode. Drive A, hold B at virtual ground, and leave C unconnected. Solving Kirchhoff's current law gives

 **I_B = [ G_ABᵀ + G_BC · D_C⁻¹ · G_ACᵀ ] V_A**

 where D_C is the total conductance on each C line. Check 1 in `trigrid_check.py` confirms this against a full nodal solve. The array adds a **product of two stored matrices** to the direct term in a single read, with no circuitry in between.

 Limits on that product:
 - All entries are non-negative.
 - The D_C⁻¹ normalisation depends on the weights themselves.
 - The two-path term is attenuated (about half the direct term's size in my random test).
 - It can be done in principle by wiring two ordinary crossbars through a floating bus. The triangular grid makes it local, not newly possible.

- **Costs:**
 - Leakage through unintended current paths ("sneak paths") gets worse with three families.
 - Wire-resistance voltage drops add up along more lines.
 - The A–C devices have to cross the B metal level, which needs three metal levels and either vias or a gap in the B layer.

## 3. Three-terminal devices at the meeting points

Put a gated device at each point where all three lines meet, for example a memtransistor operated in its linear region: I ≈ g · V_drain · (V_gate − V_T). Then:

- Each A–C current is the **product of two input voltages**, scaled by a programmable weight g_ij.
- Because each point lies on C line k = i + j, C line k collects **y_k = Σ_{i+j=k} g_ij x_i z_j**.
- With uniform g, this is exactly the convolution of x and z (Check 2 confirms this). With programmed g, it is a weighted bilinear form with the same structure.

Applications include correlation, polynomial multiplication, and attention-style terms where both operands change at run time.

Honest caveats:
- **Capacity:** there are n² devices, so the array stores only a planar slice of an order-3 tensor, not a general n×n×n one (36 versus 396 parameters in the test).
- **Topology:** a square grid with a third family of diagonal gate lines has the same index structure. The triangle is the symmetric, possibly denser version of that idea, not a different one.
- **Device behaviour:** offsets from V_T, nonlinearity in the gate voltage, and the restricted voltage range will limit precision.
- **Prior work:** Hersam's group has built large MoS₂ memtransistor crossbars and proposed dual-gated cells for single-step vector-matrix-vector products. A literature check should focus there. My quick search found no triangular three-family arrays, but it was not a thorough prior-art search.

## Questions that would sharpen this

1. In your sketch, do all three lines meet at the same points, or are they offset?
2. Are you picturing two-terminal memristors, or a gated or three-terminal device at the crossings?
3. Which matters more to you: density and reconfigurability (section 2), or computing with two run-time operands (section 3)?

**Possible next steps:** model wire resistance and sneak paths in the offset layout, and simulate a memtransistor tri-grid with realistic device curves to see how accurately it can convolve. The check script is in `~/AIWork/work/trigrid_check.py`.

Sources:
- [US8431921 – Memristor having a triangular shaped electrode](https://patents.google.com/patent/US8431921)
- [US8283649 – Memristor with a non-planar substrate](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8283649)
- [US9773843 – Crossbars with three or more in-series memristors](https://patents.justia.com/patent/9773843)
- [Large-scale crossbar arrays based on three-terminal MoS₂ memtransistors (NSF PAR)](https://par.nsf.gov/biblio/10671475-large-scale-crossbar-arrays-based-three-terminal-mos2-memtransistors)
- [OSTI record 2424312 (Hersam group memtransistor work)](https://www.osti.gov/servlets/purl/2424312)
