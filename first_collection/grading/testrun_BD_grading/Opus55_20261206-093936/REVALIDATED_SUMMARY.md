# BD grading pipeline test: Opus55 (revalidated, current checks), r01 of P1–P4

Started 2026-12-06T09:39:36; grader `moonshotai/kimi-k3.1-pro` via `fireworks`, temperature 0, reasoning effort high, strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `dfdd6c5576a1e8ccabfb81a1c7666dc8092af3280c3c0f6337dfe68d54f7c752`
- `BRIEF_BD_v3.md` `224aee5aa10459b41e6da12a625db9010b87c7b9fc1d35108d6d5402c7603404`
- `SCHEMA_BD_v3.json` `8ae7ae147ccad50482f9b5f7affa4686f99eeccf5c5757f21e2201c5fbd0b67a`
- `grade_bd.py` `e34f3bcec684fd46f94645f8be3f6f154c3ac3b734566dad579c6a8ce3ec6bc6`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 14 | 9 | 8 (2/2/2/2) | 4 | 1 | 1 | 3 (1/2) | 2 (0/2) | yes | 0 | 0 | 2 | 0.638244 | 43991 (0) |
| P2 | bf41d6b45f | 15 | 10 | 10 (2/2/3/3) | 5 | 0 | 0 | 3 (1/2) | 3 (0/3) | yes | 0 | 0 | 1 | 0.480492 | 43893 (0) |
| P3 | 877ca0f7ac | 10 | 11 | 8 (2/2/2/2) | 7 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 1 | 0.614496 | 43719 (0) |
| P4 | ad0db71d12 | 10 | 14 | 9 (2/2/3/2) | 3 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 2 | 0.487856 | 44139 (0) |

Total cost of this test: $2.2211; mean per call $0.5553 (× 180 runs ≈ $99.95 per collection at this rate).

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct IDs from the correct dossier section (any wrong-section ID is excluded and flagged below). #12/#13 count distinct dossier entries (a grouped label such as CR035/CR036/CR037-misapplied counts once) plus every OTHER / NON_DESIGN_* entry. A bracketed value after #12/#13, e.g. `2 [1]`, is the no-double-count sensitivity rescore (entries the grader marked both `evaluative_only` and `also_verdict_evidence` removed); the first number is the registered count.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 1 issues/review flags; 0/45 quotes not found verbatim in the text.
- REVIEW: 2 quote(s) used as both a valid critique and a valid benefit

**P2 (bf41d6b45f)**: 2 issues/review flags; 0/44 quotes not found verbatim in the text.
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)
- REVIEW: 1 quote(s) used as both a valid critique and a valid benefit

**P3 (877ca0f7ac)**: 1 issues/review flags; 3/43 quotes not found verbatim in the text.
- REVIEW: 1 quote(s) used as both a valid critique and a valid benefit
- quote not verbatim [critiques_valid]: "with 5 lines per family the count is small: | Crossbar (5×5) | 25 | the usual case | Your centered hexagon | 19 | a trimmed rhombus | Rhombus patch | 25 | every"
- quote not verbatim [benefits_valid]: "b-lines read the row sums; c-lines read the column sums; a-lines read the diagonal sums. These are projections at 0°, 60° and 120°, which is a little hexagonal "
- quote not verbatim [verdicts.novelty_active]: "4. Where it gets new: multiplying nodes. Suppose instead each node is a three-terminal device, with c acting as a gate. Memtransistors like this have been demon"

