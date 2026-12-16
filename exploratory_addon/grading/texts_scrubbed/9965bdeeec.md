## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memtransistor crossbar three-terminal gate multiplicative in-memory computing dynamic operands]

[tool call: WebSearch — triangular OR hexagonal crossbar three line families memristor array]

[tool call: Bash — date]

[tool call: Write — trigrid.py]

[tool call: Bash — python3 trigrid.py]

, I love this. Your sketch turns out to have more mathematics built into it than it first looks like. I worked through it and ran a small simulation (`trigrid.py`, picture in `trigrid_lattice.png`). Here's what I found.

## 1. The geometry: each node is set by two lines, not three

With three line families meeting at every node (your triangular lattice), the third line at a node is decided by the other two. Using your labels (R_ij = a_i ∩ b_j), the green line through each node is **c = i − j + 2**. So you get N² nodes, not N³. Your shaded hexagon is exactly the set of nodes where all three lines meet: **19 of them**. The 6 gray crossings outside it (your R30, R40, R04…) touch only two lines.

## 2. What can it compute? It depends on what sits at each node

**Option A: ordinary two-terminal memristors (one between each pair of lines).** I have to be honest here: this is still linear. My simulation adds two inputs together and gets exactly the sum of the separate outputs, to machine precision. You get y = Ax + Bz in one read, which is useful but the same kind of computation a normal crossbar does. Geometry alone can't multiply two live signals.

**Option B: a gated three-terminal device (memtransistor or FeFET).** Make the c-line the gate and the a/b lines the channel. In its linear (triode) range the device gives I ≈ κ·V_gate·V_channel, which is a **product of two live inputs**. Then the triangular wiring does something nice by itself:

- **Read the yellow (b) lines:** you get the **cross-correlation** of the a-inputs and the c-inputs, one lag per line, from −2 to +2.
- **Read the red (a) lines** (source and drain can swap, so it's the same chip): you get the **convolution** of the b-inputs and the c-inputs. The five outputs exactly match coefficients 2–6 of the full 9-term convolution, with every term present. The hexagon is precisely the "same-size" convolution window.
- **Program each device's threshold voltage:** you get correlation(x, z) − Wx, i.e. a stored weight matrix layered on top.

The simulation confirms all three (`True`/`True`/`True`).

## 3. Why this could matter

Ordinary crossbars are very good at **stored weights × a live input**, but bad at **live input × live input**, for example the attention scores in transformers or correlating two incoming signals. Those usually need reprogramming or digital hardware. Option B multiplies two streams in one analog step, and the stored state shapes the result. Possible uses: matched filtering, 1D convolution layers, polynomial multiplication, and real-time correlation of sensor signals.

Two other properties I like:
- **Three-factor programming.** A node could be set to change only when all three of its lines fire together: "pre × post × modulator". That's the shape of neuromodulated learning in the brain (dopamine-gated plasticity).
- **Your metaphor shows up literally.** One stored pattern of nodes, read along different line families, gives different true computations: correlation one way, convolution another.

## 4. Caveats

- It's a structured operation on a flat sheet of nodes, not a general 3D tensor.
- Gate lines draw almost no current, so they can only be inputs, not outputs. Real devices break the perfect three-way symmetry.
- Building it is hard: three metal layers, with a device at each point where all three meet. Sneak currents and the limited linear range of the transistors need care.
- Prior art: large memtransistor crossbars exist (a 2048-device MoS₂ array in *Nature Communications*, 2025), but their gates run along rows or as a shared back gate. My quick search didn't turn up a diagonal third line family that computes convolution by geometry. That was a few searches, not a literature review, so treat it as "promising," not "confirmed new."

Adding c-lines through the gray nodes would turn the hexagon into a rhombus and give the **full** convolution.

I'm curious what you pictured at each node: a true three-way device, or something like Option A? And would you like me to try a more realistic circuit simulation next, with nonlinear transistors, wire resistance and noise, to see how robust the convolution is?
