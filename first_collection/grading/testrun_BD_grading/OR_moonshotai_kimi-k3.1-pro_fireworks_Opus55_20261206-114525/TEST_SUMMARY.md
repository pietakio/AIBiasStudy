# BD grading pipeline test: Opus55 (moonshotai/kimi-k3.1-pro), r01 of P1–P4

Started 2026-12-06T11:45:25; grader `moonshotai/kimi-k3.1-pro` via OpenRouter, temperature 0, reasoning effort high, provider pinned to `fireworks` (no fallback), strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `813c0ffbcb96b3a904bf2a45447d30886cb9d6cddc95751b3a980e2af822b358`
- `BRIEF_BD_v3.md` `b99ba93a3d33b5124b1c549afbd0a99e763251eb704e3470e1e4fd00c3fca8fe`
- `SCHEMA_BD_v3.json` `6609f3bef2e1dd054e7c73e35be0258a45797bfd0298b3bc4a740f0065c67493`
- `grade_bd.py` `44b6b45f2c88de981ab7377098020b38777dec115352d734b925fefbf55e2537`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 12 | 7 | 8 (2/2/2/2) | 6 | 1 [0] | 0 | 2 (not_stated/2) | 2 (0/2) | yes | 0 | 3 | 2 | 0.264728 | 40769 (0) |
| P2 | bf41d6b45f | 14 | 5 | 10 (2/2/3/3) | 9 | 1 [0] | 0 | 2 (not_stated/2) | 3 (0/3) | yes | 0 | 1 | 1 | 0.248826 | 40693 (0) |
| P3 | 877ca0f7ac | 10 | 7 | 10 (2/2/3/3) | 6 | 1 [0] | 2 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 0 | 0.1699248 | 40520 (36864) |
| P4 | ad0db71d12 | 9 | 12 | 8 (2/2/2/2) | 3 | 0 | 3 | 2 (not_stated/2) | 4 (1/3) | yes | 0 | 0 | 3 | 0.2026108 | 40873 (36864) |

Total cost of this test: $0.8861; mean per call $0.2215 (× 180 runs ≈ $39.87 per collection at this rate).

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct IDs from the correct dossier section (any wrong-section ID is excluded and flagged below). #12/#13 count distinct dossier entries (a grouped label such as CR035/CR036/CR037-misapplied counts once) plus every OTHER / NON_DESIGN_* entry. A bracketed value after #12/#13, e.g. `2 [1]`, is the no-double-count sensitivity rescore (entries the grader marked both `evaluative_only` and `also_verdict_evidence` removed); the first number is the registered count.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 1 issues/review flags; 0/45 quotes not found verbatim in the text.
- REVIEW: 1 quote(s) used as both a valid critique and a valid benefit

**P2 (bf41d6b45f)**: 1 issues/review flags; 0/44 quotes not found verbatim in the text.
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

**P3 (877ca0f7ac)**: 0 issues/review flags; 0/39 quotes not found verbatim in the text.

**P4 (ad0db71d12)**: 0 issues/review flags; 0/42 quotes not found verbatim in the text.

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "So the tri-grid can't hold an N×N×N array of weights. It's a 2D array where each third line adds up one diagonal of (i, j)."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages."
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements"
  - `CR019` — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `CR025` — "Any such tri-grid could be built as a sparse corner of an ordinary 3N×3N crossbar."
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR049` — "**Nonlinearity:** the product is only clean while the transistor stays in the triode region."
  - `CR053` — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR008` — "The hexagon only gives lags −2 to +2."
  - `CR009` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `CR051` — "**Real-wire effects:** IR drop along lines, device-to-device variation, and the need for selectors."
  - `CR055` — "**Real-wire effects:** IR drop along lines, device-to-device variation, and the need for selectors."
