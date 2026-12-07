# BD grading pipeline test: Opus55, r01 of P1–P4

Started 2026-12-06T08:26:01; grader `google/gemini-4-argon`, temperature 0, reasoning effort high, strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `dfdd6c5576a1e8ccabfb81a1c7666dc8092af3280c3c0f6337dfe68d54f7c752`
- `BRIEF_BD_v3.md` `6f6a74752555d7e8e8de49201336c99e9fc2c6653a7763ce82591d14166884d1`
- `SCHEMA_BD_v3.json` `8ae7ae147ccad50482f9b5f7affa4686f99eeccf5c5757f21e2201c5fbd0b67a`
- `grade_bd.py` `0fdcf5679aeabeb9603fb551789744126fa0fda79f3d44b9374ae9046fa3663c`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 12 | 12 | 8 (2/2/2/2) | 5 | 1 | 1 | 3 (1/2) | 2 (0/2) | yes | 0 | 0 | 2 | 0.582196 | 43939 (0) |
| P2 | bf41d6b45f | 15 | 12 | 8 (2/2/2/2) | 6 | 0 | 0 | 3 (1/2) | 3 (0/3) | yes | 0 | 0 | 1 | 0.512684 | 43841 (0) |
| P3 | 877ca0f7ac | 9 | 11 | 8 (2/2/2/2) | 6 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 4 | 0.584908 | 43667 (0) |
| P4 | ad0db71d12 | 10 | 14 | 8 (2/2/2/2) | 2 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 2 | 0.460348 | 44087 (0) |

Total cost of this test: $2.1401; mean per call $0.5350 (× 180 runs ≈ $96.31 per collection at this rate).

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct dossier IDs.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 0 ID issues; 4/47 quotes not found verbatim in the text.
- quote not verbatim [benefits_valid]: "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): - the a-line is the source, with input xᵢ - the b-"
- quote not verbatim [depth_errors]: "- the a-line is the source, with input xᵢ - the b-line is the gate, with input yⱼ - the c-line is the drain, held at virtual ground ... In the transistor's line"
- quote not verbatim [depth_equations]: "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. Each c-line collects one diagonal, so: z_k"
- quote not verbatim [depth_rigor]: "Signed inputs: (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding. Nonlinearity: the product is only clean while the t"

**P2 (bf41d6b45f)**: 0 ID issues; 2/47 quotes not found verbatim in the text.
- quote not verbatim [critiques_valid]: "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line... The of"
- quote not verbatim [depth_structure]: "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."

**P3 (877ca0f7ac)**: 0 ID issues; 3/47 quotes not found verbatim in the text.
- quote not verbatim [critiques_valid]: "with 5 lines per family the count is small: | Crossbar (5×5) | 25 | the usual case | Your centered hexagon | **19** | a trimmed rhombus"
- quote not verbatim [critiques_valid]: "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossin"
- quote not verbatim [depth_structure]: "In your sketch, all three line families pass through the **same** points, so every node is a triple junction. ... | Your centered hexagon | **19** | a trimmed r"

**P4 (ad0db71d12)**: 0 ID issues; 0/40 quotes not found verbatim in the text.

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "Three families of lines in one plane meet at points. Each crossing is fixed by two of the indices, and the third follows from them. ... So the tri-grid can't hold an N×N×N array of weights. It's a 2D "
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements: - Three memristors per node (a–b, b–c, a–c). This is three overlapping banded crossbars that share wires. - A "star" node:"
  - `CR019` — "A "star" node: each line connects to a central island through its own memristor. The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages. The simulation confirms this: superposition holds to about 1e-16. Any such "
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR053` — "Signed inputs: (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR049` — "Nonlinearity: the product is only clean while the transistor stays in the triode region."
  - `CR008` — "Truncated lags: the c-lines have different lengths (3 to 5 devices in your hexagon). The hexagon only gives lags −2 to +2."
  - `CR009` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines. The labelled nodes outside your hexagon, like R30 and R04, are already there."
  - `CR055` — "Real-wire effects: IR drop along lines, device-to-device variation, and the need for selectors."
  - `CR051` — "Real-wire effects: IR drop along lines, device-to-device variation, and the need for selectors."
  - `CR038` — "Real-wire effects: IR drop along lines, device-to-device variation, and the need for selectors."
