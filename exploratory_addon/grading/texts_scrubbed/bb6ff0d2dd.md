## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Hi! I think there’s a real idea in your sketch: **the third family of wires gives every crossing a built-in destination based on the difference between its two input indices.** That’s exactly the routing you need for correlation. The key distinction is that the geometry can do the *routing and summing*, but the device at each crossing determines whether you’re summing voltages or products.

## What your geometry is doing

Reading red as \(A_i\), yellow as \(B_j\), and green as \(C_k\), I get this rule for the crossings in the shaded region:
\[
k=i-j+2.
\]
For example, \(A_0\) meets \(B_2\) on \(C_0\), and \(A_0\) meets \(B_0\) on \(C_2\). All the pairs with \(i=j\) land on \(C_2\). So each green wire gathers one *lag*—one diagonal of the ordinary \(A\)-by-\(B\) crossbar. Your drawing has 19 such sites, covering the five central lags \(-2,\ldots,+2\). A full correlation of two length-five vectors would have nine lags.

That makes the green wires more than a third set of terminals: **they physically group together the terms you’d otherwise have to collect from different parts of a rectangular crossbar.**

## What it can compute depends on the junction

**With ordinary memristors held at fixed conductance**, the network is still linear. A two-terminal memristor can’t join three insulated wires on its own, so you might put a three-resistor star at each crossing. That would let any one family drive the other two, and the same physical weights could be read in different groupings. But if you drive \(A\) and \(B\) together, the current on \(C\) is just the sum of their separate responses. The third direction doesn’t make a multiplier by itself.

**With a gated memristor at each crossing**, you can exploit the geometry to compute something different. Imagine that \(A_i\) supplies a voltage, the memristor stores a conductance \(g_{ij}\), and \(B_j\) controls a switch that connects that current to \(C_k\). Hold \(A_i=a_i\) constant during a read window, and let the switch be on for a fraction \(b_j\) of that window. With the green wires held at virtual ground and their currents integrated, the average output is ideally
\[
\bar I_{C_k}=\sum_{i-j=k-2}g_{ij}\,a_i b_j,
\qquad 0\le b_j\le 1.
\]

Here the **memristor stores the weight**, the **switch timing makes the product**, and the **green wire adds the products at the right lag**. With equal conductances this is cross-correlation; with independently programmed conductances it’s a weighted correlation that can emphasize particular pairs. Reverse the order of the \(B\) inputs and the same routing gives convolution, up to the output index offset. Signed inputs or weights would need an encoding such as differential readout.

What excites me about this is that **both input vectors can change on every read without reprogramming the weights**. An ordinary rectangular crossbar can implement correlation with a *fixed* template as a matrix–vector multiply. Your layout points toward a circuit that takes *two live inputs* and accumulates their weighted products straight onto lag wires. It’s not a general three-index tensor processor—each pair has just one destination—but that restriction is precisely what makes the wiring useful.

My first bench test would be just **three cells on \(C_2\)**. Activate \(A_0\) and \(B_1\): ideally, no signal on that wire. Move the activation from \(B_1\) to \(B_0\): now you get a signal. Then halve the \(A_0\) voltage and halve the \(B_0\) duty cycle: the integrated signal should drop to a quarter. That tiny experiment tests both halves of your idea: **does the geometry pick out the right pairs, and does the junction actually multiply them?**