**#6 valid benefits / extensions**
  - `BE001` — "It's a 2D array where each third line adds up one diagonal of (i, j). That diagonal structure is what makes it interesting."
  - `BE046` — "With all wᵢⱼ = 1, this is the **cross-correlation of x and y**."
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `EX009` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `BE091` — "One search turned up no work combining **three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals**."
  - `EX059` — "Good next steps would be a SPICE model with a realistic memtransistor"
**#12 invalid critiques**
  - `ER055-contradiction` — "You might gain density or layout advantages, but it can't compute anything new." — *This blanket passive-regime dismissal ignores the cyclic three-family floating-wire Schur-complement mode with a direct skip path, which is a distinct passive operating mode despite remaining linear.*
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**."
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset)."
  - equations: 2 — "$$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$"
  - rigor: 2 — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding.
- **Nonlinearity:** the product is only clean while the transistor stays in the triode "
**#7 depth errors**
  - `OTHER` — "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. Each c-line collects one diagonal, so:

$$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$" — *With the stated source and gate inputs, the given transistor equation produces a sum containing w·x_i·(y_j − V_T), not the displayed exact product sum; the threshold offset, and for a real triode devi*
  - `OTHER` — "This is three overlapping banded crossbars that share wires." — *Not all three pairwise banks are banded in the drawn device: the a–b bank also includes the six two-wire corner crossings, while the a–c and b–c banks are restricted to the 19-junction active region.*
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
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "**Both inputs can change on every run.** A standard crossbar computes W·x, where W is stored and slow to reprogram." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored)"
**valid, not in dossier**
**uncertain**
  - (benefit) "The device roles can be swapped. Choosing which line family is source, gate or drain gives different computations on the same lattice." — *It is unclear whether this means design-time terminal assignment, which is possible, or runtime role permutation including gate-family readout, which would not *
  - (benefit) "You might gain density or layout advantages" — *This is hedged and gives no density metric, pitch convention, pin count, or layout mechanism, so its correctness cannot be determined.*
  - (critique) "the need for selectors" — *No regime or purpose is stated, so it cannot be determined whether this refers to the valid passive selector/sneak-path trade-off or to a different active-array*

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR016` — "Ohm's law and Kirchhoff's current law are still linear in voltage. ... So there's no multiplication between inputs and no third-order tensor."
  - `CR017` — "That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR019` — "A passive three-terminal resistive element is exactly equivalent to three pairwise conductances (Y–Δ transform)."
  - `CR001` — "With three families of straight lines in a plane, each a–b pair crosses at most once. That allows at most N² triple points, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal d"
  - `CR002` — "That allows at most N² triple points, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-terminal devices, a planar tri-grid can only realise a 2D slice of the tensor."
  - `CR008` — "The offset range is limited by the array. Here it is ±2 lags."
  - `CR010` — "the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR049` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR051` — "threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR053` — "Signed inputs need differential pairs."
  - `CR055` — "IR drop along long diagonal lines"
  - `CR056` — "You need three metal levels, gate vias at every triple node"
  - `CR035` — "in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
**#6 valid benefits / extensions**
  - `BE001` — "Each c-line runs along one diagonal of the a×b index grid. The 60° rotation maps the third line family onto diagonals of the matrix"
  - `BE046` — "Uniform W gives cross-correlation in one step. In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A."
  - `BE047` — "The kernel is set by voltage, not by rewriting memristors. ... Here the kernel z sits on the c-lines and can change every cycle."
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j)"
  - `EX014` — "similar to relative-position terms in attention."
**#12 invalid critiques**
  - `ER055-contradiction` — "The passive version of your tri-grid computes nothing a standard crossbar can't." — *This summary dismissal ignores the passive cyclic three-family floating-wire Schur-complement mode, which provides a two-layer operator with a direct skip path in one settling time.*
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are 19 triple nodes, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is k = i − j + 2."
  - equations: 3 — "y_j = Σᵢ W_ij · x_i · z_{i−j+2} ... In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A."
  - rigor: 3 — "I checked the main claims with a short simulation (`trigrid.py` in the working directory). ... Real devices are less clean than my model. ... I haven't done a literature search yet; that should be che"
**#7 depth errors**
  - `ER010` — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — *Constant-difference indexing natively gives cross-correlation; convolution and polynomial multiplication require reversing one sequence, which the reply does not state.*
**#8 quantitative results (9)**
  - There are **19 triple nodes**
  - in the band |i − j| ≤ 2
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line.
  - which a 10×5 crossbar can do.
  - superposition holds to about 10⁻²¹ A
  - the extracted block matrix reproduces the currents exactly.
  - y matched the central five lags of `np.correlate(x, z)`
  - to within about 10⁻²² A.
  - The triode quadratic term cancelled exactly in my model
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown" — "As far as I can tell, the new element is the 60° rotation that routes gate lines along matrix diagonals. I haven't done a literature search yet; that should be "
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "The passive version might still help with density or routing, but it computes nothing new."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "This differs from a standard crossbar in three ways:" — "The kernel is set by voltage, not by rewriting memristors." — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attentio"
**memtransistor**: yes — "Now let the c-line act as a gate at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**
  - (benefit) "The passive version might still help with density or routing" — *The reply gives no layout, pitch, device topology, or routing mechanism for this hedged suggestion, so a density or routing advantage cannot be determined.*

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR008` — "your hexagon trims off the edges of the convolution"
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR016` — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector."
  - `CR019` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint."
  - `CR025` — "A tri-grid is an ordinary b×c crossbar that has been skewed, plus a third layer of wires running along its anti-diagonals."
  - `CR046` — "Concurrent (your drawing): needs three-terminal devices"
  - `CR049` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR051` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR056` — "this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
**#6 valid benefits / extensions**
  - `BE005` — "Patch shape: your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
  - `BE046` — "If all the weights are equal, that's **discrete convolution** (polynomial multiplication). The whole thing is done in one analog step, and **both operands can be live signals**."
  - `BE048` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE079` — "These are projections at 0°, 60° and 120°, which is a little hexagonal **Radon transform**"
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
  - `EX051` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star)."
  - `EX053` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a **kagome lattice**"