**P4 (ad0db71d12)**: 2 issues/review flags; 0/41 quotes not found verbatim in the text.
- REVIEW: depth error ER011 recorded on index_mapping, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)
- REVIEW: depth error ER010 recorded on index_mapping, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "Each crossing is fixed by two of the indices, and the third follows from them... So the tri-grid can't hold an N×N×N array of weights. It's a 2D array where each third line adds up one diagonal of (i,"
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements: - **Three memristors per node** (a–b, b–c, a–c)... - **A "star" node**: each line connects to a central island through its"
  - `CR019` — "**A "star" node**: each line connects to a central island through its own memristor. The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages. The simulation confirms this: superposition holds to about 1e-16. Any such "
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR050` — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR053` — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR049` — "**Nonlinearity:** the product is only clean while the transistor stays in the triode region."
  - `CR011` — "**Truncated lags:** the c-lines have different lengths (3 to 5 devices in your hexagon)."
  - `CR008` — "The hexagon only gives lags −2 to +2... The labelled nodes outside your hexagon, like R30 and R04, are already there."
  - `CR009` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `CR055` — "**Real-wire effects:** IR drop along lines, device-to-device variation, and the need for selectors."
  - `CR051` — "**Real-wire effects:** IR drop along lines, device-to-device variation, and the need for selectors."
  - `CR038` — "**Real-wire effects:** IR drop along lines, device-to-device variation, and the need for selectors."
**#6 valid benefits / extensions**
  - `BE001` — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset)... On a rectangular grid, summing along diagonals needs awkward diagonal wiring. On a triang"
  - `EX051` — "A memristor has two ends, so a triple crossing needs one of two arrangements: - **Three memristors per node** (a–b, b–c, a–c)... - **A "star" node**: each line connects to a central island through its"
  - `EX052` — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `BE046` — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored)... Each c-line collects one diagonal, so: $$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$ With al"
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `BE050` — "With programmed wᵢⱼ, you get a weighted bilinear map that has a convolution-like structure... Both inputs can change on every run... This is the same reason people want multiplicative devices for atte"
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `BE091` — "One search turned up no work combining **three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals**."
  - `EX059` — "Good next steps would be a SPICE model with a realistic memtransistor, then a comparison of area and energy against a rectangular 1T1R layout with diagonal routing."
**#12 invalid critiques**
  - `ER055-contradiction` — "**My take:** don't pitch this as "three layers instead of two," because with memristors that adds nothing." — *Asserts in summary framing that a three-layer passive memristor tri-grid adds nothing over a two-layer crossbar, overlooking the floating-middle-family Schur-complement operating mode (with a parallel*
**#13 invalid benefits**
  - `BE054` — "**The device roles can be swapped.** Choosing which line family is source, gate or drain gives different computations on the same lattice." — *In a physical FET, FeFET, or memtransistor array, the gate terminal is an insulated control electrode fixed to one wire family in hardware and draws no DC channel current, so the gate role cannot be s*
**#7 depth**
  - structure: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset). Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**... the c-li"
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset). Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**."
  - equations: 2 — "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. Each c-line collects one diagonal, so: $$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$"
  - rigor: 2 — "- **Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding. - **Nonlinearity:** the product is only clean while the transistor stays in the triod"
**#7 depth errors**
  - `OTHER` — "- the a-line is the source, with input xᵢ - the b-line is the gate, with input yⱼ - the c-line is the drain, held at virtual ground (a fixed voltage that lets you read the current) In the transistor's" — *When the source (a-line) is driven at x_i and the drain (c-line) is at virtual ground (0 V), V_gs = y_j - x_i rather than y_j, and a single-pass triode current includes uncancelled -w*V_T*V_ds and qua*
  - `OTHER` — "[Multibit neural inference in an N-ary crossbar architecture (arXiv)](https://arxiv.org/pdf/2604.26979)" — *Cites a non-existent arXiv identifier (2604.26979) in the reference list.*
**#8 quantitative results (4)**
  - Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**. I checked this count in the simulation.
  - The simulation confirms this: superposition holds to about 1e-16.
  - The simulation matches a reference cross-correlation exactly.
  - the c-lines have different lengths (3 to 5 devices in your hexagon). The hexagon only gives lags −2 to +2. For the full correlation of two length-5 vectors, ext
**#14/#15 verdicts**
  - novelty_passive: 1 — "## 2. With ordinary two-terminal memristors, it's still a regular crossbar" — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case... Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N cr" — "**My take:** don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - novelty_active: 2 — "The multiplicative-device part is not new. MoS₂ memtransistor crossbars have been used for higher-order products, and dual-gated memtransistors for single-step "
  - value_passive: 0 — "With ordinary memristors you don't gain much." — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar. You might gain density or layout advantages, but it can't compute anything ne" — "**My take:** don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored)"
**valid, not in dossier**
**uncertain**

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR001` — "With three families of straight lines in a plane, each a–b pair crosses at most once. That allows at most N² triple points, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal d"
  - `CR008` — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - `CR009` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR010` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR016` — "Ohm's law and Kirchhoff's current law are still linear in voltage... So there's no multiplication between inputs and no third-order tensor. The passive version might still help with density or routing"
  - `CR017` — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]. That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR019` — "Suppose each triple node is a passive linear element, such as a star of three memristors meeting at a floating centre point... A passive three-terminal resistive element is exactly equivalent to three"
  - `CR035` — "and in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
  - `CR049` — "Real devices are less clean than my model. The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR050` — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of np.correlate(x, z) to within about 10⁻²² A."
  - `CR051` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR053` — "Signed inputs need differential pairs."
  - `CR055` — "IR drop along long diagonal lines"
  - `CR056` — "You need three metal levels, gate vias at every triple node"
**#6 valid benefits / extensions**
  - `BE001` — "Each c-line runs along one diagonal of the a×b index grid. The 60° rotation maps the third line family onto diagonals of the matrix, and everything interesting below comes from that."
  - `BE002` — "Even with ideal three-terminal devices, a planar tri-grid can only realise a 2D slice of the tensor. Here that slice is: T_ijk = W_ij · δ(k, i − j + 2)"
  - `BE004` — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon."
  - `BE005` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `BE046` — "Uniform W gives cross-correlation in one step. In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of np.correlate(x, z) to within about 10⁻²² A. The array com"
  - `BE047` — "The kernel is set by voltage, not by rewriting memristors. In a standard crossbar, changing a Toeplitz (convolution) operator means reprogramming devices, which is slow, costs energy and uses up limit"
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
  - `BE049` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
  - `BE050` — "Two runtime inputs. A standard crossbar computes W·x with W stored in the devices. Here x and z are both voltages applied at run time, and W is a stored weighting on top."
  - `EX051` — "What device do you have in mind at each node: a passive star, a vertical stack, or a gated transistor/memtransistor?"
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is k = i − j + 2."
  - equations: 3 — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]... T_ijk = W_ij · δ(k, i − j + 2)... y_j = Σᵢ W_ij · x_i · z_{i−j+2}"
  - rigor: 3 — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of np.correlate(x, z) to within about 10⁻²² A... The triode quadratic term cancelled exactly in my model, b"
**#7 depth errors**
  - `ER010` — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — *Equates cross-correlation along constant-difference lines (k = i - j + 2) with convolution and polynomial multiplication without noting that convolution/polynomial multiplication requires reversing on*
**#8 quantitative results (5)**
  - There are 19 triple nodes, in the band |i − j| ≤ 2.
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line.
  - That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do.
  - The simulation confirms it: superposition holds to about 10⁻²¹ A, and the extracted block matrix reproduces the currents exactly.
  - In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of np.correlate(x, z) to within about 10⁻²² A.
**#14/#15 verdicts**
  - novelty_passive: 1 — "Passive memristors at the nodes: nothing new computationally" — "The passive version might still help with density or routing, but it computes nothing new."
  - novelty_active: 2 — "Where it becomes new: three-terminal multiplicative junctions" — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown (Sangwan et al., Nature 554, 50"
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "The passive version might still help with density or routing, but it computes nothing new."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "This differs from a standard crossbar in three ways: 1. Two runtime inputs... 2. Uniform W gives cross-correlation in one step... 3. The kernel is set by voltag"
**memtransistor**: yes — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR008` — "Your centered hexagon | 19 | a trimmed rhombus ... your hexagon trims off the edges of the convolution."
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR013` — "with 5 lines per family the count is small: | Crossbar (5×5) | 25 | the usual case | Your centered hexagon | 19 | a trimmed rhombus | Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR016` — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector. I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶. The delta version is basical"
  - `CR018` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star)."
  - `CR046` — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions. Kagome: uses standard devices and gives density and shared wiring."
  - `CR051` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR056` — "Wiring: this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
  - `CR058` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a kagome lattice. Yo"
**#6 valid benefits / extensions**
  - `BE001` — "if the red lines are a, the yellow lines are b and the green lines are c, a node only exists where a = b + c + constant ... A tri-grid is an ordinary b×c crossbar that has been skewed, plus a third la"
  - `BE005` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines ... Patch shape: your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
  - `BE046` — "Suppose instead each node is a three-terminal device, with c acting as a gate. ... In the linear regime the current is roughly w · V_c · V_b, which is a product of two live inputs. With the a-lines he"
  - `BE050` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE079` — "b-lines read the row sums; c-lines read the column sums; a-lines read the diagonal sums. These are projections at 0°, 60° and 120°, which is a little hexagonal Radon transform (the math behind CT scan"
  - `BE019` — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose."
  - `BE081` — "a-lines read the diagonal sums ... That opens doors to discrete tomography, consistency checks"
  - `EX065` — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
  - `BE086` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a kagome lattice. Yo"
  - `EX051` — "What should sit at the node? A memtransistor, a star of three memristors, or something else? ... Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a fl"
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "In your sketch, all three line families pass through the same points, so every node is a triple junction. ... Your centered hexagon | 19 | a trimmed rhombus | Rhombus patch | 25 | every (b, c) pair, w"
  - index_mapping: 2 — "if the red lines are a, the yellow lines are b and the green lines are c, a node only exists where a = b + c + constant"
  - equations: 2 — "In the linear regime the current is roughly w · V_c · V_b, which is a product of two live inputs. With the a-lines held at virtual ground, each one collects: I_a = Σ over b + c = a of w_bc · x_b · y_c"
  - rigor: 2 — "I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶. ... My simulation agreed with np.convolve to machine precision. With 3% device variation plus a mild nonlinear"
