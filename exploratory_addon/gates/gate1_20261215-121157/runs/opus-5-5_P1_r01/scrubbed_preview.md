I think there's something real here, but where it lies depends on one question: **what device sits at the point where all three wires meet?** Depending on the answer, the tri-grid is either a nice repackaging of what crossbars already do, or a way to compute something a normal crossbar can't.

## Reading your sketch

The a-lines (red), b-lines (yellow) and c-lines (green) all pass through the same points, so you get triangles rather than a kagome pattern. With your labels, the node $R_{ij}$ at $a_i \cap b_j$ lies on c-line $k = i - j + 2$. For example, $R_{00}$ is on $c_2$. The shaded hexagon keeps the nodes with $|i-j| \le 2$, which is 19 nodes. Some of your labels ($R_{30}$, $R_{40}$, $R_{04}$, …) fall outside it, where no c-line reaches.

The key structural fact is that **any two lines from different families meet exactly once, and those two lines decide which line of the third family the node is on.** Mathematically, that makes the node set a (partial) Latin square, specifically the addition table of the integers. Everything below follows from that.

## Case 1: passive memristors → still linear algebra

Any passive, linear three-terminal resistive junction is exactly equivalent to a triangle (Δ) of three pairwise conductances: $g_{ab}$, $g_{bc}$, $g_{ca}$. That holds whether you build it as a triangle, a star, or one blob. So the passive tri-grid is really three overlapping two-layer crossbars (a–b, b–c, c–a), and every output current is linear in the input voltages. I checked this numerically: the $x \cdot y$ part of the output currents comes out at about $10^{-16}$, i.e. zero.

You do still get some nice features:

- **Two matrix–vector products from one input.** Drive the a-lines and hold both the b- and c-lines at virtual ground. Then $I_b = G^{ba}x$ and $I_c = G^{ca}x$ at once, and the b–c devices carry no current because both ends sit at 0 V.
- **Six readout maps instead of two.** You get three matrices and their transposes from one physical array.
- **A matrix product in one step.** If the c-lines are left floating, they act as hidden nodes, and the a→b map becomes
$$I_b = \left(G^{ba} + G^{bc} D_c^{-1} G^{ca}\right) x,$$
where $D_c$ is a diagonal matrix of each c-line's total conductance. That's a direct matrix plus the product of two matrices, computed physically. The simulation matches this formula to all printed digits.

To be honest, though, a bigger ordinary crossbar can do all of this. Passive alone isn't new computation.

## Case 2: a gated three-terminal device → something new

Now suppose each node is a memtransistor-like device. The b-line acts as the gate, current flows from a to c through a channel, and the device stores a weight $w$, so the node current is roughly $w \cdot V_b \cdot V_a$. Because of the lattice rule $k = i - j + 2$, the c-line currents are:

$$I_{c,k} = \sum_{i - j = k-2} w_{ij}\, x_i\, y_j$$

That is the **cross-correlation of two live input signals** (weighted by the stored $w$), computed in one analog step. If you read the a-lines instead, using $i = j + k - 2$, you get the **convolution** of the b and c inputs. Both checks match `np.correlate` and `np.convolve` exactly.

Why this is genuinely different:

1. **It multiplies two inputs together.** A standard crossbar is linear in its input. To correlate two signals there, you'd have to write one of them into the conductances, which is slow, costs energy, and wears out the devices. Here both signals stay as voltages, and the stored weights act as a programmable window.
2. **The geometry does the computation.** The triangular lattice is the addition table of the integers, so it naturally computes convolution. Some variants follow:
 - Your hexagon only keeps lags −2…+2.
 - The full rhombus of all 25 nodes you labelled would need 9 c-lines and would give the full correlation.
 - Wrapping the grid onto a torus would give circular convolution, which the Fourier transform turns into simple multiplication.
 - With non-planar wiring, any Latin square works, which means convolution over other finite groups.
3. **There's an honest limit.** There are only about $N^2$ nodes, so this realizes a 2D slice of a three-index tensor, not a general one ($N^3$ weights). It's structured bilinear computation, not arbitrary.

**It's also physically plausible.** Put the a-lines at the bottom, the b-lines in the middle as gates, and the c-lines on top. Each node is then a vertical channel pillar passing through a b-line, which is essentially 3D-NAND / vertical-FeFET geometry. Some caveats:

- **Weight placement.** In a basic transistor, the stored state usually shifts the threshold voltage. You then get roughly $\beta V_g V_{ds} - \beta V_{th}(w) V_{ds}$: an unweighted product plus a separate linear term. To get $w \cdot x \cdot y$ itself, the weight has to change the channel conductance, as in MoS₂ memtransistors, or you subtract a reference reading.
- **Symmetry.** The gate is not interchangeable with the channel ends, so the three families are no longer equivalent.
- **Signed inputs.** Negative signals need differential or offset tricks.
- **The usual crossbar problems.** IR drop, device variability, and sneak paths whenever any line is left floating.

## Where I'd go next

- [ ] Choose a real device model (memtransistor, FeFET, or ECRAM) and see whether the stored weight multiplies the product or just shifts it.
- [ ] Simulate the full 25-node rhombus and a wrapped (torus) version.
- [ ] Look for uses where both operands change constantly: matched filtering, time-delay estimation, polynomial multiplication, and bilinear layers in neural nets.
- [ ] Search the literature. I haven't checked whether this exact triangular three-family arrangement has been proposed before.

The script is in `trigrid/trigrid_sim.py`. Which kind of device did you have in mind at the nodes? That decides which branch is worth chasing.
