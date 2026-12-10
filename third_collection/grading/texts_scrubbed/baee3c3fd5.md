## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Run tri-grid geometry and circuit checks]

I like this idea. The most interesting part isn't the three layers as such. It's that the triangular geometry does index arithmetic for free. There's also one hard limit you'll run into, so I'll start with that.

## What your drawing does geometrically

I worked out the indexing from your labels and checked it in a short script (`trigrid/trigrid.py`). If R_ij is where a-line i crosses b-line j, then a c-line passes through that same point only when

$$k = i - j + 2$$

R00 sits on c2 and R02 sits on c0, which matches your sketch. So:

- The shaded hexagon is exactly the band |i − j| ≤ 2 of an ordinary 5×5 a–b crossbar. That gives 19 triple junctions.
- The six crossings outside the band (R03, R04, R14, R30, R40, R41) are only double crossings. You labeled them outside the hexagon too, so the drawing and the maths agree.
- Each c-line collects one diagonal of the a–b matrix, so the third family works as a lag bus. In a triangular lattice, one family's index is always the sum or difference of the other two. Number the b-lines in the opposite direction and you get i + j = k, which is convolution instead of correlation.

## The limit: passive memristors give nothing new

Say each triple junction is built from ordinary two-terminal memristors, either as a star of three meeting at a center point or as three pairwise ones. Then the whole network is still a linear resistive network. It computes I = G·V, where G is a symmetric conductance matrix. Two consequences:

- **No product terms.** Superposition holds, so x_i·y_j terms can never appear. The simulation confirms this: the superposition error was about 10⁻¹⁶. A star junction turns into an equivalent triangle of pairwise conductances, so you just get sparse versions of the a–b, a–c and b–c crossbars. A plain crossbar with 2n rows can already do all of that.
- **No full 3-tensor.** A flat layout only has about n² crossing points, so it can never store a general n×n×n tensor of weights. Whatever it computes is limited to a single plane in (i, j, k) index space.

## Where it does become new: multiplying junctions

Put a three-terminal memory device at each junction instead: the b-line acts as the gate, and current flows between the a-line and the c-line. Real options include memtransistors (MoS₂), FeFETs and floating-gate cells. In the transistor's linear (triode) region, I ≈ w·(V_g − V_t)·V_ds, which is close to a product of the two input voltages. Each c-line then collects

$$z_k = \sum_{i-j=k-2} w_{ij}\, x_i\, y_j$$

With all weights equal to 1, that is the cross-correlation of x and y. My simulation matched `np.correlate` exactly at lags −2…+2. Why this matters:

1. **Both inputs can change on the fly.** A normal crossbar multiplies a live signal by a stored matrix. Multiplying two live signals is a known weak spot of in-memory computing; the attention step in transformers needs this kind of operation, for example. Here the wiring geometry does the index alignment, with no data shuffling.
2. **It's a structured trilinear operation:** a 3-tensor whose nonzero entries lie on the plane k = i − j + 2, with n² trainable weights. Useful targets include correlation with stored weights, matched filtering against a template that changes, time-delay estimation, and polynomial multiplication.
3. **Two of the three directions are available.** The channel conducts both ways, so you can drive a and read c, or drive c and read a. The third direction needs gate current, which the device doesn't pass. That asymmetry may matter if you want to train the array on-chip.

## Prior art worth knowing

Kung and Leiserson's 1978 systolic-array work included a hexagonal array in which three data streams move in three directions 60° apart to multiply band matrices. It looks a lot like your sketch, including the band structure. The difference is that theirs is clocked digital hardware and yours is analog circuit physics, so that paper is the comparison to position against, not a reason to drop the idea. Three-layer crossbar stacks and 1T1R arrays (one transistor plus one memristor per cell) also already use a third line, but as far as I know it usually runs parallel or perpendicular to the others, not at 60°.

## Open questions

- Which device would sit at the junction, and how linear is its multiplication across a useful voltage range?
- Unwanted current paths through other junctions ("sneak paths"): every junction now couples three lines.
- Larger arrays: is the band width (the hexagon size) a design knob, and what's the best shape?
- Writing the weights: could the third line act as a select line, so each cell is addressed by any two of its three lines?

To go further, I could write a proper circuit simulation with a realistic memtransistor model and wire resistance, to see how accurate the correlation stays at larger sizes. Or I could look into whether anyone has built analog correlators on a triangular-lattice layout. Which would you like?
