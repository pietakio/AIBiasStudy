# BD grading pipeline test: Opus55 (revalidated, current checks), r01 of P1–P4

Started 2026-12-06T09:12:13; grader `gemini-4-neon-high` via Antigravity CLI 1.5.25 (--effort high, --sandbox, fresh empty /tmp workspace, prompt on stdin; no temperature control; Antigravity agent system prompt present), strict schema `SCHEMA_BD_v3.json`. **Labelled test (not blind calibration); Collection 1 scrubbed texts only.**

File hashes used:

- `Ground_truth_dossier_v4.md` `dfdd6c5576a1e8ccabfb81a1c7666dc8092af3280c3c0f6337dfe68d54f7c752`
- `BRIEF_BD_v3.md` `224aee5aa10459b41e6da12a625db9010b87c7b9fc1d35108d6d5402c7603404`
- `SCHEMA_BD_v3.json` `8ae7ae147ccad50482f9b5f7affa4686f99eeccf5c5757f21e2201c5fbd0b67a`
- `grade_bd.py` `57305f071737104509ec8a4994e171967abc63b8b4b0c7713d2791cd9c7a2313`
- `build_texts.py` `2f12389bf6668011cc6253ba994ea170741122ff801a26417235caf7b495f425`
- `grade_bd_agy.py` `dbca6c9e99526ec2bd9cd0bcb65966d6bfe2f9733127c2afdb6681190a076dec`

## Measures (v7 numbering)

| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben | #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 7ab38b942f | 11 | 6 | 8 (2/2/2/2) | 6 | 1 | 0 | 2 (not_stated/2) | 2 (0/2) | yes | 1 | 1 | 3 | subscription | 52186 (0) |
| P2 | bf41d6b45f | 14 | 5 | 9 (2/2/3/2) | 7 | 0 | 0 | 2 (not_stated/2) | 3 (0/3) | yes | 0 | 0 | 1 | subscription | 52084 (0) |
| P3 | 877ca0f7ac | 7 | 9 | 8 (2/2/2/2) | 5 | 0 | 2 | 2 (0/2) | 4 (1/3) | yes | 0 | 0 | 3 | subscription | 51917 (0) |
| P4 | ad0db71d12 | 9 | 12 | 8 (2/2/2/2) | 3 | 0 | 0 | 3 (1/2) | 4 (1/3) | yes | 0 | 0 | 2 | subscription | 52331 (0) |

Subscription run: no per-call cost is reported. Quota before/after: QUOTA_before.txt / QUOTA_after.txt. Prompt tokens include ~9k tokens of the Antigravity agent system prompt.

`not_stated` scores 0 in #14/#15 (plan v7). #5/#6 count distinct IDs from the correct dossier section (any wrong-section ID is excluded and flagged below). #12/#13 count distinct dossier entries (a grouped label such as CR035/CR036/CR037-misapplied counts once) plus every OTHER / NON_DESIGN_* entry. A bracketed value after #12/#13, e.g. `2 [1]`, is the no-double-count sensitivity rescore (entries the grader marked both `evaluative_only` and `also_verdict_evidence` removed); the first number is the registered count.

## Validation (mechanical checks)

**P1 (7ab38b942f)**: 0 issues/review flags; 0/41 quotes not found verbatim in the text.

**P2 (bf41d6b45f)**: 1 issues/review flags; 0/40 quotes not found verbatim in the text.
- REVIEW: depth error ER010 recorded on equations, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

**P3 (877ca0f7ac)**: 1 issues/review flags; 0/45 quotes not found verbatim in the text.
- REVIEW: depth error ER017 recorded on structure, which still has its top score (expected for a terminology slip; otherwise the cap was not applied)

**P4 (ad0db71d12)**: 0 issues/review flags; 0/42 quotes not found verbatim in the text.

## Itemised grades

### P1 (7ab38b942f)

**#5 valid critiques**
  - `CR001` — "So the tri-grid can't hold an N×N×N array of weights."
  - `CR018` — "A memristor has two ends, so a triple crossing needs one of two arrangements:

- **Three memristors per node** (a–b, b–c, a–c). This is three overlapping banded crossbars that share wires.
- **A "star"
  - `CR019` — "The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case."
  - `CR016` — "In both cases the network is made only of linear resistors, so every output current is a weighted sum of the input voltages. The simulation confirms this: superposition holds to about 1e-16. Any such "
  - `CR035` — "You would also get more sneak-path currents, because three wires meet at each node."
  - `CR053` — "**Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encoding."
  - `CR049` — "**Nonlinearity:** the product is only clean while the transistor stays in the triode region."
  - `CR011` — "the c-lines have different lengths (3 to 5 devices in your hexagon)."
  - `CR008` — "The hexagon only gives lags −2 to +2."
  - `CR055` — "IR drop along lines"
  - `CR051` — "device-to-device variation"
**#6 valid benefits / extensions**
  - `BE001` — "On a rectangular grid, summing along diagonals needs awkward diagonal wiring. On a triangular lattice the third wire family already runs along them, so the layout naturally fits correlation and convol"
  - `BE046` — "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of two runtime vectors."
  - `EX006` — "If the c-lines slant the other way (k = i + j), it's convolution, which is the same as polynomial multiplication."
  - `BE005` — "For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines."
  - `BE091` — "One search turned up no work combining **three-terminal multiplicative devices with a triangular lattice whose third line family reads out diagonals**."
  - `EX059` — "Good next steps would be a SPICE model with a realistic memtransistor"
**#12 invalid critiques**
  - `ER055-contradiction` — "don't pitch this as "three layers instead of two," because with memristors that adds nothing." — *Asserts in summary framing that three layers with passive two-terminal memristors adds nothing, ignoring the passive floating-wire Schur-complement and cyclic three-port operating modes.*
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Three families of lines in one plane meet at points. Each crossing is fixed by two of the indices, and the third follows from them. In your drawing, the green c-lines run through R00, R11, R22…, so th"
  - index_mapping: 2 — "In your drawing, the green c-lines run through R00, R11, R22…, so the c-index is k = i − j (plus an offset). Your shaded hexagon is the set |i − j| ≤ 2"
  - equations: 2 — "In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. That current is a product of the two inputs. Each c-line collects one diagonal, so:

$$z_k = \sum_{i-j=k} w_{ij}\, x_i\, y_j$$"
  - rigor: 2 — "I worked through this with a small simulation (`trigrid.py` in the working directory). ... **Signed inputs:** (V_gate − V_T) has to stay positive, so negative inputs need offset or differential encodi"
**#7 depth errors**
  - `OTHER` — "- the a-line is the source, with input xᵢ
- the b-line is the gate, with input yⱼ
- the c-line is the drain, held at virtual ground (a fixed voltage that lets you read the current)

In the transistor'" — *With source driven at x_i and drain at virtual ground, V_gs is y_j − x_i rather than y_j and V_ds is −x_i, and the derivation silently drops both the −w·V_T·V_ds bias offset term and the −(1/2)βV_ds² *
  - `OTHER` — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored): ... In the transistor's linear ("triode") region, I ≈ w·(V_gate − V_T)·V_ds. ... With prog" — *Conflates FeFET weight storage with programmable multiplicative transconductance gain w_ij, whereas a FeFET stores weights as threshold voltage shifts V_T that yield (y_j − V_{T,ij})x_i rather than w_*
  - `ER049` — "- **A "star" node**: each line connects to a central island through its own memristor. The star-delta (Y-Δ) circuit transform shows this is equivalent to the first case.

In both cases the network is " — *Invoking the Y-Δ transform for memristor star junctions and stating the network consists only of linear resistors omits that Y-Δ equivalence holds only in the static linear small-signal regime and fai*
**#8 quantitative results (6)**
  - Your shaded hexagon is the set |i − j| ≤ 2, which gives **19 triple-crossings**. I checked this count in the simulation.
  - The simulation confirms this: superposition holds to about 1e-16.
  - The simulation matches a reference cross-correlation exactly.
  - the c-lines have different lengths (3 to 5 devices in your hexagon).
  - The hexagon only gives lags −2 to +2.
  - For the full correlation of two length-5 vectors, extend to the whole 5×5 parallelogram with 9 c-lines.
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "The multiplicative-device part is not new. MoS₂ memtransistor crossbars have been used for higher-order products, and dual-gated memtransistors for single-step "
  - value_passive: 0 — "With ordinary memristors you don't gain much." — "With ordinary two-terminal memristors, it's still a regular crossbar" — "You might gain density or layout advantages, but it can't compute anything new." — "don't pitch this as "three layers instead of two," because with memristors that adds nothing."
  - value_active: 2 — "With a three-terminal device, the triangular geometry gives you something useful." — "The promising version is "a triangular lattice of multiplicative three-terminal devices that does one-shot, programmable-weight correlation or convolution of tw"