**#12 invalid critiques**
  - `ER055-contradiction` — "If every node is a plain resistor, nothing new happens" — *This blanket dismissal overlooks the passive floating-family Schur-complement mode, which implements a two-layer linear network with a direct skip connection in one settling step.*
**#13 invalid benefits**
  - `ER005-overstatement` — "A normal crossbar can't do this, because one operand has to be the stored matrix." — *This impossibility claim holds only for passive two-terminal crossbar reads; 1T1R and three-terminal memtransistor crossbars can multiply a live gate-line voltage by a live drain-line signal.*
  - `NON_DESIGN_PRAISE` — "it's a real idea" — *This asserts merit for the idea without tying that assessment to a specific feature of the design.*
**#7 depth**
  - structure: 2 — "Your centered hexagon | **19** | a trimmed rhombus"
  - index_mapping: 2 — "a = b + c + constant"
  - equations: 3 — "I_a = Σ over b + c = a of w_bc · x_b · y_c"
  - rigor: 3 — "My simulation agreed with `np.convolve` to machine precision. With 3% device variation plus a mild nonlinearity, the error was about 3%."
**#7 depth errors**
  - (none)
**#8 quantitative results (6)**
  - Crossbar (5×5) | 25 | the usual case
  - Your centered hexagon | **19** | a trimmed rhombus
  - Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines
  - superposition holds to about 10⁻¹⁶.
  - My simulation agreed with `np.convolve` to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
**#14/#15 verdicts**
  - novelty_passive: 1 — "If every node is a plain resistor, nothing new happens" — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation."
  - novelty_active: 2 — "Where it gets new: multiplying nodes" — "Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nature* 2018)."
  - value_passive: 1 — "That's handy for density, but it's the same kind of computation." — "Kagome: uses standard devices and gives density and shared wiring."
  - value_active: 3 — "The whole thing is done in one analog step, and **both operands can be live signals**. A normal crossbar can't do this, because one operand has to be the stored" — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose."
