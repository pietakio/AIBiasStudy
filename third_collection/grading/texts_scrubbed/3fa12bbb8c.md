## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — three-terminal memristor crossbar third set of lines diagonal convolution in-memory computing]

[tool call: WebSearch — multi-terminal memtransistor array hexagonal or triangular crossbar]

[tool call: WebFetch — Describe precisely how the diagonal control lines are used: what is connected to junctions along a diagonal, what signal they carry (gate/enable vs. sense), and]

[tool call: Bash — Run tri-grid sanity checks: node count, linear equivalence, correlation]

I like this idea. Here's what I worked out about the drawing, plus a small simulation (`trigrid.py` in your work folder).

## 1. What the drawing gives you

In a triangular lattice, wherever two lines cross, a line from the third family passes through the same point. So every node in your picture is a three-way junction of a-line *i*, b-line *j* and c-line *k*. In your labelling *k* is fixed by the other two:

$$k = i - j + 2$$

The c-lines run along the diagonals of the a×b grid (R00, R11, R22… sit on one green line). That's why the shaded area is a hexagon. Only pairs with |i−j| ≤ 2 meet inside it, which gives **19 nodes**, not 25 (the script confirms this). Viewed as a matrix, it's a **banded crossbar with an extra wire family that collects each diagonal.**

## 2. What the tri-grid computes depends on the device at each node

### Case A: linear, passive device (resistive)

This case gives nothing new, and that's worth knowing early. Any linear passive three-terminal element can be redrawn as a triangle of three ordinary resistors between the three wires (the star–delta transform). So the whole array is exactly **three overlaid crossbars** (a–b, b–c and a–c), each with a banded pattern. The simulation checks this: the 15×15 conductance matrix is linear, symmetric, and has the band structure. You can still get some practical tricks out of it:
- drive the a-lines and read the b- and c-lines together, which gives two matrix–vector products from one input pulse;
- drive a and b and read c, which gives a fused sum Gᵀx + Hᵀy.

But it stays ordinary linear algebra.

### Case B: multiplicative three-terminal device (the exciting case)

Suppose each node is a memtransistor, or a transistor plus memristor, so that one wire sets the gate and another sets the drain voltage. Then the node current going into the c-line is roughly w·xᵢ·yⱼ, and each c-line adds up one diagonal:

$$I_{c}[k] = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$

With all w = 1 that is exactly the **cross-correlation of x and y**. If you number the b-lines in reverse, it becomes **convolution**, i.e. polynomial multiplication. The script checks both against `np.correlate` and `np.convolve`. All N² multiplies and all 2N−1 output sums happen in one analog step.

The real difference is this: a normal crossbar multiplies a **stored** matrix by a **live** vector. Your tri-grid multiplies **two live vectors together** and uses the lattice geometry to do the convolution bookkeeping. Normal crossbars can't do that without reprogramming the memristors, which is slow and wears them out. Possible uses include matched filtering, correlating two incoming sensor streams, polynomial multiplication, and possibly operations that depend on the input itself, like attention.

## 3. Prior art and honest limits

- **The triangle shape isn't essential.** What matters is which wires meet at which node. A square crossbar with diagonal wires added gives the same connections, and it may be easier to build.
- **Closest prior art I found:** an HPE patent ([US10410716](https://patents.google.com/patent/US10410716)) with diagonal lines across a 1T1R crossbar. There, the diagonals are gate lines used to *program* Toeplitz/convolution weights, and the results are read from the columns. I didn't find anyone using a third wire family as **sense lines** that multiply two live inputs. Memtransistor crossbars exist ([Nat. Commun. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), [US12022667](https://patents.google.com/patent/US12022667)), but only on square grids. My search was quick, so please don't treat this as a novelty check.
- **A flat chip can't hold a full 3-D tensor.** Lines in a plane meet at most once, so you get N² nodes, not N³. The array can only compute bilinear maps where k is fixed by i and j.
- **The hexagon leaves out about 25% of a–b pairs.** A parallelogram-shaped region with 2N−1 c-lines covers them all.
- **Physical problems:** a transistor is only roughly a multiplier (approximately V_ds·(V_gs−V_th) at low drain voltage). Wire resistance shifts the line voltages, current can leak through unintended paths across the array, and you'd need three wiring levels meeting at every cell.

## Questions for you

1. Which device did you picture at each junction: a two-terminal memristor touching all three wires, or something transistor-like?
2. In your sketch, which lines are inputs and which are outputs? The I labels on the b- and c-lines suggest you read currents from both.
3. Shall I simulate the multiplicative version with realistic memtransistor behaviour and wire resistance, to see how accurate the correlation stays as N grows?

Sources:
- [US10410716B2 – Crossbar arrays for calculating matrix multiplication (HPE)](https://patents.google.com/patent/US10410716)
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [US12022667B2 – Self-selective multi-terminal memtransistor for crossbar array circuits](https://patents.google.com/patent/US12022667)
