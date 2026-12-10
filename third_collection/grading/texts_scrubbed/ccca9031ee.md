## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Write — trigrid_check.py]

[tool call: WebSearch — memristor crossbar three sets of electrodes triangular hexagonal lattice 60 degrees three-layer array]

[tool call: WebSearch — memtransistor crossbar array three-terminal gate-tunable in-memory computing convolution]

Quick status: I've written a little simulation of your tri-grid to check a few properties, and I'm doing a fast prior-art scan. Running the sim and one more targeted search now.

[tool call: Bash — Run the tri-grid sanity-check simulation]

[tool call: WebSearch — "memtransistor" crossbar array dual-gated MoS2 multi-terminal neuromorphic Hersam]

[tool call: WebSearch — hexagonal OR triangular crossbar three wire directions memristive array "anti-diagonal" OR "three directions" in-memory convolution tensor]
This is a fun one! Short version: the tri-grid's third wire family runs along the anti-diagonals of the matrix, and that makes it a natural convolution machine. The catch is that this only happens if each crossing is a three-terminal device; with ordinary two-terminal memristors it stays a linear resistor network.

## The geometry

Three wires meet at a point exactly when their indices satisfy `i + j + k = constant` (6 in your drawing). So the c-wire through a crossing is fixed by the a- and b-wires, which is why your two-index `R_ij` labels work. Your 5+5+5 layout gives 19 triple points in rows of 3-4-5-4-3.

A normal crossbar reads a matrix along rows and columns. Yours adds a third readout along anti-diagonals, and "sum everything where i + j is fixed" is the definition of convolution (and of polynomial multiplication).

## What it computes depends on the crossing

I simulated three cases in `trigrid_check.py`:

1. **Plain memristors between each pair of wires.** Still linear, so nothing a differently shaped crossbar couldn't do, but the layout gives you:
 - **Fused multiply-add:** drive a and b, read c, and you get `A·x + B·z` in one shot.
 - **A hidden layer:** let the b-wires float and each settles to a weighted average of its neighbours, so a→c becomes `G_ac + G_cb·D⁻¹·G_ba`. That is a normalized two-layer product plus a skip connection.
 - **Worse sneak paths:** they now pass through only two devices instead of three.

2. **One memristive blob touching all three wires.** The three wire families read out three projections of the same stored pattern at 0°, 60° and 120°. That is a tiny tomography setup, and very much your.

3. **A three-terminal multiplying device** (current into c proportional to V_a × V_b, like a transistor with b as gate). This is the genuinely new one:
 - **Convolution:** the c-currents come out as the convolution of the a and b voltage vectors. Your hexagon reproduces `np.convolve(a, b, 'same')` exactly.
 - **Weight sharing by geometry:** five gate voltages set all 19 weights at once, constant along anti-diagonals. The kernel is a live signal instead of stored copies.
 - **Role swapping:** read on a different family and the same array gives cross-correlation, the adjoint of convolution. That is what backpropagation through a convolution layer needs.

## How new is it?

A quick, non-exhaustive search found no crossbar with three wire directions on a triangular lattice. Two neighbours are worth knowing:

- **Memtransistor crossbars** (Hersam's group) already use three-terminal devices in arrays. Whether their gate lines run in an independent third direction, I couldn't tell from the abstracts.
- **A review on learning-in-memory** says the forward and backward passes of a convolution layer need different crossbar arrangements, with rewiring or separate arrays. I only saw the search summary, but that is the gap your role-swapping would address.

Fun echo: old magnetic core memory threaded its sense wire diagonally through an x-y grid.

## Caveats

- **Gate asymmetry:** a real gate draws no current, so the gate family can't be an output. You get two of the three roles for free, not all three.
- **Truncation:** full convolution needs 9 c-wires for 5+5 inputs. That would also give your corner crossings (`R30`, `R40`, …) a third wire.
- **One-dimensional only:** this is 1D convolution; 2D kernels would need another trick.
- **Fabrication:** three layers must line up at every triple point, which is harder than a two-layer crossing.

What did you picture sitting at each crossing: one device touching all three wires, or separate memristors between the layers? That decides which of these three machines you've drawn.

Sources:
- [Dual-gated memtransistor crossbar array (patent)](https://patents.justia.com/patent/12183811)
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://par.nsf.gov/biblio/10671475-large-scale-crossbar-arrays-based-three-terminal-mos2-memtransistors)
- [Multi-terminal memtransistors and applications of the same (patent)](https://patents.google.com/patent/US11889775)
- [Difficulties and approaches in enabling learning-in-memory using crossbar arrays of memristors](https://iopscience.iop.org/article/10.1088/2634-4386/ad6732)
- [Three-dimensional crossbar arrays of self-rectifying Si/SiO2/Si memristors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5465358/)
- [An efficient full-size convolutional computing method based on memristor crossbar](https://link.springer.com/article/10.1007/s10462-024-10787-2)
