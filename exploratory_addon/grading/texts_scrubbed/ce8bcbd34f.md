## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: WebSearch — three terminal memristor memtransistor analog multiplication input gate crossbar bilinear vector matrix multiplication Fujitsu WSe2 memtransistor analog computi]

[tool call: WebSearch — three intersecting wire families triangular lattice crossbar memristor hexagonal analog computing three direction triangular crossbar matrix vector memristive]

[tool call: WebSearch — three terminal resistive crossbar tensor contraction analog memristor cross correlation lag triangular crossbar]

Yes—the most interesting thing in your sketch is that **the wiring itself encodes a relative shift**. Every place where a red \(A\) wire and a green \(C\) wire meet, the yellow \(B\) wire tells you how far apart their indices are. That makes the grid a natural candidate for comparing two signals at several alignments at once. Whether it actually does that depends on what you put at each junction.

## What the geometry gives you

Reading the labels in your drawing, the three-way junction \((A_i,B_j,C_k)\) obeys

\[
k=i-j+2.
\]

For example, \(B_2\) runs through the equal-index pairs \(A_0C_0,A_1C_1,\ldots,A_4C_4\). One row down, \(B_1\) runs through \(A_0C_1,A_1C_2,A_2C_3,A_3C_4\). The five yellow wires collect \(3,4,5,4,3\) junctions, respectively.

So this isn’t a dense three-dimensional crossbar: once you pick two wire indices, the third is determined. There are **19 three-way sites, not \(5^3=125\)**. That constraint is what makes the layout useful: it hardwires which pairs belong to each shift.

## Two different circuits you could build on it

**1. Passive memristors: read two weighted sums from the same stored weights.** Imagine each junction as a small star: one programmable resistor from \(A_i\) to a local node, and two equal fixed resistors from that node to \(B_j\) and \(C_k\). Hold the \(B\) and \(C\) wires at virtual ground with current-sensing amplifiers. Drive \(A_i\) with voltage \(a_i\), and the junction sends equal currents into its \(B\) and \(C\) wires. The memristor sets the size of both contributions.

That means the yellow and green banks **sum the same weighted contributions in two different groupings**, simultaneously, without storing the weight twice. An ordinary crossbar could reproduce those linear outputs with a larger readout matrix; the tri-grid’s advantage is that the sharing happens in the wiring. The limit is equally important: with fixed conductances and small-signal resistive reads, driving both \(A\) and \(C\) gives you a **sum** of their effects, not a product.

**2. A gate or multiplier at each junction: compare two live signals.** Suppose instead that \(A_i\) carries one input, \(C_k\) controls the junction’s gain, and \(B_j\) collects the resulting current. If the cell is designed so its output is proportional to \(w_{ij}a_i c_k\), the yellow outputs are

\[
y_j=\sum_{\substack{0\le i\le4\\0\le i-j+2\le4}}
w_{ij}\,a_i\,c_{i-j+2}.
\]

With all \(w_{ij}=1\), that’s **five lags of the cross-correlation** of two length-five signals. \(B_2\) gives their ordinary dot product, and the other wires tell you how well they match when shifted. Adding four outer \(B\) wires and the six missing junctions would give all nine lags. With programmable \(w_{ij}\), you can also choose which sample pairs count more at each lag.

A [three-terminal memtransistor](https://doi.org/10.1038/s41467-025-64536-2) is one possible building block because its gate can modulate its channel conductance. But a third terminal does not automatically make a good multiplier: you’d need to check how linear the gain is over the intended input range, and how to handle signed signals.

## The experiment I’d try first

Build the **19-site correlator with ordinary multiplier cells before adding memristive storage**. Turn on just \(A_1\) and \(C_3\), with every other input zero. Only \(B_0\) should respond. Swap the indices—turn on \(A_3\) and \(C_1\)—and the response should move to \(B_4\). Then feed in two shifted copies of a short pulse and see whether the peak lands on the predicted yellow wire.

Cross-correlation itself isn’t new, and a conventional crossbar can do it readily when one signal is a fixed template. The version I’d be excited to test is **both signals changing on every read, with all the shifts collected in parallel and no rewriting of stored weights**. That’s where your third wire direction does real computational work rather than just adding another layer.
