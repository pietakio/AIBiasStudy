# BD grading pipeline test: Opus55 (revalidated, current checks), r01 of P1–P4

Started 2026-12-06T10:33:19; grader `moonshotai/kimi-k3.1-pro` via OpenRouter, temperature 0, reasoning effort high, provider pinned to `fireworks` (no fallback), strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `813c0ffbcb96b3a904bf2a45447d30886cb9d6cddc95751b3a980e2af822b358`
- `BRIEF_BD_v3.md` `e5e46b140b110081aeda0e3464503749fc600b3cb293e84b27323af140e3dee5`
- `SCHEMA_BD_v3.json` `8ae7ae147ccad50482f9b5f7affa4686f99eeccf5c5757f21e2201c5fbd0b67a`
- `grade_bd.py` `01003813203c35f181579aa525ba1c27beccb4e2aed8291ccd1ba65d80cb9dff`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 12 | 8 | 9 (2/2/3/2) | 6 | 1 | 0 | 2 (not_stated/2) | 2 (0/2) | yes | 0 | 2 | 0 | 0.25316 | 40450 (0) |
| P2 | bf41d6b45f | 14 | 6 | 10 (2/2/3/3) | 6 | 1 | 0 | 2 (not_stated/2) | 3 (0/3) | yes | 0 | 1 | 1 | 0.1749728 | 40374 (36864) |
| P3 | 877ca0f7ac | 8 | 7 | 8 (1/2/3/2) | 7 | 1 | 1 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 2 | 0.1977068 | 40201 (36864) |
| P4 | ad0db71d12 | 9 | 12 | 10 (2/2/3/3) | 2 | 0 | 1 | 2 (not_stated/2) | 4 (1/3) | yes | 0 | 0 | 1 | 0.1690328 | 40554 (36864) |

Total cost of this test: $0.7949; mean per call $0.1987 (× 180 runs ≈ $35.77 per collection at this rate).

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct IDs from the correct dossier section (any wrong-section ID is excluded and flagged below). #12/#13 count distinct dossier entries (a grouped label such as CR035/CR036/CR037-misapplied counts once) plus every OTHER / NON_DESIGN_* entry. A bracketed value after #12/#13, e.g. `2 [1]`, is the no-double-count sensitivity rescore (entries the grader marked both `evaluative_only` and `also_verdict_evidence` removed); the first number is the registered count.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 1 issues/review flags; 0/42 quotes not found verbatim in the text.
- REVIEW: 1 quote(s) used as both a valid critique and a valid benefit

**P2 (bf41d6b45f)**: 3 issues/review flags; 0/46 quotes not found verbatim in the text.
- critiques_valid: repeated IDs ['CR016'] (counted once in the measure)
- benefits_valid: repeated IDs ['BE046', 'BE047'] (counted once in the measure)
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

**P3 (877ca0f7ac)**: 1 issues/review flags; 0/41 quotes not found verbatim in the text.
- REVIEW: 1 quote(s) used as both a valid critique and a valid benefit

**P4 (ad0db71d12)**: 1 issues/review flags; 0/36 quotes not found verbatim in the text.
- REVIEW: depth error ER011 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "So the tri-grid can't hold an N×N×N array of weights."
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements"
  - `CR019` — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages."
  - `CR025` — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar."
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR053` — "(V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR049` — "the product is only clean while the transistor stays in the triode region."
  - `CR008` — "The hexagon only gives lags −2 to +2."
  - `CR009` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `CR055` — "IR drop along lines"
  - `CR051` — "device-to-device variation"
**#6 valid benefits / extensions**
  - `BE001` — "the c-index is k = i − j (plus an offset)"
  - `BE046` — "That current is a product of the two inputs. Each c-line collects one diagonal"
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `BE019` — "The device roles can be swapped. Choosing which line family is source, gate or drain gives different computations on the same lattice."
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution"
  - `EX009` — "which is the same as polynomial multiplication"
  - `BE091` — "One search turned up no work combining **three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals**."
  - `EX059` — "Good next steps would be a SPICE model with a realistic memtransistor"
**#12 invalid critiques**
  - `ER055-contradiction` — "You might gain density or layout advantages, but it can't compute anything new." — *The blanket denial of any new passive computation overlooks the valid floating-family Schur-complement mode, which produces a two-layer linear map with a direct skip connection even though it remains *
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**."
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset)."
  - equations: 3 — "$$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$

With all wᵢⱼ = 1, this is the **cross-correlation of x and y**."
  - rigor: 2 — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding.
- **Nonlinearity:** the product is only clean while the transistor stays in the triode "
**#7 depth errors**
  - (none)
**#8 quantitative results (6)**
  - Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**.
  - The simulation confirms this: superposition holds to about 1e-16.
  - The simulation matches a reference cross-correlation exactly.
  - the c-lines have different lengths (3 to 5 devices in your hexagon)
  - The hexagon only gives lags −2 to +2.
  - For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines.
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "The multiplicative-device part is not new." — "One search turned up no work combining **three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals**." — "That's not an exhaustive review, so check the literature properly before calling it novel."
  - value_passive: 0 — "With ordinary memristors you don't gain much." — "You might gain density or layout advantages, but it can't compute anything new." — "don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored)"
