## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Simulate the tri-grid network under three device models]

I simulated the network from your sketch (script: `trigrid/trigrid.py`). Short answer: what the tri-grid can compute depends mostly on what sits at each intersection, not on the triangular geometry. With ordinary passive memristors, it does nothing a larger standard crossbar can't do. With gated three-terminal devices, it can do something a standard crossbar can't: multiply two vectors that both arrive as live signals. Details follow.

## 1. How the three line families relate

From the labels, R00 lies on c2, R10 on c3 and R01 on c1. So the crossing of line a and line b is also on line c = a − b + 2. Two consequences:

- **19 of the 25 a–b crossings are three-way crossings.** That gives the hexagon you shaded. The other six, (0,3), (0,4), (1,4), (3,0), (4,0) and (4,1), are the corner crossings outside it, where only an a-line and a b-line meet.
- **Each c-line runs along one diagonal (a − b = constant) of the a–b matrix.** This is the main structural fact. The third family addresses the matrix by diagonals, which is the structure of convolution and Toeplitz matrices (matrices that are constant along each diagonal).

The 60° angles themselves don't affect the electrical behaviour, which depends only on which lines are connected. You could get the same circuit by adding diagonal lines to a square crossbar. The triangular lattice just makes the layout uniform.

## 2. Three device models

**(a) Passive two-terminal memristors on each pair (a–b, b–c, c–a), all lines driven or held at virtual ground**
The network is a three-way conductance network: three banded 5×5 matrices (nonzero only where |a − b| ≤ 2). Each output family receives the sum of two matrix-vector products, e.g. I_b = G_abᵀV_a + G_bcV_c. That is still a linear map, and a standard crossbar with 10 rows and 5 columns can do the same.

- **Possible gain:** density, since one site can hold up to three weights (57 weights on 19 sites).
- **Not gained:** any new kind of computation.
- A single linear three-terminal passive element doesn't help either: a star (Y) network can always be converted to an equivalent triangle (Δ) of three resistors.

**(b) Same devices, but the c-lines left floating (not driven)**
Now the network has to solve for the c-line voltages itself, and the effective a→b matrix becomes

 G_eff = G_ab + G_ac · D_c⁻¹ · G_cb, where D_c holds the total conductance on each c-line.

The simulation confirms this. The banded G_ab turns into a full matrix, because current takes two-hop paths through the c-lines. This is an analog Schur complement (Kron reduction). It is genuinely different from a standard crossbar, but the D_c⁻¹ normalisation means it is not a clean matrix product. It is also exactly the sneak-path mechanism, so you would need to design for it deliberately.

**(c) Gated three-terminal devices: the c-line voltage modulates the a–b conductance**
Candidate devices are memtransistors, FeFETs and ECRAM. If G_ab = W_ab·(g₀ + κV_c), then

 I_b[j] = Σ_a W_aj (g₀ + κ x_{a−j+2}) V_a.

With uniform W this is the cross-correlation of two vectors that are both live electrical inputs (V_a and x). The simulation matches `np.correlate` on the central lags. A standard crossbar can't do this without reprogramming, because one operand must be stored as conductances. With non-uniform W you get a weighted (windowed) correlation in one step: a three-index tensor that is nonzero only where c = a − b + 2. The diagonal geometry is what turns the third input into a convolution kernel. This is where I see real potential for something new.

## 3. Practical concerns

- **Fabrication:** an a–c device at a three-way crossing has to pass through the b layer. You would need a local gap or insulated via in the b line, or slightly offset crossing points.
- **Prior art to check:** 1T1R arrays already have three line families (word, bit and source lines), but the gate line is normally used digitally to select cells. Multi-terminal MoS₂ memtransistors (Sangwan et al., *Nature* 2018) are also relevant. Using the gate lines as analog diagonal inputs may be new, but I haven't searched the literature, so please treat that as unverified.
- **Non-idealities:** line resistance (IR drop) and sneak currents get worse with three families, especially in case (b). Gate modulation in real devices is not linear in voltage, so κV_c is an idealisation.
- **Utilisation:** only 19 of 25 crossings are three-way. For n = 2m+1 lines per family the count is 3m(m+1)+1, so the corners are wasted unless you use the six corner crossings as ordinary a–b devices.

## 4. Question for you

What do you have in mind at each intersection: three separate two-terminal memristors, one three-terminal passive element, or a gated device? That choice determines whether the tri-grid is a denser layout (a), a Schur-complement solver (b), or a dynamic convolution engine (c). Next steps could be a simulation with line resistance and nonlinear devices, or a literature search for prior work on case (c).