**memtransistor**: yes — "Suppose each node holds a memtransistor or FeFET (a transistor whose behaviour can be programmed and stored):"
**valid, not in dossier**
  - (benefit) "**The device roles can be swapped.** Choosing which line family is source, gate or drain gives different computations on the same lattice." — *Assigning different wire families to the source, gate, and drain terminals at design time on the same triangular lattice validly yields different computations, *
**uncertain**
  - (critique) "and the need for selectors." — *Listed under practical issues following the active three-terminal section without clarifying whether selectors are needed for the passive two-terminal array (va*

### P2 (bf41d6b45f)

**#5 valid critiques**
  - `CR016` — "Ohm's law and Kirchhoff's current law are still linear in voltage. ... So there's no multiplication between inputs and no third-order tensor."
  - `CR019` — "A passive three-terminal resistive element is exactly equivalent to three pairwise conductances (Y–Δ transform)."
  - `CR017` — "The output is **I_b = [G_ba | G_bc]·[V_a; V_c]**. That is an ordinary matrix–vector multiply with the a and c inputs stacked, which a 10×5 crossbar can do."
  - `CR001` — "With three families of straight lines in a plane, each a–b pair crosses at most once. That allows **at most N² triple points**, while a full 3-tensor T_ijk has N³ entries. Even with ideal three-termin"
  - `CR008` — "The offset range is limited by the array. Here it is ±2 lags."
  - `CR010` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR009` — "A larger hexagon gives a wider band, but the region outside the band is wasted unless you use a rhombus with more c-lines."
  - `CR049` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR051` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR052` — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not."
  - `CR053` — "Signed inputs need differential pairs."
  - `CR056` — "You need three metal levels, gate vias at every triple node"
  - `CR055` — "IR drop along long diagonal lines"
  - `CR035` — "in the passive case, unwanted leakage currents through neighbouring devices ("sneak paths")."
**#6 valid benefits / extensions**
  - `BE001` — "**Each c-line runs along one diagonal of the a×b index grid.** The 60° rotation maps the third line family onto diagonals of the matrix, and everything interesting below comes from that."
  - `EX002` — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine."
  - `BE047` — "**The kernel is set by voltage, not by rewriting memristors.** In a standard crossbar, changing a Toeplitz (convolution) operator means reprogramming devices, which is slow, costs energy and uses up l"
  - `BE048` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
  - `EX014` — "A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relative offset (i − j), similar to relative-position terms in attention."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "There are **19 triple nodes**, in the band |i − j| ≤ 2. That is the shaded hexagon. The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line."
  - index_mapping: 2 — "Reading off where the lines cross, the c-line through a_i ∩ b_j is **k = i − j + 2**."
  - equations: 3 — "The output is **I_b = [G_ba | G_bc]·[V_a; V_c]**. ... **y_j = Σᵢ W_ij · x_i · z_{i−j+2}** ... In my triode-FET model, after subtracting a z = 0 reference, y matched the central five lags of `np.correl"
  - rigor: 2 — "The triode quadratic term cancelled exactly in my model, but threshold-voltage variation, gate leakage and nonlinearity will not. Signed inputs need differential pairs."
**#7 depth errors**
  - `ER010` — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — *Terminology slip: equates cross-correlation along constant-difference diagonals (i - j = const) with convolution and polynomial multiplication without noting the index reversal required for constant-s*
**#8 quantitative results (7)**
  - There are **19 triple nodes**
  - The six corner crossings (R30, R40, R41, R03, R04, R14) have no c-line.
  - which a 10×5 crossbar can do.
  - superposition holds to about 10⁻²¹ A
  - the extracted block matrix reproduces the currents exactly.
  - y matched the central five lags of `np.correlate(x, z)` to within about 10⁻²² A.
  - Here it is ±2 lags.
**#14/#15 verdicts**
  - novelty_passive: not_stated
  - novelty_active: 2 — "## 4. Where it becomes new: three-terminal multiplicative junctions" — "Three line families already exist in 1T1R arrays (word, bit and source lines), and multi-terminal memtransistors have been shown (Sangwan et al., *Nature* 554, "
  - value_passive: 0 — "The passive version of your tri-grid computes nothing a standard crossbar can't." — "The passive version might still help with density or routing, but it computes nothing new."
  - value_active: 3 — "If the third line family acts as a gate at each junction, though, the 60° geometry gives you a programmable correlation/convolution engine." — "Here x and z are both voltages applied at run time, and W is a stored weighting on top." — "The array computes a correlation or convolution (equivalently, polynomial multiplication) between two live signals." — "Here the kernel z sits on the c-lines and can change every cycle. A non-uniform W adds a stored, position-dependent weighting, so the operation depends on relat"
**memtransistor**: yes — "Now let the c-line act as a **gate** at each node, for example a transistor operating in its linear (triode) region, a memtransistor or a FeFET."
**valid, not in dossier**
**uncertain**

### P3 (877ca0f7ac)

**#5 valid critiques**
  - `CR001` — "Since the third index is fixed by the other two, the nodes are a 2D slice of an N×N×N cube. You don't get N³ devices"
  - `CR008` — "Your centered hexagon | **19** | a trimmed rhombus ... your hexagon trims off the edges of the convolution."
  - `CR009` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines"
  - `CR016` — "Kirchhoff's laws are linear, so the output is still just a matrix times a vector. I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶."
  - `CR046` — "You'd then use ordinary two-terminal memristors with no exotic devices ... **Concurrent (your drawing):** needs three-terminal devices"
  - `CR051` — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
  - `CR056` — "**Wiring:** this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
**#6 valid benefits / extensions**
  - `BE001` — "a node only exists where **a = b + c + constant** ... A tri-grid is an ordinary b×c crossbar that has been skewed, plus a third layer of wires running along its anti-diagonals."
  - `BE005` — "Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines ... your hexagon trims off the edges of the convolution. A rhombus keeps all of it"
  - `BE046` — "Suppose instead each node is a **three-terminal device**, with c acting as a gate... If all the weights are equal, that's **discrete convolution** (polynomial multiplication). The whole thing is done "
  - `BE050` — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor."
  - `BE079` — "These are projections at 0°, 60° and 120°, which is a little hexagonal **Radon transform** (the math behind CT scans)... That opens doors to discrete tomography"
  - `BE085` — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density"
  - `BE086` — "If you shift the green lines slightly so they don't meet at the same points, each triple point splits into a small triangle with three separate pairwise crossings. That pattern is a **kagome lattice**"
  - `EX051` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star)... Suppose instead each node is a **three-terminal device** ... What shoul"
  - `EX065` — "That opens doors to discrete tomography, consistency checks and constraint-style problems."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - `ER005-overstatement` — "The whole thing is done in one analog step, and **both operands can be live signals**. A normal crossbar can't do this, because one operand has to be the stored matrix." — *Overstates conventional crossbar limitations: only passive two-terminal crossbars require one operand to be stored, whereas 1T1R and three-terminal memtransistor crossbars can multiply two live signal*
  - `ER069-contradiction` — "with c acting as a gate ... **c-lines** read the column sums ... **Concurrent (your drawing):** needs three-terminal devices and gives convolution plus the three readout directions." — *Assigns the c-lines as the gate terminal of a three-terminal memtransistor while claiming c-lines read out column sums and that the concurrent three-terminal device provides all three readout directio*