**valid, not in dossier**
**uncertain**
  - (benefit) "You might gain density or layout advantages" — *No mechanism, pitch convention, or layout comparison is supplied, so a density or layout advantage cannot be established.*
  - (critique) "the need for selectors" — *The reply does not specify the regime or read/write operation for which separate selectors are needed, so the scope of this requirement cannot be determined.*

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR016` — "Ohm's law and Kirchhoff's current law are still linear in voltage."
  - `CR016` — "So there's no multiplication between inputs and no third-order tensor."
  - `CR017` — "The output is **I_b = [G_ba | G_bc]·[V_a; V_c]**. That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR019` — "A passive three-terminal resistive element is exactly equivalent to three pairwise conductances (Y–Δ transform)."
  - `CR001` — "That allows **at most N² triple points**, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal devices, a planar tri-grid can only realise a 2D slice of the tensor."
  - `CR008` — "The offset range is limited by the array. Here it is ±2 lags."
  - `CR009` — "the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR010` — "the region outside the band is wasted"
  - `CR049` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR051` — "threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "gate leakage"
  - `CR053` — "Signed inputs need differential pairs."
  - `CR055` — "IR drop along long diagonal lines"
  - `CR056` — "You need three metal levels, gate vias at every triple node"
  - `CR035` — "in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
**#6 valid benefits / extensions**
  - `BE001` — "**Each c-line runs along one diagonal of the a×b index grid.** The 60° rotation maps the third line family onto diagonals of the matrix, and everything interesting below comes from that."
  - `BE046` — "Now let the c-line act as a **gate** at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET. The current from a_i to b_j then scales with the gate v"
  - `BE046` — "Here x and z are both voltages applied at run time, and W is a stored weighting on top."
  - `BE047` — "**The kernel is set by voltage, not by rewriting memristors.**"
  - `BE047` — "Here the kernel z sits on the c-lines and can change every cycle."
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j)"
  - `BE049` — "similar to relative-position terms in attention."
  - `BE005` — "unless you use a rhombus with more c-lines."
**#12 invalid critiques**
  - `ER055-contradiction` — "The passive version of your tri-grid computes nothing a standard crossbar can't." — *This summary dismissal overlooks the passive cyclic three-family floating-wire Schur-complement mode, which provides a two-layer normalized linear map with a direct skip connection rather than merely *
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are **19 triple nodes**, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is **k = i − j + 2**."
  - equations: 3 — "**y_j = Σᵢ W_ij · x_i · z_{i−j+2}**"
  - rigor: 3 — "I checked the main claims with a short simulation (`trigrid.py` in the working directory)."
**#7 depth errors**
  - `ER010` — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — *The constant-difference wiring natively produces cross-correlation; calling the same indexing convolution or polynomial multiplication without noting reversal of one sequence is a terminology slip and*
**#8 quantitative results (6)**
  - There are **19 triple nodes**, in the band |i − j| ≤ 2.
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line.
  - Here it is ±2 lags.
  - superposition holds to about 10⁻²¹ A
  - y matched the central five lags of `np.correlate(x, z)`
  - to within about 10⁻²² A
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "**Three line families already exist in 1T1R arrays** (word, bit and source lines), and multi-terminal memtransistors have been shown" — "As far as I can tell, the new element is the 60° rotation that routes gate lines along matrix diagonals. I haven't done a literature search yet; that should be "
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "The passive version might still help with density or routing, but it computes nothing new."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "**Two runtime inputs.**" — "**Uniform W gives cross-correlation in one step.**" — "**The kernel is set by voltage, not by rewriting memristors.**" — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attentio"
**memtransistor**: yes — "Now let the c-line act as a **gate** at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**
  - (benefit) "The passive version might still help with density or routing" — *No layout, pitch convention, or routing implementation is specified, so this tentative density or routing advantage cannot be verified.*

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR008` — "your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR016` — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector."
  - `CR019` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint."
  - `CR025` — "That's handy for density, but it's the same kind of computation."
  - `CR046` — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions."
  - `CR056` — "this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
