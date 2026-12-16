## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

, I think the green lines are doing something genuinely interesting here. They don’t just give each crossing a third connection. **They sort the red–yellow crossings by the difference of their indices.** That gives the grid a natural way to compute correlations—if the cell at each crossing can multiply two live signals.

### What I see in your drawing

I’m reading red as \(A_i\), yellow as \(B_j\), and green as \(C_k\), with the crossings in the shaded hexagon as the active cells. Then the crossing of \(A_i\) and \(B_j\) lands on
\[
C_k,\qquad k=i+2-j.
\]

So \(C_2\) runs through all the equal-index pairs: \((0,0),(1,1),\ldots,(4,4)\). The neighboring green lines collect pairs offset by one; the outer green lines collect pairs offset by two. That’s why you get **3, 4, 5, 4, 3** cells on the five green lines. The hexagon is what you get when you keep the central five lags of a five-by-five correlation.

### What it computes depends on the crossing

**With ordinary memristors read as fixed conductances, it’s a three-bank linear circuit.** A conventional memristor has two terminals, so the three-way crossing needs a circuit definition—say, three devices connected to a shared local node, or devices linking pairs of lines. With the states held fixed and the devices in their linear read regime, you can drive both \(A\) and \(B\) and collect a weighted sum on \(C\). But the two inputs still *add*; the third wire doesn’t make them multiply.

**With a multiplying cell, it becomes a programmable correlator.** Imagine \(A_i\) controlling the conductance of a path from \(B_j\) to \(C_k\). If the signal-dependent current into \(C_k\) is proportional to \(w_{ij}a_i b_j\), then the green wire adds those currents for free:
\[
I_{C_k}\propto
\sum_{i-j=k-2} w_{ij}\,a_i b_j.
\]

With equal weights, \(C_2\) gives the dot product of the two input vectors, and \(C_4\) gives \(a_2b_0+a_3b_1+a_4b_2\). The other wires give the other shifts, all in parallel. You could reverse the ordering of one input to get convolution instead, or extend the grid to nine green lines to collect all nine lags.

The distinction from the usual memristor matrix multiply is **what can change from one read to the next**. A conventional crossbar multiplies a live vector by a stored matrix. Here, **both vectors can be live**, and the stored memristor weights determine how much each pair contributes. Mathematically, it’s a sparse tensor contraction: the wiring itself encodes which triples \((i,j,k)\) are allowed. You could build the same computation with multipliers and separate summing circuits; the nice thing about your geometry is that the green wires *are* the routing and the summing circuits.

### The first experiment I’d try

I’d build just **one crossing**, unweighted at first. Use \(A\) to modulate a transistor’s channel conductance, apply a small read voltage on \(B\), and hold \(C\) at virtual ground with a current-sensing amplifier. Then measure the part of the current that only appears when *both* inputs change:
\[
I(a,b)-I(a,0)-I(0,b)+I(0,0).
\]
If that tracks \(ab\) over a useful range, you’ve found a working cell. Next I’d put three of them on one green line and see whether the measured current gives the predicted shifted dot product. I’d add programmable memristor weights after that, so you can tell whether any error comes from the multiplier, the summing line, or the weight device.

The part I’d keep from your sketch even if the cell circuit changes is that third direction. **Red and yellow choose a pair; green tells you where its contribution belongs.** That’s a useful architectural idea in its own right.