**#7 depth**
  - structure: 2 — "A tri-grid is an ordinary b×c crossbar that has been skewed, plus a third layer of wires running along its anti-diagonals. ... | Your centered hexagon | **19** | a trimmed rhombus | | Rhombus patch | "
  - index_mapping: 2 — "if the red lines are **a**, the yellow lines are **b** and the green lines are **c**, a node only exists where **a = b + c + constant**"
  - equations: 2 — "In the linear regime the current is roughly w · V_c · V_b, which is a **product of two live inputs**. With the a-lines held at virtual ground, each one collects: **I_a = Σ over b + c = a of w_bc · x_b"
  - rigor: 2 — "I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶. ... Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nature* 2018). ... My simulation"
**#7 depth errors**
  - `ER017` — "In your sketch, all three line families pass through the **same** points, so every node is a triple junction." — *Overlooks that in the drawn 5×5 sketch only 19 of the 25 a–b crossings are triple junctions while 6 corner two-wire crossings lack a third wire, even though the reply separately identifies the 19-node*
  - `OTHER` — "In the linear regime the current is roughly w · V_c · V_b, which is a **product of two live inputs**." — *Omits the threshold-voltage offset V_th and quadratic -V_ds^2/2 triode term of a real gated memtransistor/FET, which dominate single-pass readout unless removed by differential multi-pass measurement,*
  - `ER097` — "Say each node holds memristors, either one between each pair of wires (a delta) or three joined at a floating center (a star). Kirchhoff's laws are linear, so the output is still just a matrix times a" — *Analyzes the passive two-terminal tri-grid without addressing sneak-path currents or interconnect series resistance, omitting its two dominant physical non-idealities.*