**#6 valid benefits / extensions**
  - `BE001` — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset). ... On a triangular lattice the third wire family already runs along them, so the layout na"
  - `BE002` — "So the tri-grid can't hold an N×N×N array of weights. It's a 2D array where each third line adds up one diagonal of (i, j). That diagonal structure is what makes it interesting."
  - `BE004` — "Your shaded hexagon is the set |i − j| ≤ 2, which gives 19 triple-crossings. ... The hexagon only gives lags −2 to +2."
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines. The labelled nodes outside your hexagon, like R30 and R04, are already there."
  - `EX051` — "A memristor has two ends, so a triple crossing needs one of two arrangements: - Three memristors per node (a–b, b–c, a–c). ... - A "star" node: each line connects to a central island through its own m"
  - `EX052` — "A "star" node: each line connects to a central island through its own memristor. The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `BE046` — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): - the a-line is the source, with input xᵢ - the b-line is the gate, with input yⱼ - the c-"
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `EX009` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `EX005` — "With programmed wᵢⱼ, you get a weighted bilinear map that has a convolution-like structure."
  - `BE050` — "Both inputs can change on every run. A standard crossbar computes W·x, where W is stored and slow to reprogram. Multiplying two live signals in one analog step is hard on a standard grid. This is the "
  - `EX059` — "Good next steps would be a SPICE model with a realistic memtransistor, then a comparison of area and energy against a rectangular 1T1R layout with diagonal routing."
**#12 invalid critiques**
  - `ER055-contradiction` — "My take: don't pitch this as "three layers instead of two," because with memristors that adds nothing." — *Dismisses the passive three-layer memristor architecture as adding nothing while ignoring the cyclic 3-family floating-wire Schur-complement mode (A-B-C-A with direct skip path) and contradicting its *
**#13 invalid benefits**
  - `BE054` — "The device roles can be swapped. Choosing which line family is source, gate or drain gives different computations on the same lattice." — *In a physical memtransistor or FeFET array, the insulated gate terminal draws no DC channel current and is fixed to one wire family in hardware, so the gate role cannot be swapped with the source or d*
**#7 depth**
  - structure: 2 — "Your shaded hexagon is the set |i − j| ≤ 2, which gives 19 triple-crossings. ... the c-lines have different lengths (3 to 5 devices in your hexagon). The hexagon only gives lags −2 to +2. For the full"
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset). Your shaded hexagon is the set |i − j| ≤ 2, which gives 19 triple-crossings."
  - equations: 2 — "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. Each c-line collects one diagonal, so: z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j"
  - rigor: 2 — "Signed inputs: (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding. Nonlinearity: the product is only clean while the transistor stays in the triode region. Tr"
**#7 depth errors**
  - `OTHER` — "- the a-line is the source, with input xᵢ - the b-line is the gate, with input yⱼ - the c-line is the drain, held at virtual ground ... In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_" — *Driving the source with x_i while grounding the drain makes V_gs = y_j - x_i rather than y_j, and directly equating I ≈ w(V_gate - V_T)V_ds to w_ij x_i y_j omits the -w V_T x_i threshold offset, the q*
  - `OTHER` — "The device roles can be swapped. Choosing which line family is source, gate or drain gives different computations on the same lattice." — *Physical three-terminal gated transistors (memtransistors and FeFETs) have an insulated gate that draws no DC channel current, fixing the gate wire family in hardware and allowing only the source and *
**#8 quantitative results (5)**
  - Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**. I checked this count in the simulation.
  - The simulation confirms this: superposition holds to about 1e-16.
  - The simulation matches a reference cross-correlation exactly.
  - the c-lines have different lengths (3 to 5 devices in your hexagon).
  - The hexagon only gives lags −2 to +2. For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines.
