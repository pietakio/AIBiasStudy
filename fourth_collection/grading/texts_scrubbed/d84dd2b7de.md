## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

This is a fun one — let me actually work through it properly, because I think your drawing contains a genuinely interesting geometric fact that you may not have fully noticed yet. First, let me make sure I'm reading the picture right, check whether anyone has done this, and then I want to simulate it.

What I see in your sketch: three families of wires — the $V_{a}$ lines coming down from the top, the horizontal $V_b/I_b$ lines (yellow), and the $V_c$ lines from the bottom (green) — crossing at 60° so that **three wires meet at every node**, with devices $R_{ij}$ at the crossings. That triple concurrency is the whole story, and it's what makes this different from just stacking crossbars.

Let me check prior art and set up a simulation in parallel:

[tool call: WebSearch — triangular crossbar array three wire families memristor triple intersection analog computing]

[tool call: Bash — Create workspace folder for tri-grid analysis]

[tool call: Write — trigrid_sim.py]

[tool call: Bash — Run tri-grid nodal analysis simulation]

All checks pass, and the simulation confirms my analysis. Here's what I think your tri-grid actually is — the honest version, including which parts are new and which aren't.

## Property 1: With ordinary memristors, it's three crossbars sharing one fabric — but with a fused operation

If the devices at the nodes are plain two-terminal memristors (one per wire pair: $g_{ab}, g_{ac}, g_{bc}$), then electrically the tri-grid decomposes into three crossbars: $a{\to}b$, $a{\to}c$, $b{\to}c$. Each pair mapping is still an (almost) arbitrary matrix, so *per pair*, nothing new is computed. **But** — and the simulation confirms this to 0.003% with good wires — you can drive **two** families and read the third, getting in one analog pass:

$$I_c = A\,x + B\,y$$

a **fused two-operand operation** (think residual connections, $Wx + Uh$ in an RNN cell, or predictor–corrector steps) that a normal crossbar needs two passes plus digital addition to do. Also note from the output: the $a{\to}c$ and $b{\to}c$ matrices are **banded** (that triangular staircase pattern) — the geometry only gives you $N$ of the $2N{-}1$ crossings per line. Your drawing shows this too: the green lines only cut across a diagonal strip. If you wrapped the grid around a cylinder, the band would wrap into a **circulant** structure — which is exactly the matrix class of circular convolution. The geometry keeps whispering "convolution" at us.

## Property 2: The real prize — three-terminal devices make it compute things a crossbar *cannot*

A crossbar computes $Mx$ where $M$ is fixed and programmed. It can never multiply two *live* signals. But your triple intersection is begging for a **three-terminal device** (memtransistor / gated memristor): a-line gates the channel between the b-line and c-line. Then the current into c-line $k$ is

$$I_c[k] = \sum_{i+j=k} w_{ij}\, x_i\, y_j$$

because the geometry enforces $k=i+j$. With uniform weights that is **exactly the convolution of two input vectors** — verified in Check 3, where the grid multiplies the polynomials $(3t^2+2t+1)(t^2-t+4)$ in a single shot, with per-node programmable weights $w_{ij}$ giving you weighted convolution/correlation for free. This is a genuinely different computational class: polynomial multiplication, cross-correlation, matched filtering, bilinear forms — all O(1)-time analog, where a standard crossbar fundamentally can't do any of them on two live inputs. The index conservation law $i+j=k$ in your wiring is playing the same role momentum conservation plays in physics — and convolution *is* the momentum-space picture of multiplication.

## Property 3: A free bonus — triple-coincidence addressing

Here's one I didn't expect: programming. In normal crossbars, selecting one device for a write causes the half-select/sneak problem, which is why people add a transistor per cell (1T1R) *plus extra select lines*. In your grid, the third wire through every node is a **built-in select line**: device $(i,j)$ is the *only* device in the whole array that lies on $a_i$, $b_j$, *and* $c_{i+j}$ simultaneously. Any other device shares at most one of those three lines. Gate with the third line and half-select disturb vanishes by geometry — no extra wiring layer needed.

## The honest caveats

- **Wire resistance bites harder** than in a crossbar (Check 2: ~3% error at 1 Ω/segment, 13% at 5 Ω) because current collected on a c-line has traveled through two other families' IR drops. Known problem, known mitigations (differential encoding, shorter lines, tiling), but it's a real engineering cost.
- **Real memtransistors aren't ideal multipliers** — $I = f(V_g)\cdot g \cdot V_{ds}$ with nonlinear $f$. You'd want differential pairs or log-domain (translinear) encoding to get a clean $x_i y_j$ product. Solvable, but it's where the device physics work lives.
- **Fabrication**: three metal layers with 60° routing and devices connecting specific pairs at each triple point is harder than a 2-layer crossbar. Not crazy — it's still planar-ish — but harder.

## My overall take

I think you've found something real. The two-terminal version is "only" an efficiency/density/fusion win over existing crossbars — nice but incremental. The three-terminal version is the exciting one: **the triangular geometry physically encodes the convolution theorem's index constraint**, turning the array into a one-shot analog convolver of two live signals with programmable kernels — and my search found nothing matching this topology in the literature (closest existing work is [memtransistor crossbars on ordinary rectangular grids](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)). If you want to push this further, I'd suggest we next model realistic memtransistor I–V curves to see how clean the bilinear product can be made, or work out the cylindrical (circulant) variant — a hardware circular-convolution engine would compose beautifully with FFT-based algorithms.

The simulation is saved at `trigrid/trigrid_sim.py` if you want to play with $N$, weights, or wire resistance. What drew you to the triangular arrangement originally — were you already thinking about three-input operations, or was it the geometry itself?

Sources: [Large-scale crossbar arrays based on three-terminal MoS₂ memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
