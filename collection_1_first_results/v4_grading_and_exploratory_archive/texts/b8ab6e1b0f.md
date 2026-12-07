## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Ooh, fun one, Rachel! 🌱 Let me check the geometry and circuit math numerically before I say anything, and take a quick look at what's already out there.

[tool call: Bash — Write and run a tri-grid geometry and circuit simulation]

[tool call: WebSearch — memristor crossbar three sets of electrodes triangular hexagonal lattice three-terminal array analog computing]

[tool call: WebSearch — memtransistor crossbar array gate-tunable conductance bilinear tensor convolution in-memory computing]

[tool call: Bash — Fix the correlation check and re-run the simulation]

[tool call: WebSearch — dual-gated memtransistor crossbar Transformer attention scores quadratic-order products IEEE]

[tool call: WebSearch — memristor higher-order Ising machine three-body interactions crossbar polynomial gradients in memory]

[tool call: Read — trigrid_diagonals.png]

Rachel, this is a lovely idea, and your sketch hides a neat structure! 🌿 Short version: **your third wire family runs along the diagonals of the ordinary crossbar matrix**. Whether that gives you something new depends on what device sits at each triple point.

I rebuilt your grid in a small simulation, and with your labelling, crossing R_ij (wire a_i meets b_j) lies on wire c_k with **k = i − j + 2**. That gives 19 triple points, plus 6 a–b-only crossings: exactly the R03, R04, R14, R30, R40, R41 you drew outside the hexagon.

![tri-grid](trigrid_diagonals.png)

## Case 1: ordinary two-terminal memristors

Here the network stays linear, so there is no new class of computation. It is three crossbars (a–b, b–c, a–c) sharing wires, and the simulation confirmed superposition holds. You do get some nice operating modes:

- **b grounded:** driving a gives two matrix-vector products at once, read out on b and c.
- **b floating:** each b wire settles to a weighted *average* of the a voltages, and the c currents become I_c = (G_acᵀ + G_bcᵀ D_b⁻¹ G_abᵀ) V_a. That is a normalised two-layer matrix product in one physical step, where D_b is the total conductance on each b wire.
- **Catch:** sneak paths get worse. The shortest parasitic route is two devices in series (a→c→b), versus three in a normal crossbar.

## Case 2: three-terminal devices

This is where it gets new. Suppose the c wire *modulates* the a–b conductance, like a gate on a memtransistor. Then the output is bilinear:

I_b,j = Σ_i W_ij · x_i · z_(i−j+2)

where x is the voltage vector on a, z is the signal on c, and W is the stored weights.

- **Correlation in one step:** with uniform W, the b currents are exactly the cross-correlation of x with z (checked against NumPy). The kernel is set live by voltages instead of being programmed into conductances.
- **A real 3-index tensor:** the array stores T_ijk, but only on the slice k = i − j + 2, so 19 of 125 entries here. That slice is the index pattern of convolution and polynomial multiplication.
- **Possible uses:** reconfigurable convolution or matched filtering, multiplicative gating (attention-like), and native three-body terms for higher-order Ising or SAT-style solvers.

## Is it new?

A few quick searches did not turn up a three-wire-family triangular layout. That was a light look, not a proper literature review. The neighbours I found:

- **Gated crossbars:** memtransistor arrays exist, including dual-gated ones that compute quadratic products for attention scores.
- **Higher-order solvers:** memristor Hopfield/Ising machines with three-body terms are an active area.

So the bilinear ingredient is known. What I did not see is the diagonal-addressing geometry that makes it convolution-shaped.

What did you picture at each triple point: stacked two-terminal memristors (a–b and b–c), or a single three-terminal device? That decides which of these two cases we explore next. 💜

The script is `trigrid.py` in the working folder if you want to tinker.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Single-Step Extraction of Transformer Attention with Dual-Gated Memtransistor Crossbars](https://par.nsf.gov/biblio/10538088)
- [Higher order neural processing with input-adaptive dynamic weights on MoS2 memtransistor crossbars](https://www.frontiersin.org/articles/10.3389/femat.2022.950487)
- [Memristor-based hardware and algorithms for higher-order Hopfield optimization solver outperforming quadratic Ising machines](https://arxiv.org/pdf/2311.01171)
- [How to Incorporate Higher-order Interactions in Analog Ising Machines](https://arxiv.org/pdf/2507.23621)
- [Memristive Transfer Matrices](https://arxiv.org/pdf/1004.0041)
