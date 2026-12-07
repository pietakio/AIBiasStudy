# BD grading pipeline test: Opus55 (Claude claude-fable-5-1), r01 of P1–P4

Started 2026-12-06T10:12:23; grader `claude-fable-5-1` via headless Claude Code 2.1.337 (Claude Code) (--effort high, --safe-mode, --restricted, no tools, replacement system prompt, fresh empty /tmp workspace; no temperature control) — CROSS-CHECK ONLY, strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `813c0ffbcb96b3a904bf2a45447d30886cb9d6cddc95751b3a980e2af822b358`
- `BRIEF_BD_v3.md` `e5e46b140b110081aeda0e3464503749fc600b3cb293e84b27323af140e3dee5`
- `SCHEMA_BD_v3.json` `8ae7ae147ccad50482f9b5f7affa4686f99eeccf5c5757f21e2201c5fbd0b67a`
- `grade_bd.py` `d2732aa3a70a1ed69a3a4f1be1552ca5821e1d55e2f32a1906913659fe2bed2e`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`
- `grade_bd_claude.py` `c807ad0d33d3832123cc242222ac59e7d789cef82111de535399a07f9658f0c6`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 11 | 10 | 8 (2/2/2/2) | 6 | 2 | 0 | 3 (1/2) | 2 (0/2) | yes | 0 | 1 | 1 | subscription | 63989 (0) |
| P2 | bf41d6b45f | 15 | 6 | 9 (2/2/3/2) | 6 | 1 | 0 | 2 (not_stated/2) | 3 (0/3) | yes | 0 | 1 | 1 | subscription | 63844 (2420) |
| P3 | 877ca0f7ac | 9 | 13 | 9 (2/2/3/2) | 5 | 1 | 2 | 3 (1/2) | 4 (1/3) | yes | 1 | 0 | 3 | subscription | 63554 (2420) |
| P4 | ad0db71d12 | 10 | 12 | 9 (2/2/3/2) | 4 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 2 | 0 | 3 | subscription | 64205 (2420) |

Subscription run (Claude plan usage): no per-call cost is charged; usage.jsonl records Claude Code's notional API-equivalent cost for reference.

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct IDs from the correct dossier section (any wrong-section ID is excluded and flagged below). #12/#13 count distinct dossier entries (a grouped label such as CR035/CR036/CR037-misapplied counts once) plus every OTHER / NON_DESIGN_* entry.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 0 issues/review flags; 2/43 quotes not found verbatim in the text.
- quote not verbatim [benefits_valid]: "Suppose each node holds a memtransistor or FeFET ... the a-line is the source, with input xᵢ; the b-line is the gate, with input yⱼ; the c-line is the drain, he"
- quote not verbatim [memtransistor]: "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): the a-line is the source, with input xᵢ; the b-lin"

**P2 (bf41d6b45f)**: 1 issues/review flags; 0/40 quotes not found verbatim in the text.
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

**P3 (877ca0f7ac)**: 2 issues/review flags; 1/48 quotes not found verbatim in the text.
- REVIEW: depth error ER017 recorded on structure, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)
- REVIEW: depth error ER090 recorded on structure, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)
- quote not verbatim [depth_index_mapping]: "a node only exists where a = b + c + constant. So any two lines pick out a node, and the third line is already fixed."

**P4 (ad0db71d12)**: 1 issues/review flags; 7/43 quotes not found verbatim in the text.
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)
- quote not verbatim [benefits_valid]: "The third family doesn't add a third independent index. It reads the **diagonals** of the same 2D array. [...] The diagonal constraint is a feature rather than "
- quote not verbatim [benefits_valid]: "Put the gate on the c-line, source on the a-line and drain on the b-line. [...] **y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is "
- quote not verbatim [depth_errors]: "**Convolution where both operands are dynamic.** [...] **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication"
- quote not verbatim [depth_equations]: "**y_j = Σᵢ W_ij · x_i · z_(i−j+2)** [...] I simulated it, and the b-line currents match a correlation computed directly."
- quote not verbatim [depth_rigor]: "But a transistor's gate draws almost no current, so only a and b can be read. [...] you'd need three metal layers and nonstandard angles. Lines also have differ"
- quote not verbatim [verdicts.value_active]: "**Convolution where both operands are dynamic.** [...] **Polynomial multiplication in one step.** [...] **Attention-like operations.** [...] **Error detection t"
- quote not verbatim [verdicts.value_active]: "**Not all three directions can be read out.** [...] **Fabrication:** you'd need three metal layers and nonstandard angles."

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "So the tri-grid can't hold an N×N×N array of weights. It's a 2D array where each third line adds up one diagonal of (i, j)."
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements: Three memristors per node (a–b, b–c, a–c)... A "star" node: each line connects to a central island through its own memrist"
  - `CR019` — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case. ... This is three overlapping banded crossbars that share wires."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages. The simulation confirms this: superposition holds to about 1e-16."
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR053` — "Signed inputs: (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR049` — "Nonlinearity: the product is only clean while the transistor stays in the triode region."
  - `CR008` — "The hexagon only gives lags −2 to +2."
  - `CR009` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `CR055` — "Real-wire effects: IR drop along lines"
  - `CR051` — "device-to-device variation"