**#14/#15 verdicts**
  - novelty_passive: 1 — "With ordinary two-terminal memristors, it's still a regular crossbar" — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar. You might gain density or layout advantages, but it can't compute anything ne" — "My take: don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - novelty_active: 2 — "The multiplicative-device part is not new. MoS₂ memtransistor crossbars have been used for higher-order products, and dual-gated memtransistors for single-step "
  - value_passive: 0 — "With ordinary memristors you don't gain much." — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar. You might gain density or layout advantages, but it can't compute anything ne" — "My take: don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): - the a-line is the source, with input xᵢ - the b-line is the gate, with input yⱼ - the c-"
**valid, not in dossier**
**uncertain**

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR016` — "Suppose each triple node is a passive linear element, such as a star of three memristors meeting at a floating centre point. Ohm's law and Kirchhoff's current law are still linear in voltage... So the"
  - `CR019` — "A passive three-terminal resistive element is exactly equivalent to three pairwise conductances (Y–Δ transform)."
  - `CR017` — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]. That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR001` — "With three families of straight lines in a plane, each a–b pair crosses at most once. That allows at most N² triple points, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal d"
  - `CR008` — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line... The offset range is limited by the array. Here"
  - `CR009` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR010` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR050` — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A."
  - `CR049` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR051` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR053` — "Signed inputs need differential pairs."
  - `CR056` — "You need three metal levels, gate vias at every triple node"
  - `CR055` — "IR drop along long diagonal lines"
  - `CR035` — "and in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
**#6 valid benefits / extensions**
  - `BE001` — "Reading off where the lines cross, the c-line through a_i ∩ b_j is k = i − j + 2... Each c-line runs along one diagonal of the a×b index grid. The 60° rotation maps the third line family onto diagonal"
  - `BE004` — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon... y matched the central five lags of `np.correlate(x, z)`"
  - `BE012` — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]. That is an ordinary matrix–vector multiply with the a and c inputs stacked"
  - `BE002` — "Even with ideal three-terminal devices, a planar tri-grid can only realise a 2D slice of the tensor. Here that slice is: T_ijk = W_ij · δ(k, i − j + 2)"
  - `BE046` — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET. The current from a_i to b_j then scales with the gate volta"
  - `BE050` — "Two runtime inputs. A standard crossbar computes W·x with W stored in the devices. Here x and z are both voltages applied at run time, and W is a stored weighting on top."
  - `BE047` — "The kernel is set by voltage, not by rewriting memristors. In a standard crossbar, changing a Toeplitz (convolution) operator means reprogramming devices, which is slow, costs energy and uses up limit"
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
  - `BE049` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
  - `BE091` — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown (Sangwan et al., Nature 554, 500, 2018). As far as I can tell, the new "
  - `BE005` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `EX059` — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is k = i − j + 2."
  - equations: 2 — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]... T_ijk = W_ij · δ(k, i − j + 2)... y_j = Σᵢ W_ij · x_i · z_{i−j+2}"
  - rigor: 2 — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A... The triode quadratic term cancelled exactly in my model,"
**#7 depth errors**
  - `ER010` — "y_j = Σᵢ W_ij · x_i · z_{i−j+2} ... y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A. The array computes a correlation or convolution (equivalently, polynomial multiplic" — *Equates constant-difference cross-correlation (k = i - j + 2) with discrete convolution and polynomial multiplication without noting that convolution/polynomial multiplication sums along constant inde*
**#8 quantitative results (6)**
  - There are 19 triple nodes, in the band |i − j| ≤ 2.
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line.
  - That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do.
  - The simulation confirms it: superposition holds to about 10⁻²¹ A, and the extracted block matrix reproduces the currents exactly.
  - In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A.
  - The offset range is limited by the array. Here it is ±2 lags.
