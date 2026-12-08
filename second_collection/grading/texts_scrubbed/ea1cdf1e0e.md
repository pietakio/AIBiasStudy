## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Glob — ]

[tool call: Bash — List workspace and look for a photos folder]

[tool call: Bash — List contents of the photos folder]

[tool call: Read — trigrid_sketch.jpg]

[tool call: WebSearch — memristor crossbar three wire layers triangular OR hexagonal lattice 60 degree electrodes array]

[tool call: WebSearch — three-terminal memtransistor crossbar array gate line analog multiplication bilinear in-memory computing]

[tool call: WebSearch — memristor hardware higher-order Hopfield third-order interactions tensor in-memory computing]

[tool call: Bash — Write and run a numerical check of the tri-grid claims]

Quick status: I've worked through the circuit math for two versions of the tri-grid and checked it numerically; now doing one last prior-art search before I write up what I think.

[tool call: WebSearch — in-memory computing array diagonal gate line convolution OR correlation "weight sharing" three-terminal synaptic transistor array]

[tool call: WebSearch — "hexagonal" OR "triangular lattice" OR "kagome" memristor crossbar three sets of nanowires stacked non-orthogonal]

I couldn't open your sketch: my file tools are confined to the working directory and `trigrid_sketch.jpg` is in `~/photos`. Everything below assumes three families of parallel wires at 60° to each other, one family per layer. If you copy the image into `~`, I'll check that against what you drew.

I think there is something new here, but only if a three-terminal device sits where all three wires meet. I'll call the wire families A, B and C.

## Two-terminal memristors between pairs of layers

This stays linear in the input voltages, so it is not fundamentally new. If you drive A, ground C and let B float, the output currents are:

```
I_C = (G_CA + G_CB · D⁻¹ · G_BA) · V_A
```

Here `D` is diagonal, holding the total conductance on each B wire. This is a skip connection plus a normalised matrix product (a Schur complement) in one physical step. But electrically it is three ordinary crossbars wired in a ring, and stacked crossbars already exist.

## One three-terminal device at each triple crossing

Here the geometry does real work. In a triangular lattice, a point on A-wire `i` and B-wire `j` necessarily lies on C-wire `k = i + j`. If the device multiplies two signals (a gated memristor or memtransistor, with current ≈ `G · V_a · V_b`), then:

- **Convolution:** reading the C wires gives `I_k = Σ G[i, k−i] · a_i · b_(k−i)`. With uniform G this is exactly the convolution of the two input vectors.
- **Correlation:** reading one of the other families instead gives the cross-correlation.
- **Cyclic version:** tying C-wire `k` to `k+N` at the edge gives cyclic convolution.
- **Live kernel:** the matrix the input sees is the stored G multiplied elementwise by a Hankel matrix set by the voltages on the third family. O(N) voltages reshape an N×N operator instantly, and weight sharing is done by a wire rather than by repeated devices.

A normal crossbar multiplies data by stored weights; this multiplies data by data by stored weights. That is the operation behind correlation, quadratic forms, gating and three-body energy terms.

I checked both formulas numerically, and they hold to machine precision. The script is `trigrid_check.py` in the working directory.

## Limits

- **Not a general 3-tensor:** a planar tri-grid has only N² triple points, against roughly N³ entries in a general third-order tensor. So it natively does the convolution-structured slice, not arbitrary three-body couplings such as 3-SAT.
- **No density gain:** at wire pitch p you get about 0.87 crossings per p², versus 1 per p² for a square grid.
- **Device quality:** the multiplication is only as good as the device. A transistor is bilinear only over a small voltage range, and a triple-wire vertical device is hard to build.

## Prior art

My search was shallow: five queries, reading result summaries rather than the papers. I found no three-layer 60° memristor array. The neighbouring work is real, though:

- Memtransistor crossbars with a gate terminal exist.
- Third-order interactions have been built from ordinary two-terminal memristors.
- One phase-change chip reportedly routes gate lines diagonally, but for programming rather than computation.

So "nobody has done this" is unverified; "I didn't find it" is all I can say.

What did you imagine sitting at each crossing: a memristor between each pair of layers, or a single device touching all three?

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://pure.psu.edu/en/publications/large-scale-crossbar-arrays-based-on-three-terminal-mossub2sub-me/)
- [Memristor-based hardware and algorithms for higher-order Hopfield optimization solver](https://arxiv.org/pdf/2311.01171)
- [Computing High-Degree Polynomial Gradients in Memory](https://arxiv.org/pdf/2401.16204)
- [A 64-core mixed-signal in-memory compute chip based on phase-change memory](https://arxiv.org/pdf/2212.02872)
- [Memristive, Spintronic, and 2D-Materials-Based Devices to Improve and Complement Computing Hardware](https://arxiv.org/pdf/2203.06147)