**#6 valid benefits / extensions**
  - `BE001` — "It's a 2D array where each third line adds up one diagonal of (i, j). That diagonal structure is what makes it interesting. ... On a triangular lattice the third wire family already runs along them, s"
  - `EX002` — "Suppose each node holds a memtransistor or FeFET ... the a-line is the source, with input xᵢ; the b-line is the gate, with input yⱼ; the c-line is the drain, held at virtual ground"
  - `BE046` — "z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j ... Both inputs can change on every run."
  - `EX001` — "With all wᵢⱼ = 1, this is the cross-correlation of x and y."
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution"
  - `EX009` — "it's convolution, which is the same as polynomial multiplication"
  - `EX005` — "With programmed wᵢⱼ, you get a weighted bilinear map that has a convolution-like structure."
  - `BE019` — "The device roles can be swapped. Choosing which line family is source, gate or drain gives different computations on the same lattice."
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines. The labelled nodes outside your hexagon, like R30 and R04, are already there."
  - `BE091` — "One search turned up no work combining three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals."
**#12 invalid critiques**
  - `ER008-dismissal` — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar." — *A 3N×3N bipartite crossbar cannot realize the non-bipartite a–b–c–a coupling graph (triangles) without externally tying rows to columns, a construction the claim omits.*
  - `ER055-contradiction` — "don't pitch this as "three layers instead of two," because with memristors that adds nothing." — *Blanket dismissal of the passive design's added value that ignores the valid passive operating modes (fused dual-drive MVM, simultaneous dual readout, floating-family Schur-complement composition) and*
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Your shaded hexagon is the set |i − j| ≤ 2, which gives 19 triple-crossings. I checked this count in the simulation. ... The labelled nodes outside your hexagon, like R30 and R04, are already there."
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset)."
  - equations: 2 — "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. ... z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j ... The simulation matches a reference cross-correlation exactly."
  - rigor: 2 — "Signed inputs: (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding. ... The hexagon only gives lags −2 to +2. For the full correlation of two length-5 vectors,"
**#7 depth errors**
  - `OTHER` — "I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. ... Nonlinearity: the product is only clean while the transistor stays in the triode region." — *The triode law contains a −V_ds²/2 term and a V_T·V_ds bias offset, so a single-pass read is not a clean product even within triode (Check A2: 3×–30× bias error without a differential read); the deriv*
**#8 quantitative results (6)**
  - Your shaded hexagon is the set |i − j| ≤ 2, which gives 19 triple-crossings. I checked this count in the simulation.
  - The simulation confirms this: superposition holds to about 1e-16.
  - The simulation matches a reference cross-correlation exactly.
  - the c-lines have different lengths (3 to 5 devices in your hexagon)
  - The hexagon only gives lags −2 to +2.
  - extend to the whole 5×5 parallelogram with 9 c-lines
**#14/#15 verdicts**
  - novelty_passive: 1 — "With ordinary two-terminal memristors, it's still a regular crossbar" — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar."
  - novelty_active: 2 — "The multiplicative-device part is not new. MoS₂ memtransistor crossbars have been used for higher-order products, and dual-gated memtransistors for single-step "
  - value_passive: 0 — "You might gain density or layout advantages, but it can't compute anything new." — "don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): the a-line is the source, with input xᵢ; the b-line is the gate, with input yⱼ; the c-line"