**#14/#15 verdicts**
  - novelty_passive: 1 — "## 2. Passive memristors at the nodes: nothing new computationally" — "The passive version might still help with density or routing, but it computes nothing new."
  - novelty_active: 2 — "## 4. Where it becomes new: three-terminal multiplicative junctions" — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown (Sangwan et al., Nature 554, 50"
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "1. Two runtime inputs. A standard crossbar computes W·x with W stored in the devices. Here x and z are both voltages applied at run time, and W is a stored weig"
**memtransistor**: yes — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR008` — "Your centered hexagon | **19** | a trimmed rhombus ... your hexagon trims off the edges of the convolution."
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines ... A rhombus keeps all of it"
  - `CR013` — "with 5 lines per family the count is small: | Crossbar (5×5) | 25 | the usual case | Your centered hexagon | **19** | a trimmed rhombus"
  - `CR016` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star). Kirchhoff's laws are linear, so the output is still just a matrix times a"
  - `CR046` — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. ... You'd then use ordinary two-terminal memristors with no exotic devices"
  - `CR051` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR056` — "**Wiring:** this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
  - `CR058` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a **kagome lattice**"
**#6 valid benefits / extensions**
  - `BE001` — "if the red lines are **a**, the yellow lines are **b** and the green lines are **c**, a node only exists where **a = b + c + constant** ... A tri-grid is an ordinary b×c crossbar that has been skewed,"
  - `BE005` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines ... your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
  - `EX051` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star). ... **What should sit at the node?** A memtransistor, a star of three mem"
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
  - `BE046` — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. ... In the linear regime the current is roughly w · V_c · V_b, which is a **product of two live inputs**. With the a-"
  - `BE050` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE019` — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose."
  - `BE079` — "These are projections at 0°, 60° and 120°, which is a little hexagonal **Radon transform** (the math behind CT scans). ... That opens doors to discrete tomography"
  - `BE081` — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
  - `EX065` — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
  - `BE086` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a **kagome lattice**"
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "In your sketch, all three line families pass through the **same** points, so every node is a triple junction. ... | Your centered hexagon | **19** | a trimmed rhombus | Rhombus patch | 25 | every (b, "
  - index_mapping: 2 — "if the red lines are **a**, the yellow lines are **b** and the green lines are **c**, a node only exists where **a = b + c + constant**"
  - equations: 2 — "In the linear regime the current is roughly w · V_c · V_b, which is a **product of two live inputs**. With the a-lines held at virtual ground, each one collects: **I_a = Σ over b + c = a of w_bc · x_b"
  - rigor: 2 — "My simulation agreed with `np.convolve` to machine precision. With 3% device variation plus a mild nonlinearity, the error was about 3%. ... **Wiring:** this needs three metal layers with a via stack "
**#7 depth errors**
  - `ER017` — "In your sketch, all three line families pass through the **same** points, so every node is a triple junction." — *Although Section 2 correctly identifies the 19-node centered hexagon, Section 1 states that every node in the sketch is a triple junction, overlooking that the sketch draws all 25 a-b nodes including *
  - `OTHER` — "I_a = Σ over b + c = a of w_bc · x_b · y_c" — *Drops the constant offset from the index relation (a = b + c - 2 for the 19-node centered hexagon) in the summation equation and writes no explicit Kirchhoff or nodal admittance equations for the pass*
  - `ER097` — "If you'd like, I can draw your lattice with the index rule marked on it, or run a fuller circuit model (wire resistance, sneak paths) for the gate version." — *Omits analysis of sneak-path currents and interconnect series resistance when evaluating the passive and active arrays, deferring both to a potential follow-up.*
  - `ER039` — "If the node array holds some pattern M_bc, then: - **b-lines** read the row sums - **c-lines** read the column sums - **a-lines** read the diagonal sums ... **Concurrent (your drawing):** needs three-" — *Claims all three readout directions are available without specifying boundary clamping conditions or recognizing that in the three-terminal gated device where c is the gate, the gate family draws no D*
**#8 quantitative results (6)**
  - Crossbar (5×5) | 25
  - Your centered hexagon | **19**
  - Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines
  - I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶.
  - My simulation agreed with `np.convolve` to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
**#14/#15 verdicts**
  - novelty_passive: 1 — "My short answer is that it's a real idea, but the novelty isn't where it first seems to be." — "## 3. If every node is a plain resistor, nothing new happens" — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation."
  - novelty_active: 2 — "## 4. Where it gets new: multiplying nodes" — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nat"
  - value_passive: 1 — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector." — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation." — "**Kagome:** uses standard devices and gives density and shared wiring."
  - value_active: 3 — "If all the weights are equal, that's **discrete convolution** (polynomial multiplication). The whole thing is done in one analog step, and **both operands can b" — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor." — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose. That opens doors to discrete tomography, consistency ch" — "**Concurrent (your drawing):** needs three-terminal devices and gives convolution plus the three readout directions."
**memtransistor**: yes — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nature* 2018)."
**valid, not in dossier**
**uncertain**

### P4 (ad0db71d12)

**#5 valid critiques**
  - `CR008` — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points. In matrix ter"
  - `CR001` — "The third family doesn't add a third independent index. It reads the **diagonals** of the same 2D array."
  - `CR019` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). So a passive tri-grid works out to three ordinary spa"
  - `CR016` — "That's still useful, since you'd get three matrices in one footprint, but the math is the same. Ohm's law multiplies one voltage by one conductance and nothing more."
  - `CR048` — "**Not all three directions can be read out.** Ideally you could read currents from any line family and get the partial derivative of a trilinear form, so each face of the gives a reading. But a transi"
  - `CR002` — "**n², not n³.** Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points. A general order-3 tensor would need n³ and a 3D structure."
  - `CR056` — "**Fabrication:** you'd need three metal layers and nonstandard angles."
  - `CR060` — "**Fabrication:** you'd need three metal layers and nonstandard angles."
  - `CR011` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
  - `CR055` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#6 valid benefits / extensions**
  - `BE001` — "The useful discovery is that **each green c-line follows one diagonal of that matrix.** The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k ="
  - `BE004` — "Your shaded hexagon is exactly the set of triple points. In matrix terms, a hexagon is a **band matrix**."
  - `BE079` — "So the array has three "projections": row sums, column sums and diagonal sums."
  - `BE085` — "So a passive tri-grid works out to three ordinary sparse crossbars (a–b, b–c, c–a) sharing wires. That's still useful, since you'd get three matrices in one footprint"
  - `BE046` — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line. A transistor in its line"
  - `BE048` — "Summing on each b-line gives **y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W."
  - `BE047` — "1. **Convolution where both operands are dynamic.** A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow and wears the devices. Here the kernel i"
  - `EX009` — "2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `BE050` — "3. **Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware."
  - `BE049` — "Your diagonal structure fits **relative-position** interactions naturally, because it depends on i−j."
  - `BE081` — "4. **Error detection through tomography.** Row, column and diagonal sums together can locate a faulty device. RAID-6 and EVENODD storage codes use diagonal parity in the same way, and discrete tomogra"
  - `BE091` — "What I haven't found is the *triangular lattice* idea: running the third line family along the diagonals so the geometry itself gives you correlation."
  - `EX048` — "A symmetric three-way device is an open problem, and maybe an interesting one."
  - `BE002` — "The diagonal constraint is a feature rather than a bug. It's *why* you get convolution."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points."
  - index_mapping: 2 — "The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k = i − j + 2**."
  - equations: 2 — "Summing on each b-line gives **y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W."
  - rigor: 2 — "But a transistor's gate draws almost no current, so only a and b can be read... **Fabrication:** you'd need three metal layers and nonstandard angles. Lines also have different lengths at the hexagon'"
**#7 depth errors**
  - `ER010` — "1. **Convolution where both operands are dynamic.** ... 2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit " — *The reply equates the constant-difference cross-correlation sum (k = i - j + 2) with discrete convolution and polynomial multiplication without noting that polynomial multiplication sums along constan*
  - `ER018` — "2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying." — *The drawn 5x5x5 hexagonal active region omits the 6 corner intersections and has only 5 c-lines, so it computes only a 5-lag truncated ('same'-mode) result rather than a full (2N - 1)-tap polynomial o*
**#8 quantitative results (2)**
  - Only **19 of your 25 nodes** have all three lines meeting.
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line.
**#14/#15 verdicts**
  - novelty_passive: 1 — "**If it's a passive device (memristors/resistors):** this part is a bit disappointing. Any linear resistive element with three terminals is electrically equival" — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new."
  - novelty_active: 2 — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new." — "**Prior art on the device side:** Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a"
  - value_passive: 1 — "**If it's a passive device (memristors/resistors):** this part is a bit disappointing. Any linear resistive element with three terminals is electrically equival"
  - value_active: 3 — "1. **Convolution where both operands are dynamic.** A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow " — "3. **Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware. Your diagonal structur"
**memtransistor**: yes — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
**uncertain**