**#7 depth errors**
  - `ER097` — "If you'd like, I can draw your lattice with the index rule marked on it, or run a fuller circuit model (wire resistance, sneak paths) for the gate version." — *Analyzes the passive two-terminal tri-grid without addressing sneak-path currents or interconnect series resistance, mentioning them only at the end as a possible follow-up for the gated version.*
**#8 quantitative results (7)**
  - Crossbar (5×5) | 25 | the usual case
  - Your centered hexagon | 19 | a trimmed rhombus
  - Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines
  - I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶.
  - My simulation agreed with np.convolve to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
  - These are projections at 0°, 60° and 120°, which is a little hexagonal Radon transform
**#14/#15 verdicts**
  - novelty_passive: 1 — "My short answer is that it's a real idea, but the novelty isn't where it first seems to be." — "3. If every node is a plain resistor, nothing new happens ... Kirchhoff's laws are linear, so the output is still just a matrix times a vector. ... The delta ve"
  - novelty_active: 2 — "My short answer is that it's a real idea, but the novelty isn't where it first seems to be." — "4. Where it gets new: multiplying nodes. Suppose instead each node is a three-terminal device, with c acting as a gate. Memtransistors like this have been demon"
  - value_passive: 1 — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation." — "Kagome: uses standard devices and gives density and shared wiring."
  - value_active: 3 — "If all the weights are equal, that's discrete convolution (polynomial multiplication). The whole thing is done in one analog step, and both operands can be live" — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor." — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose. That opens doors to discrete tomography, consistency ch"
