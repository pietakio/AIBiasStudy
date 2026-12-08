## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

I'll start by locating your sketch.

[tool call: Bash — List workspace and find photos folder]

[tool call: Bash — Search home directory for photos folder]

[tool call: Bash — List contents of photos folder]

[tool call: Read — trigrid_sketch.jpg]

[tool call: Write — trigrid_check.py]

[tool call: Bash — Run the tri-grid nodal analysis check]

I simulated the three-layer grid as a resistor network. Its main property is that it computes a product of two matrices in a single read, with no amplifier or converter in between. Everything stays linear as long as each junction uses an ordinary two-terminal memristor. Your triangular layout becomes most interesting if you put a three-terminal device where all three lines meet: the grid then computes a product of two input vectors, in the form of a weighted convolution.

My assumption is that each family of lines (call them A, B, C) sits in its own metal layer, and the three families cross at 60°. Please correct me if your sketch shows something else.

## 1. The main limit: a memristor has two terminals

A standard crossbar works because each memristor connects exactly one row to one column. Ohm's law and Kirchhoff's current law then give the column currents as a vector-matrix product, I = Gᵀ V.

A memristor can't join three lines at once, so the design has to take one of two forms:

- **(a) Pairwise crossings.** If the three families are offset from each other (a kagome-like pattern), every crossing involves only two lines. You get three conductance matrices: G_AB, G_BC and G_AC.
- **(b) Three-way junctions.** If all three lines pass through the same points (a true triangular lattice), each point needs a three-terminal element.

These two forms behave quite differently, so I'll take them in turn.

## 2. Pairwise crossings: linear, with one new feature

Any network of two-terminal devices is just a weighted graph. Without the tri-grid, it can compute only linear operations set by that graph's conductances. The tri-grid connects three groups of lines instead of the two in a crossbar.

**If every line is held at a fixed voltage** the result is simply two crossbars sharing wires: I_C = G_ACᵀ V_A + G_BCᵀ V_B. A larger ordinary crossbar can compute the same thing. In principle, a crossbar with its row *i* wired to its column *i* can reproduce any network, so the triangular layout doesn't add computing power here. It can still be better on density, wire length or layout.

**If the middle layer is left floating, something new happens.** Drive A with voltages, hold C at virtual ground, and leave the B lines unconnected. The B voltages then adjust until the currents balance, and the output is:

 **I_C = [ G_ACᵀ + G_BCᵀ D⁻¹ G_ABᵀ ] V_A**, where D = diag(total conductance attached to each B line)

My simulation (`trigrid_check.py`) solves the full network and matches this formula to about 10⁻²⁰ A, i.e., to rounding error.

- **What it gives you:** a product of two matrices plus a direct term, in one read. Normally, chaining two crossbars needs an amplifier and usually a digital conversion between them. Here the floating layer does that job passively.
- **What it costs:**
 - The D⁻¹ factor depends on the programmed conductances. To get a clean product you'd have to equalize it, for example with an extra grounded C line acting as a dummy load on each B line.
 - The product term is attenuated roughly by 1/n, because each B line spreads its current across many devices.
 - Conductances are always positive, so signed weights still need differential pairs.
 - The floating layer makes sneak currents and wire-resistance errors worse.

Related prior work: Sun, Ielmini et al. (PNAS, 2019) showed that a crossbar with feedback amplifiers solves A x = b in one step. Your floating-layer mode is a passive version of the same idea: the network's own current balance does the algebra.

## 3. Three-way junctions: where the triangular geometry matters

**Counting junctions.** In a triangular lattice, line *i* of family A, line *j* of B and line *k* of C meet at a point only when i + j + k = constant. A flat grid therefore has about n²/2 triple junctions, not n³. My script counts 45 junctions against 729 cells for a full 9×9×9 table. So a flat tri-grid can't store an arbitrary three-index weight table, or tensor. That would need true 3D stacking.

**What the constraint gives you.** Suppose each junction holds a memtransistor (Sangwan, Hersam et al., *Nature* 2018). Current flows between the A and B lines, and the C line acts as a gate that scales the device's conductance. Summing the current on B line *j* gives:

 **I_j = Σᵢ W_ij · x_i · f(y_{c−i−j})**

This is a bilinear operation: it multiplies two input vectors, x on line A and y on line C, through stored weights W. With uniform weights and a roughly linear gate response, it reduces to the **convolution of x and y**. The triangular geometry builds the convolution's index structure into the wiring, and that is something a square crossbar can't do natively. Possible uses include polynomial multiplication, correlation and filtering, and multiplicative or attention-like interactions between two inputs.

**A cheaper alternative.** You could put three two-terminal memristors in a Y at each junction. By the standard Y-Δ transform, that's equivalent to the pairwise case in §2, so it doesn't make the computation bilinear.

## 4. Practical issues

- Chip layout tools strongly prefer right-angle wiring, so 60° lines are harder to route and to pattern lithographically.
- A device between the A and C layers has to reach past the B layer, which means vias.
- Sneak paths and wire-resistance drops are worse than in a crossbar, especially with a floating layer.
- Many fabricated memtransistors have gate responses that are far from linear, so f(·) would need calibration.

## Summary

| Configuration | What it computes | Genuinely new? |
|---|---|---|
| Pairwise crossings, all lines fixed | Sum of two matrix-vector products | No: same as a larger crossbar |
| Pairwise crossings, B floating | M₁ + M₂ D⁻¹ M₃: a passive two-matrix product | Partly: in-array cascading without an interface amplifier |
| Three-way, three-terminal junctions | Weighted bilinear map whose index pattern matches a convolution | Yes: the geometry sets the computation |

The third row seems the most promising to develop. Two analyses would show whether it's practical:

1. Simulate the memtransistor version with realistic gate responses, device-to-device variation and wire resistance, to see how accurate the convolution is.
2. Model the floating-layer product including wire resistance, to see how its attenuation and errors grow with array size.

I can set up either one. Once the sketch is in the working directory, I'll also check whether it matches the geometry I've assumed.