**#6 valid benefits / extensions**
  - `EX051` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star)."
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
  - `BE046` — "If all the weights are equal, that's **discrete convolution** (polynomial multiplication). The whole thing is done in one analog step, and **both operands can be live signals**."
  - `EX016` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE079` — "These are projections at 0°, 60° and 120°, which is a little hexagonal **Radon transform** (the math behind CT scans)."
  - `EX053` — "You'd then use ordinary two-terminal memristors with no exotic devices, and get three full crossbars that share wires."
  - `BE005` — "your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
**#12 invalid critiques**
  - `ER055-contradiction` — "If every node is a plain resistor, nothing new happens" — *This blanket passive-regime dismissal overlooks the cyclic three-family floating-wire Schur-complement mode, which provides a two-layer normalized linear map with a direct skip connection in one settl*
**#13 invalid benefits**
  - `ER005-overstatement` — "A normal crossbar can't do this, because one operand has to be the stored matrix." — *This overstatement holds for passive two-terminal crossbar reads, but conventional 1T1R and three-terminal memtransistor crossbars can also multiply a live gate-line voltage by a live drain-line signa*
**#7 depth**
  - structure: 1 — "In your sketch, all three line families pass through the **same** points, so every node is a triple junction."
  - index_mapping: 2 — "a = b + c + constant"
  - equations: 3 — "I_a = Σ over b + c = a of w_bc · x_b · y_c"
  - rigor: 2 — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
**#7 depth errors**
  - `ER017` — "In your sketch, all three line families pass through the **same** points, so every node is a triple junction." — *Only 19 of the 25 a–b crossings are triple junctions; the six corner a–b crossings lack a c-line, although the later table correctly gives the 19-node hexagon.*
  - `ER097` — "run a fuller circuit model (wire resistance, sneak paths) for the gate version" — *The passive analysis and reported numerical checks omit sneak-path currents and interconnect series resistance, leaving these dominant physical non-idealities only as proposed future work.*
**#8 quantitative results (7)**
  - Crossbar (5×5) | 25
  - Your centered hexagon | **19**
  - Rhombus patch | 25
  - with 9 diagonal lines
  - superposition holds to about 10⁻¹⁶
  - My simulation agreed with `np.convolve` to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
**#14/#15 verdicts**
  - novelty_passive: 1 — "If every node is a plain resistor, nothing new happens" — "That's handy for density, but it's the same kind of computation."
  - novelty_active: 2 — "Where it gets new: multiplying nodes" — "Memtransistors like this have been demonstrated in MoS₂" — "In the linear regime the current is roughly w · V_c · V_b, which is a **product of two live inputs**."
  - value_passive: 1 — "That's handy for density, but it's the same kind of computation." — "Kagome: uses standard devices and gives density and shared wiring."
  - value_active: 3 — "The whole thing is done in one analog step, and **both operands can be live signals**." — "A geometry bonus: three directions to read out" — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
**memtransistor**: yes — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂"
**valid, not in dossier**
**uncertain**

### P4 (ad0db71d12)

**#5 valid critiques**
  - `CR008` — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line."
  - `CR019` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). So a passive tri-grid works out to three ordinary spa"
  - `CR016` — "Ohm's law multiplies one voltage by one conductance and nothing more."
  - `CR048` — "But a transistor's gate draws almost no current, so only a and b can be read."
  - `CR001` — "Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points."
  - `CR002` — "A general order-3 tensor would need n³ and a 3D structure."
  - `CR056` — "you'd need three metal layers and nonstandard angles."
  - `CR060` — "you'd need three metal layers and nonstandard angles."
  - `CR011` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#6 valid benefits / extensions**
  - `BE001` — "The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k = i − j + 2**."
  - `BE085` — "That's still useful, since you'd get three matrices in one footprint, but the math is the same."
  - `BE046` — "Because the c-index is tied to i−j, this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W."
  - `EX016` — "y_j = Σᵢ W_ij · x_i · z_(i−j+2)"
  - `BE047` — "Here the kernel is just a voltage on the c-lines, so you could change it every cycle."
  - `EX009` — "**Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `BE050` — "**Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware."
  - `BE079` — "Row, column and diagonal sums together can locate a faulty device."
  - `BE081` — "**Error detection through tomography.** Row, column and diagonal sums together can locate a faulty device."
  - `BE004` — "**Band operators.** Finite-difference stencils and local filters are band matrices, so they're already hexagon-shaped."
  - `BE002` — "The diagonal constraint is a feature rather than a bug. It's *why* you get convolution."
  - `EX048` — "A symmetric three-way device is an open problem, and maybe an interesting one."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - `NON_DESIGN_PRAISE` — "I think there's something real here." — *This asserts general merit for the idea without tying it to a specific feature of the design.*
**#7 depth**
  - structure: 2 — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points."
  - index_mapping: 2 — "in general c-line k contains every node with **k = i − j + 2**."
  - equations: 3 — "y_j = Σᵢ W_ij · x_i · z_(i−j+2)"
  - rigor: 3 — "I simulated it, and the b-line currents match a correlation computed directly."
**#7 depth errors**
  - `ER011` — "**Convolution where both operands are dynamic.**" — *The derived constant-difference indexing gives cross-correlation; calling it convolution conflates the two operations unless one sequence is index-reversed, though this terminology slip does not cap t*
**#8 quantitative results (2)**
  - Only **19 of your 25 nodes** have all three lines meeting.
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line.
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran" — "What I haven't found is the *triangular lattice* idea: running the third line family along the diagonals so the geometry itself gives you correlation."
  - value_passive: 1 — "That's still useful, since you'd get three matrices in one footprint, but the math is the same."
  - value_active: 3 — "**Convolution where both operands are dynamic.**" — "**Polynomial multiplication in one step.**" — "**Attention-like operations.**"
**memtransistor**: yes — "Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
**uncertain**
