## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Simulate tri-grid crossbar: passive nodal analysis and multiplicative model]

I worked through the idea and checked the main claims with a small circuit model (`trigrid/trigrid.py`, results below). In short: if every crossing holds ordinary two-terminal memristors, the tri-grid still computes only linear maps. If every crossing holds a three-terminal device that multiplies, it can compute something a standard crossbar can't do in one step, because of how the third set of lines is laid out.

## 1. How the drawing's geometry works

I'm assuming device R_ij sits where line a_i meets line b_j, as your labels suggest. Following the green lines on your drawing:

- c₂ passes through R00, R11, R22, R33, R44.
- c₀ passes through R02, R13, R24.
- In general, **the c-line through R_ij is the one with k = i − j + 2.**

So each c-line collects one **diagonal** of the a–b grid. Some consequences:

- 19 crossings have all three lines. R03, R04, R14, R30, R40 and R41 sit outside the shaded hexagon and have only an a-line and a b-line.
- The c-lines connect to different numbers of devices: 3, 4, 5, 4, 3. They will load and drop voltage unevenly unless you compensate.
- Any two lines from different sets cross at most once. The roles are symmetric: whichever set you treat as the output, its lines are the diagonals of the other two.
- A triangular grid is just a sheared square grid with one set of diagonals added. So what's actually new is having a full set of diagonal lines, not the triangles themselves. The 60° layout gives equal line spacing and makes the three roles interchangeable.
- The number of devices still grows as N², not N³. The array cannot store a general 3-index weight array W_ijk. It stores weights on a flat 2D set of points where the third index is fixed by k = i − j + const. That constraint is exactly why the array computes correlations (Section 3).

## 2. The key question: what sits at a three-way crossing?

A memristor has two terminals, so "a device at a three-way crossing" has to mean one of the following:

**Case A: two-terminal devices (passive).** Either one device for each pair of lines (a–b, b–c, a–c) in a triangle, or three devices meeting at a floating inner point in a Y.
- The Y and triangle versions are interchangeable (star-delta transform). The Y version restricts the a–b conductance to g_a·g_b/Σg.
- Either way, the whole array behaves as **I = L·V**, where L is the conductance matrix over all a, b and c lines. **The array computes only linear maps.**

The useful operating modes (checked numerically):

| Mode | Result | Comment |
|---|---|---|
| Drive a and b, hold c at virtual ground | I_c = A·x + B·z | Adds two matrix–vector products in one step, e.g. an RNN pre-activation W·x + U·h. A standard crossbar with stacked rows does the same. |
| Drive a, read b and c | Two matrix–vector products of the same input at once | Same as a crossbar with extra columns. |
| Drive a, hold b at ground, leave c floating | I_b = [G_ab + G_ac·D_c⁻¹·G_bcᵀ]ᵀ·x | A matrix product formed physically by the floating layer, but scaled by the c-line total conductances D_c. Still one linear map. |
| Mixed current and voltage drive | Solves L·V = I | One-step linear solving, as in existing feedback crossbar solvers. |

So in Case A the benefits are routing density and running several products at once, not a new kind of computation. A passive linear network can't compute products of inputs. Stacked layers collapse into a single linear map unless you add nonlinear circuitry on the hidden lines.

**Case B: three-terminal devices that multiply.** Examples are FeFETs, memtransistors and electrochemical (ECRAM) cells. Put the gate on a, the source on b and the drain on c. In the linear (triode) regime each device passes I ≈ w·(V_a − V_T)·(V_b − V_c). With the c-lines at virtual ground:

 **y_k = Σ_{i − j = k − 2} w_ij · x_i · z_j**

Because the geometry fixes i − j on each c-line:
- With uniform weights, **y is the cross-correlation of x and z** (central lags only). I checked this against `np.correlate`.
- With programmed weights, y is a correlation with a separate weight at each crossing.
- **The sum of all y_k is the bilinear form xᵀWz**. With x = z it becomes the quadratic form xᵀWx, which is what you need to evaluate Ising/QUBO energies.

A standard crossbar computes only W·x in one step. One-step input × input products, laid out by the geometry into correlation or convolution form, are the real new capability of the tri-grid.

## 3. What a three-terminal tri-grid could be used for

- One-step correlation and matched filtering of two analog signals, or polynomial multiplication. If one input's index order is reversed (or the diagonals run the other way, k = i + j), it computes convolution instead.
- Bilinear scores such as attention-style xᵀWy, and Ising/QUBO energy evaluation.
- In principle, three different correlations from the same stored weights by permuting which set is the output. With transistors this symmetry breaks (see below).
- In-place training: coincident write pulses on two or three lines could give each crossing its own update.

## 4. Practical constraints

1. **Fabrication.** The three line sets need three metal levels with a vertical stack at each crossing. The stacking order decides which pairs can touch. For example, an a / device / b / device / c stack has no direct a–c junction.
2. **Transistor asymmetry.** The gate draws no DC current, so the three roles aren't interchangeable with transistor-type devices.
3. **Product accuracy.** It depends on staying in the triode regime, keeping V_DS small and controlling threshold-voltage spread. Signed inputs need differential pairs or offset schemes.
4. **Sneak paths.** These are worse in Case A, since each crossing connects three lines. In Case B the transistor also acts as the access switch.
5. **Window size.** The hexagon with 5 c-lines gives only the 5 central lags. Covering all 25 a–b crossings would take 2N − 1 = 9 c-lines.
6. **Prior art.** Before deciding the idea is new, it's worth searching stacked 3D crossbars with shared middle lines, multi-terminal memtransistor arrays, FeFET compute-in-memory work, and Toeplitz-mapped convolution on crossbars. I haven't done that search.

## 5. Questions to settle the design

1. What did you picture at each crossing: two-terminal devices (triangle or Y) or one three-terminal device? Everything else depends on this.
2. Which set is input and which is output? Do you want all three role assignments available?
3. Is the target task linear (several products at once) or bilinear (correlation, quadratic forms)?

Once those are settled, I can add wire resistance, device variation and signed-input schemes to the model and estimate accuracy against array size.