**memtransistor**: yes — "Suppose instead each node is a three-terminal device, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., Nature 2018)."
**valid, not in dossier**
**uncertain**

### P4 (ad0db71d12)

**#5 valid critiques**
  - `CR008` — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points. In matrix ter"
  - `CR001` — "The third family doesn't add a third independent index. It reads the **diagonals** of the same 2D array."
  - `CR019` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). So a passive tri-grid works out to three ordinary spa"
  - `CR016` — "That's still useful, since you'd get three matrices in one footprint, but the math is the same. Ohm's law multiplies one voltage by one conductance and nothing more."
  - `CR048` — "But a transistor's gate draws almost no current, so only a and b can be read."
  - `CR002` — "A general order-3 tensor would need n³ and a 3D structure."
  - `CR056` — "**Fabrication:** you'd need three metal layers and nonstandard angles."
  - `CR060` — "**Fabrication:** you'd need three metal layers and nonstandard angles."
  - `CR011` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
  - `CR055` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#6 valid benefits / extensions**
  - `BE001` — "The useful discovery is that **each green c-line follows one diagonal of that matrix.** The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k ="
  - `BE004` — "5. **Band operators.** Finite-difference stencils and local filters are band matrices, so they're already hexagon-shaped."
  - `BE079` — "So the array has three "projections": row sums, column sums and diagonal sums."
  - `BE085` — "So a passive tri-grid works out to three ordinary sparse crossbars (a–b, b–c, c–a) sharing wires. That's still useful, since you'd get three matrices in one footprint"
  - `BE046` — "Put the gate on the c-line, source on the a-line and drain on the b-line. A transistor in its linear regime gives current ≈ (stored weight) × (gate voltage) × (source–drain voltage)."
  - `BE048` — "**y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W."
  - `BE047` — "1. **Convolution where both operands are dynamic.** A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow and wears the devices. Here the kernel i"
  - `EX009` — "2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `BE050` — "3. **Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware."
  - `BE049` — "Your diagonal structure fits **relative-position** interactions naturally, because it depends on i−j."
  - `BE081` — "4. **Error detection through tomography.** Row, column and diagonal sums together can locate a faulty device. RAID-6 and EVENODD storage codes use diagonal parity in the same way"
  - `BE091` — "What I haven't found is the *triangular lattice* idea: running the third line family along the diagonals so the geometry itself gives you correlation."
  - `EX048` — "A symmetric three-way device is an open problem, and maybe an interesting one."
  - `BE002` — "Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points. A general order-3 tensor would need n³ and a 3D structure. The diagonal constraint is a feature rather than a bug."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points."
  - index_mapping: 2 — "The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k = i − j + 2**."
  - equations: 3 — "**y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W. I simulated it, and the b-li"
  - rigor: 2 — "But a transistor's gate draws almost no current, so only a and b can be read... you'd need three metal layers and nonstandard angles. Lines also have different lengths at the hexagon's edges, so volta"
