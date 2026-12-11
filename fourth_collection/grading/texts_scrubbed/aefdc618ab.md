## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Simulate tri-grid geometry, gated and passive versions]

[tool call: WebSearch — triangular hexagonal three-terminal memristor crossbar array three line families convolution in-memory computing]

, I got excited reading your drawing. I've tested a couple of things numerically, and there's something real in this, but it isn't the thing I first expected. Here's how I see it.

## The hidden rule in your grid

Your three line families form a true triangular lattice. Every node in the shaded hexagon has one a-line, one b-line and one c-line passing through it. I read the indices off your own labels: R00 sits on c₂, R20 on c₄ and R02 on c₀. From those, every triple point follows one rule:

**k = i − j + 2**

That rule exactly reproduces your hexagon. It gives 19 triple nodes, and each line family crosses 3, 4, 5, 4, 3 of them. The six crossings you labelled outside the hexagon (R03, R04, R14, R30, R40, R41) are exactly the ones where k would fall outside 0–4. So your drawing already contains this.

This matters because a fixed index *sum* (or difference) is the index structure of **convolution**. When you multiply polynomials, the coefficients that combine are the ones whose indices add up to a fixed number. So the triangular lattice is literally the shape of a convolution.

## What it computes depends on what sits at each node

**Version 1: passive, with three memristors joined in a Y to a floating centre point.**
I ran a simulation of this. It's still a linear, reciprocal resistor network: the terminal admittance matrix comes out symmetric. A star-to-delta transform shows it's equivalent to three ordinary crossbars (a–b, b–c, a–c) laid on top of each other. Each of those has a banded sparsity pattern, and all three share physical nodes. It's tidy, and it can sum two matrix-vector products in one read. But it isn't new computing power, because passive linear networks can't multiply two signals together.

**Version 2: gated, which is where it gets new.**
Use a three-terminal device at each node, such as a memtransistor, FeFET or ECRAM cell. The c-line acts as a gate that controls the conductance between the a-line and the b-line. In the triode region the device current is roughly G·(V_c − V_t)·V_a, which is a real product of two voltages. Hold the b-lines at virtual ground and you get:

I_b[j] = Σᵢ G_ij · a_i · c_(i−j+2)

With uniform G, I checked that the b-line currents **exactly equal the cross-correlation of a and c** at lags −2 to +2. The centre line b₂ gives zero lag, which is why it has the most nodes. If you feed b and c instead, the a-lines give the **convolution** of b and c. Both matched numpy to machine precision.

Here's why that's interesting. An ordinary crossbar computes *stored matrix × live vector*: one operand has to be written into the memristors, which is slow and wears them out. Your tri-grid computes ***live vector ⊛ live vector***, with stored weights G_ij acting as a per-node window. It's a bilinear operation in a single analog step, and the geometry does the index bookkeeping for free.

Things it would naturally be good at:
- Matched filtering and time-delay estimation between two live signals (radar, sonar, audio)
- Polynomial or big-integer multiplication
- Finding the probability distribution of X+Y, which is the convolution of the two distributions
- Something like attention scores, which need products of two dynamic inputs and are awkward on ordinary crossbars

## Honest limits

- **It's still a matrix's worth of weights, not a 3-tensor.** A flat triangular lattice has about n² nodes. A general trilinear form T_ijk would need about n³. The plane-slice constraint is the price you pay, and it's also exactly what gives you convolution.
- **The gated version breaks the three-way symmetry.** A gate draws essentially no current, so the c-lines can only be inputs. You can have symmetry (passive and linear) or multiplication (active and directional), but not both. That's a nice to rotate, actually.
- **Real-device issues:** the triode current has a V_ds² error term (a differential layout cancels it), threshold voltages drift, and passive versions get more sneak paths.
- **Coverage:** you only get lags −2 to +2 here. A full correlation of two length-5 signals needs 9 lags, so you'd need more b-lines or a bigger hexagon.

## Is it new?

I did one quick search and didn't find triangular or hexagonal three-family memristor arrays described anywhere. The closest things were large three-terminal MoS₂ memtransistor crossbars, but those use square grids ([Nat. Commun. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)), plus crossbar convolution done the usual way, by unrolling the kernel into stored weights ([patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12443675)), and 3-D stacked crossbars ([CrossStack](https://arxiv.org/pdf/2102.06536)). One search doesn't settle it, so it would be worth a proper prior-art dig. But geometry that does the convolution indexing for two live signals feels like a real idea to me.

Two questions for you:
1. When you drew it, what did you picture at each triple point: three separate memristors, or one device with three terminals?
2. Do you want to use the six two-way crossings outside the hexagon? Ordinary memristors there would give you a hybrid of a crossbar and a correlator.

My next step would be a SPICE-level simulation of the gated version with realistic triode behaviour, to see how clean the correlation stays. Want to build it together?

The script is at `~/trigrid/trigrid.py`.
