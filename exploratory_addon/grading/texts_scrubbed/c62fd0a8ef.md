## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Simulate tri-grid resistive network]

I worked through your sketch analytically and checked the main claims with a nodal-analysis simulation (`trigrid/sim.py`). In brief: the tri-grid holds O(N²) devices, not N³. If every device is a passive memristor read in its linear range, it still computes only linear maps. There is one real difference from a crossbar, though, and it opens a promising direction if you add a multiplying element at each node.

## 1. Geometry: the third index depends on the other two

Three families of parallel lines at 60° only meet at triple points if each node satisfies one linear relation between the line indices. In coordinates, take b_j: y = jh, a_i: x + y/√3 = id, and c_k: x − y/√3 = kd + offset. Solving gives

**k = i − j + const**

(or i + j if the c-lines are numbered the other way). This has two consequences:

- **Node count.** With N lines per family, the triple points fill a hexagon. For N = 5 there are 19 of them, which matches the shaded region in your drawing (rows of 3, 4, 5, 4, 3). Outside the hexagon, only two lines cross at each point (e.g., your R30 and R40).
- **The structure is not a general 3-tensor.** Any coefficient T_ijk is nonzero only on the plane k = i − j + c. Each c-line collects one diagonal of the a–b index space. That is exactly the index pattern of a correlation or convolution, which matters in Section 3.

The 60° angle itself is not essential. A third family running along the diagonals of an ordinary square crossbar has the same index structure. The triangular layout is just the isotropic version.

## 2. Passive two-terminal memristors only

Kirchhoff's and Ohm's laws are linear in voltage, so every input/output configuration gives outputs linear in the inputs. I confirmed superposition numerically to about 1e-15. What the tri-grid adds is which linear operations are available and how they are wired.

I assumed the "delta" configuration: at each triple point, devices G_ab, G_bc and G_ac connect the three lines in pairs. The modes I checked:

| Configuration | Output | Comment |
|---|---|---|
| Drive a; b and c at virtual ground | I_b = G_abᵀx and I_c = G_acᵀx | Two matrix-vector products from one input broadcast |
| Drive a and b; read c | G_acᵀx + G_bcᵀy | Built-in summing junction (e.g., the Wx + Uh step in an RNN) |
| Drive a; **b floating**; read c | (G_acᵀ + G_bcᵀ S⁻¹ G_abᵀ)x, where S = diagonal of total conductance on each b-line | Kron reduction (Schur complement): two matrices composed in one analog step, with no ADC/DAC in between |

All three are exact in the simulation. Two caveats:

- Each mode can be reproduced by a conventional rectangular crossbar, or by stacked crossbars (e.g., Lin et al., *Nat. Electron.* 3, 225, 2020). So the gain here is density, routing and fewer data conversions, not computational expressivity.
- The floating-layer composite is constrained: all weights are positive, and the composition is normalized by S, which depends on the weights. It is less flexible than an arbitrary matrix product.

The "star" alternative (three devices meeting at a floating center node) is equivalent by the star–delta transform, with only 3 free parameters per site.

## 3. Multiplying three-terminal nodes: the potentially new capability

Suppose the device at each triple point multiplies its a and b inputs, for example a memtransistor or FeFET in the triode regime, where I ≈ κ(V_b − V_th)V_a and the current goes to line c. Because each c-line gathers one diagonal, its current becomes:

**I_c[k] = Σ over (i, j) with i − j = k − c of κ_ij · x_i · y_j**

That is a **cross-correlation (or convolution) of two live input vectors**, computed in one step, with optional per-node weights κ_ij. The simulation reproduces correlation lags −2…+2 exactly for your N = 5 hexagon, since the hexagon sets a limited window of lags.

A standard crossbar can't do this natively: it multiplies an input by *stored* weights, not two runtime signals by each other. Possible uses include matched filtering and correlation of two streaming signals, polynomial multiplication, and structured bilinear layers.

There are real complications:

- **Threshold offset.** The κ·V_th·V_a term contributes a linear offset, which would need differential or reference lines to cancel.
- **Device physics.** Triode-region linearity is limited, and device-to-device variation in V_th is significant.
- **Uneven line lengths.** c-lines in the hexagon pass through 3–5 nodes, so loading and IR drop differ between lines.

Conventional 1T1R arrays already use three line families (word, bit and source lines). The key layout change would be routing one family along the diagonals.

## 4. Physical considerations

- **Stacking.** a/b/c stacked as three metal levels makes the a–b and b–c devices natural vertical structures. An a–c device would need a via through the b level.
- **Density.** With line pitch p, triple points occupy about 2p²/√3 ≈ 1.15p² each, compared with p² for a square crossbar. However, each site can hold 2–3 devices.
- **Graph structure.** As a passive network, the graph is tripartite rather than bipartite, so it contains triangles (odd cycles). This could be relevant for frustrated-coupling problems. But a crossbar with feedback can already implement arbitrary coupling matrices, so I wouldn't call this new yet.

## A question that determines most of this

**What do you envision at each triple point:** pairwise two-terminal devices (delta), a star node, or a three-terminal multiplying device? If the answer is the third, the correlation/convolution direction looks like the strongest one, and I can next model it with a realistic triode I–V curve, V_th variation and line resistance to estimate achievable accuracy. Relevant prior work to check would include memtransistor arrays (Sangwan et al., *Nature* 554, 500, 2018) and in-array linear solvers (Sun et al., *PNAS* 116, 4123, 2019).