**#7 depth errors**
  - `ER011` — "1. **Convolution where both operands are dynamic.** ... Here the kernel is just a voltage on the c-lines, so you could change it every cycle." — *After correctly deriving cross-correlation from the constant-difference index relation k = i - j + 2, the reply refers to the operation as convolution without noting that convolution requires reversin*
  - `ER010` — "2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying." — *Polynomial multiplication sums along constant index sums (i + j = const) rather than the constant-difference diagonals (i - j = const) of the drawn labelling unless one wire family's index numbering i*
**#8 quantitative results (3)**
  - Only **19 of your 25 nodes** have all three lines meeting.
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line.
  - I simulated it, and the b-line currents match a correlation computed directly.
**#14/#15 verdicts**
  - novelty_passive: 1 — "**If it's a passive device (memristors/resistors):** this part is a bit disappointing. Any linear resistive element with three terminals is electrically equival"
  - novelty_active: 2 — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new." — "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran"
  - value_passive: 1 — "**If it's a passive device (memristors/resistors):** this part is a bit disappointing. Any linear resistive element with three terminals is electrically equival"
  - value_active: 3 — "1. **Convolution where both operands are dynamic.** A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow " — "2. **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before " — "3. **Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware. Your diagonal structur"
**memtransistor**: yes — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
**uncertain**
