## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

The most promising interpretation of your sketch is a **programmable correlator for two live input vectors**. A conventional memristor crossbar combines one live vector with a stored matrix. Your third wire family could carry a second live vector, while the triangular geometry determines which pairs of inputs contribute to each output. The key distinction is that **the wiring selects the pairs; the cell at each crossing has to multiply them**.

### What the geometry gives you

I read the red lines as \(A_i\), the horizontal lines as \(B_j\), and the green lines as \(C_k\), each numbered \(0\) through \(4\). For the solid crossings in the sketch, the three indices satisfy
\[
k=i-j+2.
\]
For example, \(B_2\) meets \(A_i\) and \(C_i\) at the same site, while \(B_3\) meets \(A_i\) and \(C_{i-1}\). The five \(B\) lines have \(3,4,5,4,3\) sites, respectively: 19 cells in all. So each horizontal line already selects a different **relative shift** between the red and green inputs.

Suppose \(A_i\) carries \(x_i\), \(C_k\) carries \(y_k\), and the cell at \((i,j)\) stores a weight \(w_{ij}\). If that cell delivers a current proportional to \(w_{ij}x_i y_k\) into a virtual-ground summing node on \(B_j\), the output is
\[
I_{B_j}=\sum_{\substack{0\le i\le4\\0\le i-j+2\le4}}
w_{ij}\,x_i\,y_{i-j+2}.
\]
With uniform weights, this gives five central lags of the cross-correlation in parallel. The middle line gives the dot product; its neighbors give the one-sample shifts. Reverse the order of the green inputs and the same geometry gives the central samples of a convolution. With individually programmed weights, each lag can weight its contributing pairs differently.

That is a **structured bilinear computation**, not a general three-index tensor operation: each output sees only the pairs permitted by the geometry. That restriction is what makes the layout useful for correlation.

### What the cell has to do

If the crossings are built only from two-terminal memristors operated in their linear read regime, then for fixed stored states the entire array is still a linear resistive multiport. Driving both \(A\) and \(C\) gives a sum of two linear responses at \(B\), not a product. A third wire adds a port, but not a multiplication.

One candidate cell would use \(C_k\) to **modulate the conductance** from \(A_i\) to \(B_j\), with the stored state setting the modulation slope. In a limited signal range, the target behavior is
\[
G_{ij}(y_k)\approx G_{0,ij}+w_{ij}y_k.
\]
With \(B_j\) held at virtual ground, the branch current is \(G_{0,ij}x_i+w_{ij}x_i y_k\). A reference or differential readout can remove the first term. The device question is whether the modulation slope can be programmed repeatably and read without disturbing the stored state—not merely whether a device has three terminals.

### The first experiment I would run

Test **one crossing** before fabricating the grid. At a fixed programmed state, measure its output current at four combinations of input levels and form
\[
\Delta_{xy}I=
I(x_1,y_1)-I(x_1,y_0)-I(x_0,y_1)+I(x_0,y_0).
\]
This is zero for an additive response \(f(x)+g(y)\), even if either response is nonlinear. For the desired cell it is \(w\,\Delta x\,\Delta y\). Sweep the input levels and programmed states to see whether that scaling holds over a useful range. That experiment separates the multiplication question from array-level issues such as line resistance and readout loading.

The distinctive idea is not correlation itself; it is **using the three wire directions to route the right pairs of live signals directly to the right lag outputs**, while keeping a programmable coefficient at each site. If one input is fixed, a conventional crossbar can absorb it into the stored weights. The strongest case for your tri-grid is when **both inputs change from read to read** and the weights stay in place.
