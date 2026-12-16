## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Hi! The third wire family in your sketch does something really interesting: **it gives each crossing a third address, and the geometry chooses that address for you.** That doesn’t automatically make the grid a tensor computer, but with the right device at each crossing, it could make a compact analog **correlator**—a circuit that compares two input patterns at several shifts in parallel.

The key design question is what the little \(R_{ij}\) at each crossing actually connects. The same drawing can describe two quite different computers.

### 1. With ordinary memristors, it’s a three-way linear network

A conventional crossbar holds its output lines at a reference voltage and sums the currents through its programmed conductances. In your grid, suppose the \(B\) lines are the outputs and each crossing has a conductance from \(A\) to \(B\) and another from \(C\) to \(B\). With the memristor states fixed and the devices read in their approximately ohmic regime, you get

\[
\mathbf I_B = W_{BA}\mathbf a + W_{BC}\mathbf c,
\]

where \(\mathbf a\) and \(\mathbf c\) are the voltages on the other two wire families.

That’s useful: **two different input patterns contribute to the same output in one read.** You can also design the network so another family serves as the output in a separate read. But it’s still linear: changing \(\mathbf c\) adds a contribution; it doesn’t change how \(\mathbf a\) is weighted. As a computation, a conventional crossbar could reproduce that result by treating \(\mathbf a\) and \(\mathbf c\) as one longer input vector. The difference is the physical organization and which couplings you can share.

### 2. If the third wire *controls* the conductance, the geometry becomes part of the computation

Here’s the lovely bit in your drawing. Reading the solid triangular region, the triple crossing of \(A_i\) and \(B_j\) lies on the green line

\[
C_{\,i-j+2},
\]

whenever that index is in range. Along \(B_2\), the red and green indices match: \(A_0\) meets \(C_0\), \(A_1\) meets \(C_1\), and so on. Move up to \(B_3\), and the pairings shift by one: \(A_1\) meets \(C_0\), \(A_2\) meets \(C_1\), and so on. **The wiring itself lines up the two patterns at different offsets.**

Now imagine a cell where \(A\) supplies the signal, \(B\) collects the current, and \(C\) acts as a **control** rather than as another current source. If the cell’s signal conductance varies approximately as \(g_{ij}=g_{0,ij}+w_{ij}c_{i-j+2}\) over its operating range, then after subtracting the baseline current, the output is

\[
\Delta I_{B_j}\approx \sum_i w_{ij}\,a_i\,c_{i-j+2}.
\]

With equal weights, that’s **cross-correlation at the five shifts shown in your sketch**. The center output compares the two patterns without shifting either one; its neighbors compare them shifted by one position in either direction. With programmable weights, each output can emphasize particular pairs. And unlike a fixed-template crossbar, **both patterns can change from one read to the next**.

That’s not an arbitrary three-index tensor contraction: each \(A_i,B_j\) pair sees only one \(C_k\), not every \(C_k\). But that constraint is exactly what makes the layout interesting. You’re putting the pairing rule into the wires rather than asking separate circuitry to rearrange the inputs.

### The first experiment I’d try

I’d start with **one crossing**, not the whole grid. Hold \(B\) at a reference voltage, sweep \(A\), and repeat at two or three \(C\) voltages. Plot the collected \(B\) current against \(A\):

- If changing \(C\) **shifts the curves without changing their slope**, the cell is adding the two inputs.
- If changing \(C\) **changes the slope**, the green wire is controlling how strongly the red signal reaches the yellow output. That’s the ingredient you need for the correlator.

A two-terminal memristor alone doesn’t provide that independent control. For a first prototype, I’d try a transistor as the control element, then add a programmable weight once the multiplication works. That separates the two questions: *does the cell multiply, and does the grid sum the right pairs?*

When you drew each \(R_{ij}\), were you imagining one resistive element at the crossing, or a little cell that could interact differently with all three colored wires? That’s the fork I’d explore first.