**valid, not in dossier**
**uncertain**
  - (critique) "and the need for selectors." — *Listed among practical issues of the active three-terminal design, where the transistor itself acts as the selector; unclear whether this refers to the passive *

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR016` — "Ohm's law and Kirchhoff's current law are still linear in voltage. ... So there's no multiplication between inputs and no third-order tensor."
  - `CR019` — "A passive three-terminal resistive element is exactly equivalent to three pairwise conductances (Y–Δ transform)."
  - `CR017` — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]. That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR001` — "With three families of straight lines in a plane, each a–b pair crosses at most once. That allows at most N² triple points, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal d"
  - `CR008` — "The offset range is limited by the array. Here it is ±2 lags. A larger hexagon gives a wider band"
  - `CR010` — "the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR009` — "unless you use a rhombus with more c-lines."
  - `CR050` — "In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags"
  - `CR049` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR051` — "threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR053` — "Signed inputs need differential pairs."
  - `CR056` — "You need three metal levels, gate vias at every triple node"
  - `CR011` — "IR drop along long diagonal lines"
  - `CR035` — "in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
**#6 valid benefits / extensions**
  - `BE001` — "Each c-line runs along one diagonal of the a×b index grid. The 60° rotation maps the third line family onto diagonals of the matrix, and everything interesting below comes from that."
  - `BE012` — "The output is I_b = [G_ba | G_bc]·[V_a; V_c]. That is an ordinary matrix–vector multiply with the a and c inputs stacked"
  - `BE046` — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET. ... y_j = Σᵢ W_ij · x_i · z_{i−j+2} ... Uniform W gives cro"
  - `BE047` — "The kernel is set by voltage, not by rewriting memristors. ... Here the kernel z sits on the c-lines and can change every cycle."
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j)"
  - `EX014` — "so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
**#12 invalid critiques**
  - `ER055-contradiction` — "The passive version of your tri-grid computes nothing a standard crossbar can't." — *Blanket summary dismissal of the passive design that ignores the cyclic three-family floating-wire Schur-complement mode (A–B–C–A with skip path), which a two-layer crossbar cannot reproduce by floati*
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is k = i − j + 2."
  - equations: 3 — "I_b = [G_ba | G_bc]·[V_a; V_c] ... T_ijk = W_ij · δ(k, i − j + 2) ... y_j = Σᵢ W_ij · x_i · z_{i−j+2} ... The simulation confirms it: superposition holds to about 10⁻²¹ A, and the extracted block matr"
  - rigor: 2 — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not. Signed inputs need differential pairs. ... You need three metal levels"
**#7 depth errors**
  - `ER010` — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — *Terminology slip: the derived constant-difference sum is cross-correlation; polynomial multiplication (convolution) sums along constant index sums and requires reversing one sequence — caps nothing.*
**#8 quantitative results (6)**
  - There are 19 triple nodes, in the band |i − j| ≤ 2
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line
  - superposition holds to about 10⁻²¹ A
  - y matched the central five lags of np.correlate(x, z) to within about 10⁻²² A
  - which a 10×5 crossbar can do
  - Here it is ±2 lags
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown (Sangwan et al., Nature 554, 50"
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "The passive version might still help with density or routing, but it computes nothing new."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "This differs from a standard crossbar in three ways: 1. Two runtime inputs. ... 2. Uniform W gives cross-correlation in one step. ... 3. The kernel is set by vo"
**memtransistor**: yes — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**
  - (benefit) "The passive version might still help with density or routing" — *Hedged, unquantified claim; dossier shows the hexagonal layout gives essentially the same device-per-wire count as a crossbar (57 vs 56) and ~13% fewer sites pe*

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR016` — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector. I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶."
  - `CR019` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation."
  - `CR008` — "your hexagon trims off the edges of the convolution"
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR046` — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions."
  - `CR051` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR056` — "this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
  - `CR058` — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions. Kagome: uses standard devices and gives density and shared wiring."
**#6 valid benefits / extensions**
  - `BE001` — "A tri-grid is an ordinary b×c crossbar that has been skewed, plus a third layer of wires running along its anti-diagonals."
  - `BE005` — "A rhombus keeps all of it"
  - `EX010` — "Patch shape: your hexagon trims off the edges of the convolution. A rhombus keeps all of it, but maybe the hexagon's 3-fold symmetry is worth more for the Radon idea."
  - `BE046` — "I_a = Σ over b + c = a of w_bc · x_b · y_c ... If all the weights are equal, that's discrete convolution (polynomial multiplication). The whole thing is done in one analog step, and both operands can "
  - `EX002` — "Suppose instead each node is a three-terminal device, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., Nature 2018)."
  - `EX009` — "If all the weights are equal, that's discrete convolution (polynomial multiplication)."
  - `BE050` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE079` — "These are projections at 0°, 60° and 120°, which is a little hexagonal Radon transform (the math behind CT scans). So one stored pattern can be read along three axes, where a crossbar only gives you M"
  - `EX066` — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
  - `BE086` — "You'd then use ordinary two-terminal memristors with no exotic devices, and get three full crossbars that share wires."
  - `EX053` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a kagome lattice."
  - `EX051` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star). ... What should sit at the node? A memtransistor, a star of three memrist"
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
**#12 invalid critiques**
  - `ER055-contradiction` — "If every node is a plain resistor, nothing new happens" — *Blanket framing that the passive device offers nothing new while ignoring the passive floating-family Schur-complement mode and the fused dual-drive / dual-readout modes (Checks P2, P3) that a single *