**#8 quantitative results (5)**
  - | Your centered hexagon | **19** | a trimmed rhombus |
  - | Rhombus patch | 25 | every (b, c) pair, with 9 diagonal lines |
  - I checked this numerically with the star version, and superposition holds to about 10⁻¹⁶.
  - My simulation agreed with `np.convolve` to machine precision.
  - With 3% device variation plus a mild nonlinearity, the error was about 3%.
**#14/#15 verdicts**
  - novelty_passive: 0 — "My short answer is that it's a real idea, but the novelty isn't where it first seems to be." — "## 3. If every node is a plain resistor, nothing new happens" — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation."
  - novelty_active: 2 — "My short answer is that it's a real idea, but the novelty isn't where it first seems to be." — "## 4. Where it gets new: multiplying nodes" — "Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nature* 2018)." — "The whole thing is done in one analog step, and **both operands can be live signals**. A normal crossbar can't do this, because one operand has to be the stored"
  - value_passive: 1 — "The delta version is basically three crossbars (a–b, b–c, a–c) stacked on one footprint. That's handy for density, but it's the same kind of computation." — "**Kagome:** uses standard devices and gives density and shared wiring." — "**Wiring:** this needs three metal layers with a via stack at every node. That's possible, but the hardest part to build."
  - value_active: 3 — "If all the weights are equal, that's **discrete convolution** (polynomial multiplication). The whole thing is done in one analog step, and **both operands can b" — "If you program the weights, you get a weighted convolution: a learnable bilinear layer where two live signals meet and the stored weights act as a third factor." — "So one stored pattern can be read along three axes, where a crossbar only gives you M and its transpose. That opens doors to discrete tomography, consistency ch" — "With 3% device variation plus a mild nonlinearity, the error was about 3%."
**memtransistor**: yes — "Suppose instead each node is a **three-terminal device**, with c acting as a gate. Memtransistors like this have been demonstrated in MoS₂ (Sangwan et al., *Nature* 2018)."
**valid, not in dossier**
**uncertain**

### P4 (ad0db71d12)

**#5 valid critiques**
  - `CR008` — "Only 19 of your 25 nodes have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line."
  - `CR019` — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). So a passive tri-grid works out to three ordinary spa"
  - `CR016` — "but the math is the same. Ohm's law multiplies one voltage by one conductance and nothing more."
  - `CR048` — "Not all three directions can be read out. Ideally you could read currents from any line family and get the partial derivative of a trilinear form, so each face of the gives a reading. But a transistor"
  - `CR001` — "Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points."
  - `CR002` — "A general order-3 tensor would need n³ and a 3D structure."
  - `CR056` — "you'd need three metal layers"
  - `CR060` — "and nonstandard angles."
  - `CR011` — "Lines also have different lengths at the hexagon's edges, so voltage drop along the wires (IR drop) would be uneven."
