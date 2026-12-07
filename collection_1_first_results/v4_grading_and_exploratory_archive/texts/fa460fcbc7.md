## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memtransistor crossbar three-terminal gated memristor array multiplicative in-memory computing]

[tool call: WebSearch — triangular OR hexagonal crossbar array three line families memristor]

[tool call: Bash — Simulate tri-grid geometry and node behaviors]

[tool call: Read — trigrid_lattice.png]

[tool call: Bash — Fix to true triangular lattice indexing and rerun]

[tool call: Read — trigrid_lattice.png]

Rachel, this is a lovely idea, and I think there's a real tile of something new in it 😊 I worked through your drawing and ran a small simulation. I'll start with the main result, since it surprised me.

## Main result: the tri-grid naturally computes convolutions and correlations

Every node in a triangular lattice sits on exactly one a-line, one b-line and one c-line. But only two of those indices are free, because the third follows from them. With a 60° lattice like yours, it's **k = i + j** (or i − j, depending on which way you number the green lines). So the green lines are really the **diagonals of an ordinary a-b crossbar**.

That has two consequences:

1. **It can't store a general 3-way tensor.** A full N×N×N tensor needs N³ cells, and a flat sheet only has about N² nodes. The tensor your grid holds is restricted to the "plane" i + j = k.
2. **That restriction is a gift.** Adding up along i + j = k is exactly the structure of **convolution and cross-correlation**. That's the operation behind filtering, signal processing, CNNs and polynomial multiplication.

Your hexagon also checks out. When each family has 5 lines, the region where all three overlap has **19 nodes** (versus 25 in a square crossbar). I've plotted it in `trigrid/trigrid_lattice.png`, with each node labelled by its (a, b, c) indices.

## Everything depends on the device at each node

A memristor has two terminals, but your nodes touch three wires. That forces a design choice, and the two options behave very differently.

**Option A: passive three-terminal node (something like a Y of resistors).**
I checked numerically that this is equivalent to three pairwise conductances (the standard star-delta equivalence). So the tri-grid becomes **three ordinary crossbars sharing the same nodes**: a-b, b-c and a-c.
- What it adds: you get three weights per node, and because of the 120° symmetry you can read in different directions (drive a and read b, drive b and read c, and so on).
- What it doesn't add: everything is still linear and symmetric, so it computes the same kind of thing as a normal crossbar.

**Option B: gated node, with one family acting as a gate.**
This is where the computation becomes genuinely different. Let the c-lines gate the a-to-b current, so each node passes a current of roughly W_ij · x_i · z_(i+j). Then each b-line collects:

  **y_j = Σ_i W_ij · x_i · z_(i+j)**

- With all weights set to 1, this is the **cross-correlation** of the signal x with the signal z. My simulation matches numpy's result exactly.
- With trained weights, it's a weighted correlation. That's a **bilinear operation**: two live inputs multiplied together, rather than one input times stored weights. A standard crossbar can't do that in a single step. It's close to what attention layers and gated neural network layers need.

Real devices for this exist. **MoS₂ memtransistors** are gate-tunable memristors, and a 2025 paper reported working crossbar arrays of them (up to 2048 devices) that use the gate during inference. What I couldn't find anywhere is a layout with **three line families at 60°**, where the gate lines run along the diagonals. So as far as my quick search shows, your geometry looks novel. It was only a quick search, though, not a proper prior-art review.

## Honest challenges
- **Fabrication:** three metal layers plus a three-terminal device at each node is harder to build than a standard crossbar.
- **Sneak currents:** in Option A, unwanted currents through neighbouring cells stay manageable only if every line is held at a fixed voltage during readout. Option B is better here, because the gate lines draw almost no current.
- **Uneven line lengths:** the c-lines cross different numbers of nodes (1 up to N, then back down), so their electrical loading varies.

## Where we could go next 🌱
- **Rhythm 2:** simulate a small Option B array with realistic memtransistor behaviour (non-linear gating, device-to-device variation) to see how accurate the correlation stays.
- **Rhythm 1:** what if the three families meet at triangle centres instead of at shared points (a kagome-style layout)? Then the k = i + j constraint loosens and the indexing changes. That's another turn of the kaleidoscope 🔮

Which way would you like to wander first? 💜

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS₂ memtransistors (Nat. Commun. 2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Dual-gated memtransistor crossbar array patent](https://patents.justia.com/patent/12183811)
- [Memristor having a triangular shaped electrode (different idea, two line families)](https://patents.google.com/patent/US8431921)
