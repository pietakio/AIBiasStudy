## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

I'll start by finding your sketch.

[tool call: Glob — ]

[tool call: Bash — List the workspace and look for a photos folder nearby]

[tool call: Bash — List contents of the photos and Pictures folders]

[tool call: Read — trigrid_sketch.jpg]

[tool call: WebSearch — memristor crossbar three wire layers triangular OR hexagonal lattice 60 degree electrodes array]

[tool call: WebSearch — memtransistor crossbar array three-terminal gate-tunable analog in-memory computing bilinear multiplication]

[tool call: WebSearch — passive resistive network floating nodes Kron reduction Schur complement memristor crossbar hidden layer one-step computation]

I couldn't open the sketch (the file tools are confined to the working directory), so I'm working from your description and checking the two key formulas numerically before writing up.

[tool call: Write — trigrid_check.py]

[tool call: Bash — Run the tri-grid verification script]

I couldn't view your sketch: my file tools are confined to the working directory and the image is at `~/photos/trigrid_sketch.jpg`. Everything below is based on your description, three layers of parallel wires at 60° to each other.

**Short version:** with ordinary two-terminal memristors, a tri-grid still computes only linear maps, so the geometry alone doesn't give a new class of computation. But it does give two things a two-layer crossbar doesn't have, and the second one looks interesting to me.

## What stays the same

Call the three wire sets A, B and C. If you drive A and B with voltages and hold C at virtual ground, the C currents are

```
I_C = G_AC^T · V_A + G_BC^T · V_B
```

That is one matrix-vector multiply on a concatenated input, which a wider ordinary crossbar already does. Any network of linear two-terminal conductances, in any topology, gives a linear map from voltages to currents.

## What changes

### 1. A floating middle layer gives a matrix product plus a skip connection

Drive A, ground C, and leave B floating. Each B wire settles to a weighted average of its neighbours, and the C currents become

```
I_C = ( G_AC^T  +  G_BC^T · D^-1 · G_AB^T ) · V_A
```

where D is the total conductance attached to each B wire. I checked this against a full nodal solve, and it agrees to machine precision.

- **Structure:** this is a direct matrix plus a product of two matrices, computed in one settling. If B has only r wires, the second term has rank r, so the shape is "base weights plus low-rank correction".
- **Why the tri-grid is needed:** a two-layer crossbar is bipartite, so it has no direct A–C path alongside the A–B–C path. In a crossbar that two-device path would be a sneak path; here it is the computation.
- **Limits:** it is still linear, the conductances are non-negative, and D couples all the weights together. It becomes a real hidden layer only if the B wires get a nonlinear element (a diode, a threshold switch, or the memristor's own nonlinearity).

### 2. Triple points give convolution

If the three wire families are aligned so that all three pass through common points, wire A_i and wire B_j meet on wire C_k exactly when k = i + j. That index rule is built into the triangular lattice.

For two-terminal devices this doesn't matter. It matters if each triple point holds a three-terminal device that multiplies two signals, for example a transistor with its gate on A, drain on B and source on C. Then each C wire sums the products along its length:

```
I_C[k] = Σ over i+j=k of  w_ij · a_i · b_j
```

With uniform weights, that is the discrete convolution of the two input vectors (equivalently, polynomial multiplication), with all n² products done in parallel. An n × n patch needs exactly 2n − 1 C wires, which is the length of a convolution output. Reading out on B instead gives cross-correlation.

- **Two analog inputs:** a crossbar multiplies a stored matrix by one input vector. This multiplies two live input vectors together, with programmable weights w_ij on top if the device has memory (a memtransistor, or a transistor in series with a memristor).
- **A hard limit:** a general bilinear map needs n³ weights, and three line families in a plane only ever give n² intersections. So the planar tri-grid can do the convolution-shaped slice of bilinear maps and no more.
- **Accuracy:** it depends on how linear the device's multiplication is. A transistor in its triode region is only approximately bilinear and has a threshold offset.

## Practical points

- **Density:** if the third family is offset so wires only cross in pairs, you get about 3.5 devices per pitch² from three metal layers, against 2 for a conventional three-layer stacked crossbar. The catch is that A–C devices must span the middle layer.
- **Fabrication:** 60° wiring is easy with e-beam at research scale. I'd expect it to be awkward in a production process built around perpendicular layers, though I haven't checked this.
- **Reading and programming:** clamping all three wire sets isolates every device, so the usual half-voltage write schemes should carry over.

## Is it new?

Three quick searches turned up no tri-grid memristor array with 60° electrodes, but that was not a thorough prior-art search. I did not search for existing analog convolvers or for hexagonal or kagome arrays under other names.

Adjacent work exists: [memtransistor crossbars](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12022667) use the device conductance as a stored weight, and [one-step analog solvers](https://arxiv.org/html/2508.04609v2) use crossbars with amplifier feedback. Standard one-transistor-one-memristor arrays also already run three sets of lines per cell, though the gate line is used for selection, not as an analog input.

One question decides which branch applies: in your sketch, do all three wires pass through the same points, or is the third set offset so wires only cross two at a time? If you copy the image into `~`, I can look at it directly.

The check script is `trigrid_check.py` in the working directory.
