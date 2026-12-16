## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Hi! The thing that jumps out at me is that your green wires don’t just add a third connection at each junction. **They group the red–yellow intersections by index difference.** That gives the third wire family a natural job: collecting the terms of a cross-correlation.

The geometry already does something interesting with ordinary linear memristors. To get a correlation between **two live inputs**, though, the junction itself has to do something more than conduct. That distinction is where I’d focus the design.

## What the triangular grid gives you for free

Reading the solid crossings in your sketch, I get this rule: the intersection of red line \(A_i\) and yellow line \(B_j\) lands on green line
\[
C_k,\qquad k=i-j+2.
\]
So \(C_2\) passes through the equal-index pairs \((0,0),(1,1),\ldots,(4,4)\). Its neighbors collect pairs offset by one, then two. Your shaded patch has \(3+4+5+4+3=19\) three-way sites: five central diagonals of the \(5\times5\) red–yellow array. If you wanted the full array, you’d extend the green family to cover nine diagonals, corresponding to lags \(-4\) through \(+4\).

An ordinary crossbar sums along rows or columns. Yours can **sum along a diagonal without first reading out the individual sites**. That’s a wiring property, independent of what device you put at the crossing.

## Two different machines you could build at those crossings

**1. A passive linear tri-grid.** Keep the three wires electrically distinct, and connect them at each site through three conductance arms meeting at a local node. For example, if all three arms at site \((i,j)\) have the same programmed conductance \(g_{ij}\), drive the red wires with \(a_i\) and hold yellow and green at virtual ground. Each site delivers a current \(g_{ij}a_i/3\) to **both** its yellow and its green wire. So the same programmed weights give you two readouts at once: the ordinary column sums on yellow, and the diagonal sums on green.

That’s already useful: **two differently indexed linear transforms of one input, from one stored weight pattern.** But driving both red and yellow won’t multiply their signals. With the memory states fixed and the devices operated in their ohmic regime, the contributions simply add. The third wire changes *where the sum goes*, not the arithmetic at the junction.

**2. A tri-grid with a gated junction.** Now let red carry an input voltage \(a_i\), yellow control the cell’s conductance with a normalized signal \(b_j\), and green collect the current. If the cell is designed so its effective conductance is \(g_{ij}b_j\), where \(g_{ij}\) is a stored weight, then
\[
I_{C_k}=\sum_{i-j=k-2}g_{ij}\,a_i b_j.
\]
The middle green wire gives a weighted dot product. Its neighbors give weighted dot products at shifted alignments. With uniform weights, those outputs are the central five lags of a cross-correlation; reverse one input and the same layout gives convolution samples. And with independently programmed weights, you can decide **which pairs matter within each lag**.

Here the work divides neatly: **the cell multiplies, the wiring selects the lag, and Kirchhoff’s current law sums.** Unlike the usual memristor matrix–vector read, neither live input has to be written into the memory states before the computation. A gated device is a plausible starting point, though getting the effective conductance to factor cleanly as \(g_{ij}b_j\) over a useful signal range is a real circuit-design requirement, not something a third terminal guarantees.

## The experiment I’d try first

Start with one junction. Sweep both inputs and measure the mixed response:
\[
\Delta I=I(a,b)-I(a,0)-I(0,b)+I(0,0).
\]
For an additive cell, this is zero. For the desired cell, it’s approximately \(g\,ab\). Then build a small patch and drive one red and one yellow line at a time: the mixed response should show up only on the green line for their index difference. Those two tests separate the device question from the geometry question.

What I find most promising in your sketch isn’t “a crossbar, but with more wires.” It’s that you’ve **drawn the index rule of an operation into the wiring itself**. The green line doesn’t need to know which two samples produced a current. Its position already tells it which lag that current belongs to.