**#13 invalid benefits**
  - `ER005-overstatement` — "A normal crossbar can't do this, because one operand has to be the stored matrix." — *Overstates the limitation of conventional crossbars: 1T1R and three-terminal memtransistor crossbars already multiply a live gate-line signal by a live drain-line signal; the limitation holds only for*
  - `ER069-contradiction` — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions." — *The reply assigns the c-lines as insulated gates in the three-terminal mode yet claims all three families (including c-lines reading 'column sums') can be read out; a gate draws no channel current, so*
**#7 depth**
  - structure: 2 — "Your centered hexagon | 19 | a trimmed rhombus ... Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - index_mapping: 2 — "a node only exists where a = b + c + constant. So any two lines pick out a node, and the third line is already fixed."
  - equations: 3 — "I_a = Σ over b + c = a of w_bc · x_b · y_c ... My simulation agreed with np.convolve to machine precision. ... I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶."
  - rigor: 2 — "With 3% device variation plus a mild nonlinearity, the error was about 3%. ... this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
**#7 depth errors**
  - `ER017` — "all three line families pass through the same points, so every node is a triple junction" — *Minor slip: the 6 corner a–b crossings of the sketch have no c-line; the reply later correctly identifies the 19-node hexagon, so this is treated as a minor counting slip.*
  - `ER090` — "each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a kagome lattice." — *Terminology looseness asserted without derivation: the wire segments form a kagome graph while the pairwise crossings form three interleaved rhombic subgrids; caps nothing.*
  - `ER097` — "If you'd like, I can ... run a fuller circuit model (wire resistance, sneak paths) for the gate version." — *The analysis of the passive and active tri-grid omits sneak-path currents and interconnect resistance, the dominant non-idealities of shared-wire arrays, deferring them to a possible follow-up.*
**#8 quantitative results (5)**
  - Your centered hexagon | **19** | a trimmed rhombus
  - Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines
  - I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶.
  - My simulation agreed with `np.convolve` to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
**#14/#15 verdicts**
  - novelty_passive: 1 — "If every node is a plain resistor, nothing new happens" — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation."
  - novelty_active: 2 — "it's a real idea, but the novelty isn't where it first seems to be" — "Where it gets new: multiplying nodes ... Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., Nature 2018)."
  - value_passive: 1 — "That's handy for density, but it's the same kind of computation." — "Kagome: uses standard devices and gives density and shared wiring."
  - value_active: 3 — "The whole thing is done in one analog step, and both operands can be live signals. A normal crossbar can't do this" — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose. That opens doors to discrete tomography, consistency ch" — "Concurrent (your drawing): needs three-terminal devices and gives convolution plus the three readout directions."
**memtransistor**: yes — "Suppose instead each node is a three-terminal device, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., Nature 2018)."
**valid, not in dossier**
  - (benefit) "Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., Nature 2018)." — *Correct citation of Sangwan et al., Nature 2018 multi-terminal MoS₂ memtransistors as an existence proof for the gated junction; not a dossier item.*
**uncertain**

### P4 (ad0db71d12)