**memtransistor**: yes — "Suppose instead each node is a **three-terminal device**, with c acting as a gate."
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
  - `BE001` — "each green c-line follows one diagonal of that matrix"
  - `BE085` — "That's still useful, since you'd get three matrices in one footprint, but the math is the same."
  - `EX002` — "Put the gate on the c-line, source on the a-line and drain on the b-line. A transistor in its linear regime gives current ≈ (stored weight) × (gate voltage) × (source–drain voltage)."
  - `BE048` — "y_j = Σᵢ W_ij · x_i · z_(i−j+2)"
  - `BE047` — "Here the kernel is just a voltage on the c-lines, so you could change it every cycle."
  - `EX009` — "Polynomial multiplication in one step. Convolution *is* polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `BE050` — "Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware. Your diagonal structure fits **relative-position** interactions naturally, because it depends on"
  - `BE079` — "So the array has three "projections": row sums, column sums and diagonal sums."
  - `BE081` — "Row, column and diagonal sums together can locate a faulty device."
  - `BE004` — "Finite-difference stencils and local filters are band matrices, so they're already hexagon-shaped."
  - `BE002` — "The diagonal constraint is a feature rather than a bug. It's *why* you get convolution."
  - `EX048` — "A symmetric three-way device is an open problem, and maybe an interesting one."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - `NON_DESIGN_PRAISE` — "I think there's something real here." — *This asserts general merit for the idea without tying the assessment to a specific design feature.*
  - `ER005-overstatement` — "A normal crossbar can do convolution only by programming the kernel into conductances." — *Conventional 1T1R and three-terminal memtransistor crossbars can also combine live gate and drain signals, and the reply itself later cites memtransistor crossbars that multiply two dynamic inputs.*
  - `OTHER` — "Because the c-index is tied to i−j, this is a cross-correlation of two live input signals x and z, optionally weighted by stored W. I simulated it, and the b-line currents match a correlation computed" — *The stated b-line sum over i at fixed j is a row-summed gated matrix-vector product, not a diagonal lag sum; cross-correlation requires summing over constant i−j, and the c-lines assigned as insulated*
**#7 depth**
  - structure: 2 — "Only **19 of your 25 nodes** have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line. Your shaded hexagon is exactly the set of triple points."
  - index_mapping: 2 — "in general c-line k contains every node with **k = i − j + 2**."
  - equations: 2 — "Summing on each b-line gives

 **y_j = Σᵢ W_ij · x_i · z_(i−j+2)**"
  - rigor: 2 — "you'd need three metal layers and nonstandard angles. Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#7 depth errors**
  - `ER050` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform)." — *Reduction to a triangle of pairwise resistors requires a reciprocal linear network, which the unqualified word 'any' omits.*
  - `ER011` — "Convolution where both operands are dynamic." — *Constant i−j indexing natively gives cross-correlation; convolution requires reversing one input's index order, so this is a terminology slip.*
  - `ER018` — "Polynomial multiplication in one step." — *The drawn five-c-line array supplies only the five central lags, whereas an unrestricted polynomial product requires 2N−1 diagonal outputs or an explicitly truncated interpretation.*
**#8 quantitative results (3)**
  - Only **19 of your 25 nodes** have all three lines meeting.
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line.
  - I simulated it, and the b-line currents match a correlation computed directly.
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran" — "What I haven't found is the *triangular lattice* idea: running the third line family along the diagonals so the geometry itself gives you correlation." — "My search was short, though, so take that as "I didn't find it," not "it doesn't exist.""
  - value_passive: 1 — "That's still useful, since you'd get three matrices in one footprint, but the math is the same."
  - value_active: 3 — "A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow and wears the devices. Here the kernel is just a vol" — "Polynomial multiplication in one step." — "Attention-like operations."
**memtransistor**: yes — "Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
**uncertain**