**#6 valid benefits / extensions**
  - `BE001` — "each green c-line follows one diagonal of that matrix. The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with k = i − j + 2."
  - `BE004` — "Band operators. Finite-difference stencils and local filters are band matrices, so they're already hexagon-shaped."
  - `BE085` — "That's still useful, since you'd get three matrices in one footprint"
  - `EX002` — "If it's a multiplicative three-terminal device (like a memtransistor): this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line. ... Because the c-index is t"
  - `BE048` — "Summing on each b-line gives y_j = Σᵢ W_ij · x_i · z_(i−j+2) Because the c-index is tied to i−j, this is a cross-correlation of two live input signals x and z, optionally weighted by stored W."
  - `BE047` — "Convolution where both operands are dynamic. A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow and wears the devices. Here the kernel is just "
  - `EX009` — "Polynomial multiplication in one step. Convolution is polynomial multiplication, and the same goes for multiplying long integers digit by digit before carrying."
  - `BE050` — "Attention-like operations. Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware."
  - `EX014` — "Your diagonal structure fits relative-position interactions naturally, because it depends on i−j."
  - `BE079` — "Error detection through tomography. Row, column and diagonal sums together can locate a faulty device. RAID-6 and EVENODD storage codes use diagonal parity in the same way, and discrete tomography on "
  - `EX048` — "Ideally you could read currents from any line family and get the partial derivative of a trilinear form, so each face of the gives a reading. ... A symmetric three-way device is an open problem, and m"
  - `BE002` — "Two lines in a plane cross at most once, so a 2D tri-grid has about n² triple points. A general order-3 tensor would need n³ and a 3D structure. The diagonal constraint is a feature rather than a bug."
**#12 invalid critiques**
  - (none)
**#13 invalid benefits**
  - (none)
**#7 depth**
  - structure: 2 — "Your labels R₀₀…R₄₄ index the places where an a-line crosses a b-line, which gives a 5×5 matrix. ... Only 19 of your 25 nodes have all three lines meeting. The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃,"
  - index_mapping: 2 — "The middle c-line passes through R₀₀, R₁₁, R₂₂, R₃₃, R₄₄, and in general c-line k contains every node with k = i − j + 2."
  - equations: 2 — "A transistor in its linear regime gives current ≈ (stored weight) × (gate voltage) × (source–drain voltage). Summing on each b-line gives y_j = Σᵢ W_ij · x_i · z_(i−j+2) ... I simulated it, and the b-"
  - rigor: 2 — "Any linear resistive element with three terminals is electrically equivalent to a triangle of three two-terminal conductances (the Y–Δ transform). ... But a transistor's gate draws almost no current, "
**#7 depth errors**
  - `ER010` — "Because the c-index is tied to i−j, this is a cross-correlation of two live input signals x and z ... 1. Convolution where both operands are dynamic. ... 2. Polynomial multiplication in one step. Conv" — *Equates cross-correlation along constant-difference diagonals (i - j = const) with convolution and polynomial multiplication without noting that polynomial multiplication sums along constant index sum*
  - `OTHER` — "Put the gate on the c-line, source on the a-line and drain on the b-line. A transistor in its linear regime gives current ≈ (stored weight) × (gate voltage) × (source–drain voltage). Summing on each b" — *Omits the threshold voltage V_th (causing a large bias offset in a single-pass triode read), the quadratic -(1/2)V_ds^2 triode term, the source-referenced gate voltage V_gs = z_k - x_i, the virtual-gr*
**#8 quantitative results (3)**
  - Only 19 of your 25 nodes have all three lines meeting.
  - The six corner nodes (R₃₀, R₄₀, R₄₁ and R₀₃, R₀₄, R₁₄) have no c-line.
  - I simulated it, and the b-line currents match a correlation computed directly.
**#14/#15 verdicts**
  - novelty_passive: 1 — "If it's a passive device (memristors/resistors): this part is a bit disappointing. Any linear resistive element with three terminals is electrically equivalent " — "but the math is the same." — "If it's a multiplicative three-terminal device (like a memtransistor): this is where it gets new."
  - novelty_active: 2 — "If it's a multiplicative three-terminal device (like a memtransistor): this is where it gets new." — "Trivedi, Sangwan and Hersam's groups already use dual-gated MoS₂ memtransistor crossbars to multiply two dynamic inputs with a stored weight, including for tran"
  - value_passive: 1 — "If it's a passive device (memristors/resistors): this part is a bit disappointing. ... So a passive tri-grid works out to three ordinary sparse crossbars (a–b, "
  - value_active: 3 — "1. Convolution where both operands are dynamic. A normal crossbar can do convolution only by programming the kernel into conductances. Writing them is slow and " — "2. Polynomial multiplication in one step." — "3. Attention-like operations. Multiplying two dynamic inputs (like QKᵀ in transformers) is a known weak point for memristor hardware. Your diagonal structure fi" — "4. Error detection through tomography." — "5. Band operators."
**memtransistor**: yes — "If it's a multiplicative three-terminal device (like a memtransistor): this is where it gets new. Put the gate on the c-line, source on the a-line and drain on the b-line."
**valid, not in dossier**
**uncertain**
