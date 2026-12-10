## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — memristor crossbar three-layer triangular lattice hexagonal three terminal tensor array]

[tool call: WebSearch — memtransistor crossbar gate line multiplicative in-memory computing correlation convolution two input vectors]

[tool call: Bash — Simulate the tri-grid lattice and its two modes]
This is a lovely idea and I've really enjoyed working through it I checked the geometry with a small simulation (`trigrid/trigrid.py`). The short version: whether this is genuinely new depends on what sits at the junctions. With plain two-terminal memristors, the tri-grid is still a linear system, but it can do one new thing. With three-terminal devices it computes something a normal crossbar can't.

## 1. Your drawing has a hidden structure

You labeled each crossing R_ij (where line a_i meets line b_j). Tracing your green lines, c-line k runs through exactly the crossings where **k = i − j + 2**. So:

- **The c-lines are the diagonals of the a–b matrix.** The third layer automatically groups the matrix entries by diagonal.
- **19 crossings have all three lines** (the shaded hexagon). The other six (R03, R04, R14, R30, R40, R41) only have an a-line and a b-line. You labeled exactly those six as outside the hexagon, with dashed lines, so you'd already spotted this.
- **The hexagon is a slice of a cube.** If you count the b and c lines from the other end, every triple junction satisfies i + j′ + k′ = 6. That's the middle slice of a 5×5×5 cube, and slicing a cube perpendicular to its body diagonal through the center gives a hexagon. So the tri-grid isn't a full 3D grid of N³ weights. It's a flat 2D slice through one, roughly (3N²+1)/4 junctions. A higher-dimensional thing seen through one projection, very

That built-in constraint (the third index is set by the other two) is what makes this system different from a normal crossbar.

## 2. What it can compute, by device type

**A. Plain two-terminal memristors (a–b, b–c and c–a at each junction).** Kirchhoff's laws are linear, so this can't multiply two inputs together. But you can choose what each family of lines does, and that changes the computation:

- **Drive a, ground b and c:** you get two matrix–vector products at once from the same input.
- **Drive a, ground b, leave c floating:** each c-line becomes a long wire that settles at a weighted average of the voltages on it. The current reaching the b-lines then follows an *effective* conductance matrix, G_eff = G_ab + G_ac·D·G_bcᵀ, where D just rescales each c-line by its total conductance. In linear algebra this is called a Schur complement.

The simulation matches that formula exactly. In plain terms, the floating third layer adds a matrix-times-matrix term to the result, and it creates connections between a and b lines that never physically cross. The physical a–b matrix has 19 entries; the effective one has all 25. Grounding or floating a layer works like a switch that reconfigures the matrix without reprogramming any device. That part seems genuinely useful to me.

**B. Three-terminal devices, with the c-line acting as a gate (memtransistors).** Here's where it gets exciting. In a simple model where current ≈ W·V_c·V_a, each b output becomes

 I_b[j] = Σᵢ W_ij · x_i · y_(i−j+2)

where x is the signal on the a-lines and y the signal on the c-lines. With all W = 1, **that's exactly the cross-correlation of the two signals** (the simulation confirms it). With programmed W, it's a weighted correlation.

The reason this matters: a normal crossbar always multiplies one live signal by fixed stored weights. To combine two live signals you'd have to reprogram the array. Your geometry multiplies **two live signals by stored weights**, and the convolution-style index matching comes from the lattice itself rather than from copying weights around. That's the kind of operation used in matched filtering, attention-like scoring and second-order features.

## 3. Honest caveats

- **It's not a general three-way tensor.** Each output only pairs inputs along one diagonal, so you get structured multiplication, not arbitrary x·A·y.
- **Fabrication:** three wire layers at 60° is fine, but a device that touches all three lines at one point is the hard part. Stacked devices or gated devices are the realistic options.
- **Imperfections:** real gated devices are only roughly linear in V_c, and sneak currents and wire resistance become harder to manage with three layers.
- **Novelty:** my search was quick, not exhaustive. The closest work I found uses three-terminal memtransistors in *rectangular* crossbars ([2025 MoS₂ memtransistor crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), [Frontiers 2022 on multi-gate memtransistors](https://www.frontiersin.org/journals/electronic-materials/articles/10.3389/femat.2022.950487/pdf)), plus a [dual-gated memtransistor attention paper](https://par.nsf.gov/servlets/purl/10538088) that also multiplies two live signals. Stacked square grids exist too ([3D Si/SiO₂ crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/)). I didn't find anything using a triangular three-family lattice where the geometry itself produces correlation. That's promising, but a proper literature search would be needed before calling it new.

Possible next steps: model realistic (nonlinear, noisy) gated devices to see how clean the correlation stays, and work out what floating different layers lets you compute. And I'm curious what got you thinking about a third layer in the first place. Was it the geometry, or a particular calculation you wanted the hardware to do?
