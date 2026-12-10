## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

I'll start by reading your drawing carefully, then check the physics with a quick simulation so we're not just hand-waving.

[tool call: Bash — Simulate tri-grid resistive network properties]

[tool call: WebSearch — memtransistor crossbar three-terminal multiplicative analog computing tensor]

I like this idea, but my answer has two parts. If each triple point is a passive memristor, the tri-grid can't compute anything a normal crossbar can't, and in some ways it's worse. If you put a three-terminal multiplying device at each triple point instead, the triangular geometry produces convolution on its own, which is an interesting result. I checked all of this with a small simulation (`trigrid.py` in your work folder).

## Reading your drawing

- The a-lines (red) run diagonally down-right, the b-lines (yellow) are horizontal, and the c-lines (green) run diagonally up-right.
- Following the labels, vertex R_ij sits on a-line i, b-line j, and c-line **k = i − j + 2**. A triangular lattice always has one linear rule like this tying the three indices together.
- Only 19 of the 25 a–b crossings are true triple points, which gives you the shaded hexagon. R30, R40, R03 and R04 fall outside it, which matches your drawing.
- This is the same lattice you get by slicing a 3D cubic lattice along the diagonal plane where i + j + k is constant. So the tri-grid is a flat slice of a 3D tensor, and I think that's the right way to see what it can and can't do.

## Case 1: passive memristors, so it's still linear

Suppose each triple point holds three memristors joined at a floating centre node (a "Y" junction). The simulation confirms:

- **It's linear.** Ohm's law plus Kirchhoff's law give I = L·V, where L is a symmetric 15×15 matrix with rows summing to zero. You can't get a product like V_a·V_b·V_c from linear resistors, however you arrange the wires.
- **It reduces to three ordinary crossbars.** The standard Y-to-Δ (star-to-triangle) conversion turns each junction into three separate two-terminal conductances: a–b, b–c and a–c. The tri-grid behaves exactly like three overlapping ordinary crossbars.
- **Those matrices are banded.** Each pair (i, j) meets at only one point, so each pairwise matrix can only have nonzero entries where |i − j| ≤ 2. That's 19 entries instead of 25.

So as a matrix multiplier, it's an ordinary crossbar with fewer adjustable weights and more fabrication difficulty. If you built it by stacking layers (a / switching film / b / switching film / c), you'd also lose the direct a–c coupling. That's basically the stacked 3D crossbar design already used in commercial memory (e.g. Intel's 3D XPoint).

## Case 2: three-terminal devices make the geometry useful

Now put a gate-controlled memristive device at each triple point: c-line as gate, a and b as source and drain. Memtransistors like this have been built in real crossbars ([MoS₂ memtransistor crossbar](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)). In the low-voltage regime where such a transistor acts like a resistor, its current is roughly

$$I \approx w_{ijk}\,V_{c,k}\,(V_{a,i}-V_{b,j})$$

which multiplies two inputs together, weighted by the stored value w. Summing currents on b-line j and using the lattice rule i = j + k − 2 gives

$$I_{b,j} = \sum_k w_{jk}\, x_k\, V_{a,\,j+k-2}$$

That's a weighted sliding-window correlation (a convolution), and the wiring does the index shifting for you. A normal crossbar has no index arithmetic: any weight can sit anywhere. Here the lattice adds indices. With all weights equal, the a-lines would pick up products of b and c entries whose indices add up correctly, which is the same bookkeeping as multiplying two polynomials. Possible uses:

- convolution, or filters whose taps are set by an input signal
- multiplicative interactions (one signal gating another), which ordinary memristor grids can't do directly ([Frontiers paper on this](https://par.nsf.gov/servlets/purl/10350571))
- polynomial multiplication, and with weights, filters that change across the signal

The limit is that you only get one slice of a full three-way weight table (19 of 125 entries for size 5). A fully general three-way operation would need a real 3D structure, or several slices with different constants.

## Smaller properties worth noting

- **Three ways to read it.** You can drive any two families and read the third. A crossbar has two directions (forward and transpose, which backpropagation uses); this has a three-way symmetry, which might suit learning rules that update along all three directions.
- **Sneak paths.** With every line held at a fixed voltage, the a–b couplings just waste power between driven lines; they don't corrupt the reading. Wire resistance would turn that into an accuracy error.
- **Fabrication.** Three wires meeting at one point means three metal layers that all have to reach a single device. That's the main practical obstacle.

## Where I'd go next

1. Treat the tri-grid as a hardware convolution or multiplicative-interaction engine and simulate it with realistic memtransistor behaviour rather than ideal resistors.
2. Check whether the convolution structure beats simply putting a Toeplitz (constant-diagonal) matrix in an ordinary crossbar. The likely advantage is that both signals are live inputs rather than one being frozen in as weights.
3. Look at other index rules, like i + j + k = N. Those come from relabelling the line directions and give true convolution rather than correlation.

Which way are you most drawn to? I'm happy to build a more detailed simulation of the three-terminal version next.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS₂ memtransistors (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Dual-gated memtransistor crossbars for multiplicative neural layers (NSF PAR)](https://par.nsf.gov/servlets/purl/10350571)
- [Memristive, Spintronic, and 2D-Materials-Based Devices review (arXiv)](https://arxiv.org/pdf/2203.06147)
