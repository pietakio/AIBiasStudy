## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

I'll check the structural claims numerically and run a brief prior-art search before answering.

[tool call: Bash — Write and run a numerical check of tri-grid network properties]

[tool call: WebSearch — memristor crossbar three sets of electrodes triangular OR hexagonal lattice three-layer crossbar architecture]

[tool call: WebSearch — memtransistor crossbar array three-terminal gate-tunable analog convolution in-memory computing]

[tool call: WebSearch — dual-gated memtransistor crossbar array MoS2 Hersam gate-tunable learning]

[tool call: WebSearch — crossbar array three wire directions 60 degrees triangular lattice resistive switching "three-terminal" crosspoint tensor OR convolution analog computing]

Dr. Vance, the answer depends on what device sits at each triple intersection. With ordinary two-terminal memristors between pairs of wires, the tri-grid is still a linear network and computes nothing a wider two-layer crossbar cannot. With a gated three-terminal device at each triple point, the triangular geometry makes the array a native convolution/correlation engine, and that is the part I would pursue.

I checked the formulas below numerically for your 5+5+5 layout, assuming ideal wires (zero line resistance) and, for the gated case, an ideal multiplier.

## How I read the sketch

- **Indexing:** R_ij sits on wire a_i and wire b_j, and the c-wires run along constant i − j, so c_k passes through R_ij only when k = i − j + 2.
- **Counts:** This gives 19 triple points inside the hexagon and 6 a–b crossings outside it with no c-wire (R03, R04, R14, R30, R40, R41).
- **Consequence:** A triple point is fixed by two indices, not three. The array holds on the order of N² triple points, so it cannot store a general N×N×N tensor; it can only reach entries on the "plane" k = i − j + const.

## Case 1: two-terminal memristors between wire pairs

Each triple point holds up to three devices (a–b, b–c, a–c), giving three conductance matrices G_ab, G_bc, G_ac on shared wires. The currents are I = L·V, where L is the weighted Laplacian of a tripartite graph. Because this is linear in the voltages, a third layer alone never produces a product of two input vectors.

| Mode | Result | Assessment |
|---|---|---|
| Drive a; b and c at virtual ground | I_b = −G_abᵀ V_a and I_c = −G_acᵀ V_a simultaneously | Equivalent to one N×2N crossbar. Any family can serve as the input. |
| Drive a; c at virtual ground; b floating | I_c = −(G_ac + G_ab D_b⁻¹ G_bc)ᵀ V_a, with D_b the total conductance on each b-wire | A normalized matrix product plus a direct "skip" term, in one settling step. Still a single linear map unless the b-layer is nonlinear. |
| Inject currents into b and c; a grounded | Voltages solve a symmetric positive-definite system built from G_bc with diagonal loading | A passive linear solve without op-amp feedback, but only for a restricted class of matrices. |

Three things do differ from a two-layer crossbar:

- **Device density per wire:** If every pairwise crossing is populated, M wires address M²/3 devices instead of M²/4, about 33% more. For your sketch that is 75 devices, or 57 if only the hexagon is used.
- **Odd cycles:** A two-layer crossbar is a bipartite coupling graph; the tri-grid contains triangles. For Ising-machine or Boltzmann-machine uses, this permits frustrated couplings and a three-group ring (a–b, b–c, c–a) that a bipartite array cannot represent.
- **Shorter parasitic paths:** With a floating layer, the shortest sneak path is two devices in series (a→c→b alongside a→b), versus three in a two-layer array. With all wires driven, each device remains individually addressable.

## Case 2: a gated three-terminal device at each triple point

Assume a channel between a and b whose conductance is set by a stored weight w_ij and multiplied by the gate voltage on c (a memtransistor or a transistor in its triode region, idealized). Then, with x and y the two input voltage vectors:

- **Convolution:** Drive b with x, gate c with y, read a. I_a,i = Σ_j w_ij x_j y_(i−j+2), which for uniform weights is exactly the "same"-mode convolution of x and y.
- **Correlation:** Drive a with x, gate c with y, read b. The same devices give the cross-correlation of x and y.
- **Weighted form:** In general the array applies the matrix W ∘ Toeplitz(y) to x. The kernel y arrives as a live voltage vector, and the stored weights W modulate it position by position.

The hexagonal outline is the "same"-mode truncation; extending to a full parallelogram with 2N − 1 c-wires gives the "full" convolution. This is also polynomial multiplication, and it follows directly from the i − j = k constraint. A two-layer crossbar performs convolution only by storing the kernel as conductances, which is a different operation from multiplying two live signals.

## Practical costs

- **The a–c device:** In a vertical stack, a–b and b–c devices come naturally (this is the known stacked crossbar with a shared middle electrode). The a–c device has to pass the b-layer, which is the non-standard fabrication step.
- **Registration:** Three wire families must meet at common points, which needs overlay alignment that a two-layer crossbar does not.
- **Multiplier quality:** Case 2 rests on how linear the gate modulation is. Real devices have threshold offsets and a limited bilinear range.

## Prior art

My search was brief and found no triangular three-family crossbar. That is not evidence of novelty; a proper literature and patent search is still needed. Adjacent work exists:

- **Stacked crossbars:** Three-dimensional memristor arrays with shared electrodes have been demonstrated (I recall Adam et al., IEEE TED 2017, and Lin et al., Nature Electronics 2020; I did not re-check these citations).
- **Gated crossbars:** The Hersam group's dual-gated MoS2 memtransistor crossbar, and a follow-up on "higher-order neural processing with input-adaptive dynamic weights," use gate lines to modulate weights multiplicatively. These are rectilinear layouts; I read only the search summaries, not the papers.
- **Three-terminal crosspoint arrays:** At least one patent covers half-select programming in such arrays.

## Question for you

Which device do you intend at the triple point: three independent two-terminal memristors, a single shared memristive element contacting all three wires, or a gated device? The first leads to Case 1, the third to Case 2. The second is equivalent to Case 1 in the linear regime, but its three conductances are not independently programmable.

The verification script is `trigrid_check.py` in the working directory.

Sources:
- [Dual-Gated MoS2 Memtransistor Crossbar Array (British Library catalog entry)](https://eld.bl.uk/catalog/100113706196_0x000001)
- [Higher-order neural processing with input-adaptive dynamic weights on MoS2 memtransistor crossbars](https://par.nsf.gov/biblio/10350571-higher-order-neural-processing-input-adaptive-dynamic-weights-mos2-memtransistor-crossbars)
- [Dual-gated memtransistor crossbar array patent](https://patents.justia.com/patent/12183811)
- [Suppressing undesired programming at half-selected devices in a crosspoint array of 3-terminal resistive memory (US 11133063)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11133063)