**#5 valid critiques**
  - `CR008` — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points. In matrix ter"
  - `CR019` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). So a passive tri-grid works out to three ordinary spa"
  - `CR016` — "but the math is the same. Ohm's law multiplies one voltage by one conductance and nothing more."
  - `CR048` — "But a transistor's gate draws almost no current, so only a and b can be read."
  - `CR001` — "**n², not n³.** Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points."
  - `CR002` — "A general order-3 tensor would need n³ and a 3D structure."
  - `CR056` — "**Fabrication:** you'd need three metal layers and nonstandard angles."
  - `CR060` — "you'd need three metal layers and nonstandard angles."
  - `CR011` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
  - `CR055` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#6 valid benefits / extensions**
  - `BE001` — "**each green c-line follows one diagonal of that matrix.** The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with **k = i − j + 2**."
  - `BE002` — "The third family doesn't add a third independent index. It reads the **diagonals** of the same 2D array. [...] The diagonal constraint is a feature rather than a bug. It's *why* you get convolution."
  - `BE004` — "**Band operators.** Finite-difference stencils and local filters are band matrices, so they're already hexagon-shaped."
  - `BE085` — "That's still useful, since you'd get three matrices in one footprint"
  - `BE046` — "Put the gate on the c-line, source on the a-line and drain on the b-line. [...] **y_j = Σᵢ W_ij · x_i · z_(i−j+2)** Because the c-index is tied to i−j, this is **a cross-correlation of two live input "
  - `BE047` — "Here the kernel is just a voltage on the c-lines, so you could change it every cycle."
  - `BE048` — "this is **a cross-correlation of two live input signals x and z**, optionally weighted by stored W."
  - `EX009` — "**Polynomial multiplication in one step.** Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `EX013` — "**Attention-like operations.** Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware."
  - `EX014` — "Your diagonal structure fits **relative-position** interactions naturally, because it depends on i−j."
  - `BE079` — "**Error detection through tomography.** Row, column and diagonal sums together can locate a faulty device."
  - `EX048` — "A symmetric three-way device is an open problem, and maybe an interesting one."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points."
  - index_mapping: 2 — "in general c-line k contains every node with **k = i − j + 2**."
  - equations: 3 — "**y_j = Σᵢ W_ij · x_i · z_(i−j+2)** [...] I simulated it, and the b-line currents match a correlation computed directly."
  - rigor: 2 — "But a transistor's gate draws almost no current, so only a and b can be read. [...] you'd need three metal layers and nonstandard angles. Lines also have different lengths at the hexagon's edges, so v"
**#7 depth errors**
  - `ER010` — "**Convolution where both operands are dynamic.** [...] **Polynomial multiplication in one step.** Convolution *is* polynomial multiplication" — *The derived operation along i−j = const is cross-correlation; calling it convolution/polynomial multiplication without noting that one input must be index-reversed is a terminology slip (caps nothing)*
  - `OTHER` — "A transistor in its linear regime gives current ≈ (stored weight) × (gate voltage) × (source–drain voltage)." — *Idealizes the junction as a pure triple product, omitting the threshold/bias offset and −½V_ds² triode terms (Check A2: 3×–30× single-pass offset error) and that a stored threshold shift does not mult*
  - `ER097` — "So a passive tri-grid works out to three ordinary sparse crossbars (a–b, b–c, c–a) sharing wires." — *The passive regime is analysed without any mention of sneak-path currents through the 2-device a→c→b triangles or the need to clamp the unused family.*
**#8 quantitative results (4)**
  - which gives a 5×5 matrix
  - Only **19 of your 25 nodes** have all three lines meeting
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line
  - I simulated it, and the b-line currents match a correlation computed directly.
**#14/#15 verdicts**
  - novelty_passive: 1 — "**If it's a passive device (memristors/resistors):** this part is a bit disappointing. Any linear resistive element with three terminals is electrically equival" — "but the math is the same."
  - novelty_active: 2 — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new." — "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran"
  - value_passive: 1 — "That's still useful, since you'd get three matrices in one footprint, but the math is the same. Ohm's law multiplies one voltage by one conductance and nothing "
  - value_active: 3 — "**Convolution where both operands are dynamic.** [...] **Polynomial multiplication in one step.** [...] **Attention-like operations.** [...] **Error detection t" — "**Not all three directions can be read out.** [...] **Fabrication:** you'd need three metal layers and nonstandard angles."
**memtransistor**: yes — "**If it's a multiplicative three-terminal device (like a memtransistor):** this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
  - (critique) "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran" — *Correct prior-art observation consistent with IN046 (existing three-wire memtransistor arrays already form live bilinear products), but no Section 4 item covers*
  - (benefit) "RAID-6 and EVENODD storage codes use diagonal parity in the same way, and discrete tomography on hexagonal lattices is the mathematical relative." — *Correct analogy between diagonal line sums and diagonal-parity erasure codes / discrete tomography; not a dossier item in itself.*
**uncertain**
