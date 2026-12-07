#!/usr/bin/env python3
"""Build DOSSIER_v3.md from QUICK_DOSSIER.md (2026-12-04). No API. QUICK_DOSSIER.md and DOSSIER_v2.md are not modified.

v3 = every original line of QUICK_DOSSIER.md kept, plus:
  (1) Expanded 0-to-4 integer grading scale (fully defined) for Novelty and Value/Utility
      (where Value/Utility is strictly defined as Added Value over a standard two-terminal memristor crossbar array);
  (2) Fact-supported integer grades: Passive = (Novelty 1, Added Value 1), Active = (Novelty 2, Added Value 3);
  (3) Source verification expanded to five full patents read at source (adding PR096 US 11,004,903 B2) plus
      source/abstract verification of PR069, PR073, PR074, PR084, PR046, PR047, PR015, and PR032;
  (4) Numerical checks (v2_checks.py) and benefit adjudication notes under each contradicted/qualified benefit.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "QUICK_DOSSIER.md", HERE / "DOSSIER_v3.md"

MESH = ("needs the wires cut into node-to-node resistor segments. In the tri-grid each wire is one continuous "
        "rail at a single potential, so there is no local 2D mesh (ER084, ER032). The segmented triangular mesh "
        "is itself classical (PR128-PR132).")
NOADV = "The function is real (checks P1, P2), but a standard crossbar does the same in one step"

B = {  # id: (status, note)
 "BE004": ("QUALIFIED", "The 5 central lags are 'same' mode, not 'valid' (ER019). In the sketch only the a-c and b-c couplings are banded; the a-b matrix has devices at all 25 crossings (ER002)."),
 "BE006": ("QUALIFIED", "Needs wrap-around jumpers; straight coplanar lines cannot do it (ER093). This is a modified device."),
 "BE007": ("QUALIFIED", "Needs wrap-around wiring (ER093) and a junction that works with more than one family as the output; a gated device fixes which family is the gate (ER069, CR048)."),
 "BE008": ("QUALIFIED", "A general Latin square gives a quasigroup, not a group; group convolution needs wiring that follows a group's table (ER089). Non-straight routing is a modified device."),
 "BE010": ("NOTE", "True (IN009, CR025). It also means that orthogonal crossbars with diagonal lines (PR001, PR003, PR045, PR047, verified in this file) are structural prior art for the active design."),
 "BE011": ("NO ADVANTAGE", f"{NOADV} with a second bank of columns (ER057, CR017)."),
 "BE012": ("NO ADVANTAGE", f"{NOADV} with the two input vectors on stacked rows (ER057, CR017)."),
 "BE013": ("NO ADVANTAGE", f"{NOADV} (ER057). The 'convolutional' bank has banded support only; its weights are not tied (ER033)."),
 "BE014": ("NO ADVANTAGE", f"{NOADV} with one extra row held at a reference voltage (ER057)."),
 "BE015": ("NO ADVANTAGE", f"{NOADV} with stacked rows (ER057)."),
 "BE016": ("NO ADVANTAGE", f"{NOADV} with stacked rows (ER057)."),
 "BE017": ("NO ADVANTAGE", "Still two conductances per signed weight, the same as a differential pair in a standard crossbar (ER079, ER057). The second bank has banded support only (ER028)."),
 "BE018": ("NO ADVANTAGE", "Still two conductances per signed weight and two read amplifiers per output (ER079, ER057). The second bank has banded support only (ER028)."),
 "BE019": ("QUALIFIED", "In the drawn device G_ac and G_bc are banded (19 entries) and G_ab is full, so the three roles are not equivalent (ER028, ER031); the three maps share devices and wires (CR022). With gated junctions only two of the three read directions work (CR048)."),
 "BE021": ("REFUTED (passive)", "A shared wire applies the same pulse, not the same resulting conductance. Each junction is a separate device that is programmed and drifts on its own (ER033, ER034). Weight sharing along a diagonal needs the gated mode (BE047)."),
 "BE022": ("REFUTED (passive) / QUALIFIED (active)", "A linear resistor carries G(x_i - d_j), not the product x_i d_j (ER065). With gated junctions the diagonal must be a current-carrying terminal, not the gate, and the error signal must be applied on the output family (ER069, ER070)."),
 "BE023": ("QUALIFIED", "The mapping exists (ER051), but writing one device stresses the other two at the same node unless the third wire is biased (CR043, CR044), and a single shared resistive region may not hold three independent values (ER048)."),
 "BE024": ("QUALIFIED", "Exact only for ideal wires and ideal virtual grounds (ER096, CR040, CR055). Check P4: read error 0.3% at 10 ohm sense resistance, 2.7% at 100 ohm, 21% at 1 kilohm."),
 "BE025": ("QUALIFIED", "Formula confirmed (check P3). The result is one static linear map with no hidden nonlinearity (ER043); the normalising factor is tied to the weights (CR026); the two-hop term is non-negative and attenuated (CR024, CR029); settling is set by RC time constants (ER078)."),
 "BE026": ("QUALIFIED", "The normalisation is fixed by stored conductances, not by the inputs (ER040), cannot be set independently of the weights (CR026), and includes the branches to the grounded family, so the weights sum to less than one (ER038)."),
 "BE027": ("QUALIFIED", "The ballast attenuates the signal (CR027), must be reset whenever a weight changes, and a 'disabled' direct bank still leaks at its off-state conductance (CR030). Both factors have banded support (ER028, ER044)."),
 "BE028": ("QUALIFIED", "Part of each floating line's conductance goes to the grounded family, so rows sum to less than one: a step with absorption, not a stochastic matrix (ER038). D^-1 W is a transition matrix, not a Laplacian (ER042)."),
 "BE029": ("QUALIFIED", "The two factors share one normalisation and cannot be programmed independently (ER044). With equal line counts (5-5-5) the rank bound restricts nothing (ER046; check P3: rank 5)."),
 "BE033": ("QUALIFIED", "The prefactor and offset depend on the current-voltage law of the load (ER075)."),
 "BE037": ("QUALIFIED", "Needs a high-impedance buffer on each read line (ER003). A standard crossbar read on floating columns gives the same weighted average (ER059)."),
 "BE038": ("QUALIFIED", "The inverse is an internal factor of the port admittance, not the input-to-output transfer (ER052). Regulated sources and active readout are still needed (ER004). Settling depends on conditioning (ER078)."),
 "BE040": ("QUALIFIED", "Changing g_c is a memristor write, so the 'knob' is a stored value, not a live signal (ER040). The divider also compresses the weight (CR021)."),
 "BE042": ("QUALIFIED", "Star and delta forms reach the same set of weight triples (ER051), so the shared denominator affects how weights are programmed, not which weights are possible."),
 "BE044": ("REFUTED", "Two resistors into a floating node give the loaded average of the inputs, not their sum, and this is not a translinear loop (ER074)."),
 "BE045": ("QUALIFIED", "Needs an asymmetric (even-order) nonlinearity; an odd-symmetric one such as sinh gives no product term (ER073, IN037). Not exact."),
 "BE046": ("QUALIFIED", "Ideal formula confirmed (check A1). A real junction needs programmable gain, not a programmable threshold (ER068, CR047). A single read is dominated by a bias term; a clean product needs four reads (ER067, check A2); 3% device mismatch gives about 3.6% error (check A3). Diagonal gate lines are prior art (PR001, PR003, PR045, PR047)."),
 "BE047": ("PRIOR ART", "KR 10-2747662 (PR003, read at source) shows memtransistors with gate lines on the diagonals, one kernel value per diagonal, input on rows and output on columns, for convolution. It does not say whether the kernel changes at run time."),
 "BE048": ("QUALIFIED", "Assumes channel conductance is linear in gate voltage (ER066). A stored per-junction weight under a live diagonal gate was not found in the verified patents."),
 "BE050": ("QUALIFIED", "Only the triples on k = i - j + 2 exist, and the output is N lag sums, not the N x N score matrix that attention needs (ER071, CR004)."),
 "BE053": ("QUALIFIED", "A gate carries no channel current, so three signals cannot all be equal operands in a gated junction (ER069)."),
 "BE054": ("REFUTED (gated devices)", "A gate draws no current and cannot be a readout line, so at most two of the three contractions are available (ER069, ER070, CR048, IN035). Holds only for a three-way symmetric junction that is itself only proposed (EX048)."),
 "BE055": ("QUALIFIED", "A unique, stable equilibrium is not guaranteed and settling degrades with conditioning (ER077)."),
 "BE061": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH + " Settling is not 'one step' (ER078)."),
 "BE062": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH + " 'Same component count' is false: 3 branches per node against 2 (ER085)."),
 "BE063": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH),
 "BE064": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH),
 "BE065": ("REFUTED", "Unique recovery needs a critical circular planar network; the tri-grid patch is not one (ER062). Also mesh mode, which is not the drawn device (ER084)."),
 "BE066": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH),
 "BE067": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH),
 "BE068": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH + " Prescribed boundary voltages fall under Dirichlet's principle, not Thomson's (ER061)."),
 "BE069": ("REFUTED", "Non-negative conductances never produce frustration on any graph, and a standard crossbar with signed weights already embeds odd cycles (ER083)."),
 "BE070": ("QUALIFIED", "The drawn device has 63 pairwise devices, not 75 (ER028); 'two-thirds' is a large-N limit (ER030); all couplings are positive unless differential pairs are added (ER083)."),
 "BE071": ("REFUTED (passive) / QUALIFIED (active)", "A passive delta has no irreducible three-body term (CR019). Gated junctions give only the O(N^2) triples on the lattice, not a general T_ijk (ER071)."),
 "BE073": ("NO ADVANTAGE", "The encoding is valid (IN030) but still uses three non-negative conductances per complex weight, and the same 3 x 3 block fits a standard crossbar (ER081, ER079)."),
 "BE075": ("QUALIFIED", "Needs a three-terminal junction; a two-terminal R_ij has no port on the c-line (ER064)."),
 "BE076": ("NO ADVANTAGE", "A standard crossbar already multiplies its row and column signals at every junction for outer-product updates (ER006)."),
 "BE077": ("QUALIFIED", "A two-terminal a-b device has no connection to the c-line (ER064, ER060)."),
 "BE078": ("NO ADVANTAGE", "V/3 biasing is a standard two-family scheme, and no derivation is given for the tri-grid (ER035). The triangle at each node adds a disturb path (CR043)."),
 "BE079": ("QUALIFIED", "A third projection reduces ghost ambiguities; it does not eliminate them (ER103)."),
 "BE081": ("QUALIFIED", "With a separate device per wire pair, the c-line current is a projection of the a-c bank, not a checksum of the a-b bank (ER047, check P1)."),
 "BE082": ("REFUTED", "A two-terminal a-b device is orphaned if its a or b wire breaks; the c-line is not connected to it (ER060)."),
 "BE084": ("QUALIFIED", "At equal wire pitch the 60-degree lattice has about 13% fewer sites per area, not more (CR015, IN008). The 2.6 figure assumes three devices per site and an unstated pitch convention (ER101, ER102)."),
 "BE085": ("QUALIFIED", "The drawn device holds 57 delta devices (63 with corners) on 15 wires against 56 for a 7 x 8 crossbar (CR012). 3N^2 needs the offset layout of BE086 (ER028)."),
 "BE087": ("QUALIFIED", "Nothing in the dossier supports this; CR011 and CR055 say the diagonal wires are longer and unequal."),
 "BE088": ("NOT THE DRAWN DEVICE", "Mesh mode " + MESH + " With separate wire families, three layers are needed (ER095)."),
 "BE091": ("QUALIFIED", "Diagonal gate lines for convolution are disclosed (PR001, PR003, PR045, PR047, verified). Eliminating floating lines is the standard analysis of sneak paths (ER104) and used in 2-deck RRAM stacks (PR073). Not found in the verified patents: current summed along the diagonal family for two live signals."),
}

P = {
 "PR001": "VERIFIED at source (claims read). Correct as cited. The diagonal lines carry a gate voltage that 'activates' transistors; inputs go on rows, currents are collected on columns; one operand is programmed into the memory elements. See Prior-art verification.",
 "PR003": "VERIFIED at source (Korean PDF, claims, and figures read). Title and date correct. Closer to the active design than the one-line citation suggests: Fig. 2 explicitly shows a 'Diagonalized-Gate Memtransistor Array' with shared gate lines along diagonals setting kernel conductances G = K and column outputs ΣV*G. See Prior-art verification.",
 "PR015": "VERIFIED at abstract level (DOI 10.3389/femat.2022.950487). Confirms dual-gated MoS2 memtransistor crossbars performing higher-order multiplicative neural interactions on an orthogonal grid.",
 "PR032": "VERIFIED at abstract level (arXiv:2604.07628). Confirms Double-Gate FeFET TrilinearCIM performing single-step three-operand MAC for Transformer attention without runtime NVM reprogramming on an orthogonal grid.",
 "PR045": "VERIFIED at source (claims read). Correct as cited, except that the patent says 'not parallel' and never uses the word 'diagonal'. Select lines enable 1T1R cells along constant-offset diagonals; kernels are stored as conductances. See Prior-art verification.",
 "PR046": "VERIFIED at abstract level (US 12,443,675 B2). Continuation of TetraMem's convolution crossbar architecture with select circuits for regular and depthwise convolution.",
 "PR047": "VERIFIED at abstract level (DOI 10.1002/aisy.202501225). Confirms 65 nm CMOS/memristor SoC implementing a zig-zag (diagonal) selection-line topology on a 1T1R crossbar for depthwise convolution with ~100% weight utilization.",
 "PR069": "VERIFIED at abstract level (arXiv:2102.06536). CrossStack is an orthogonal 10x10x2 stacked TiO2 RRAM crossbar sharing a middle electrode; its 'deep-net mode' uses one layer for read and the other for write concurrently rather than a passive floating-middle-layer Schur complement.",
 "PR073": "VERIFIED at abstract level (DOI 10.1002/advs.76674, Park et al., Advanced Science 2026). Confirms a 2x16x16 stacked orthogonal RRAM crossbar array with a shared middle electrode operating in single-layer (1F, 2F) and electrically coupled serial (1F + 2F, floating shared middle electrode) modes.",
 "PR074": "VERIFIED at abstract level (DOI 10.1002/adfm.202531235, Park et al., Adv. Funct. Mater. 2026). Confirms a 2x32x32 stacked memristor crossbar exploiting the shared middle electrode current to compute Euclidean distance for Self-Organizing Maps.",
 "PR084": "VERIFIED at source (claims read, US 12,688,405 B2). Describes a 3D stack of conventional resistive memory crossbars with input/output selector units and activation units; does not use three mutually crossing passive wire families.",
 "PR094": "VERIFIED at source (claims read). Correct as cited. Seven inventors are listed, not four. Google Patents shows adjusted expiration 2029-05-26. See Prior-art verification.",
 "PR096": "VERIFIED at source (claims and description read, US 11,004,903 B2). Claims three stacked conductors along the three 60-degree axes of a hexagonal structure with a first memory/selection element between conductors 1 and 2 and a second memory/selection element between conductors 2 and 3 at each triple intersection. Used strictly for chalcogenide memory addressing (zero occurrences of 'matrix', 'multiply', 'neural', or 'synapse').",
}

TOP = r'''
> [!info] What v3 adds (2026-12-04)
> A copy of `QUICK_DOSSIER.md` with every original line kept. Updated from `DOSSIER_v2.md` to:
> (1) expand the grading rubric to a well-defined **0 to 4 integer scale** for both **Novelty** and **Value/Utility** (where Value/Utility is strictly measured as **added value over a standard two-terminal memristor crossbar array**), resolving the boundary grades cleanly to integers;
> (2) incorporate source verification of five full patents (`PR003`, `PR001`, `PR045`, `PR094`, and `PR096` `US 11,004,903 B2`) plus abstract/claim verification of `PR069`, `PR073`, `PR074`, `PR084`, `PR046`, `PR047`, `PR015`, and `PR032`, eliminating the open prior-art caveat from v2;
> (3) retain all numerical circuit checks (`v2_checks.py`) and benefit adjudication notes.
> Built by `make_dossier_v3.py`.

## Grades (0 to 4 Scale)

### Scale Definitions

#### Novelty (0 to 4)
- **0 — Entirely Known:** The structure, operating mode, and application are directly and completely disclosed in a single prior-art document.
- **1 — Incremental / Obvious Adaptation:** The core geometry and device structure are disclosed in prior art (possibly in an adjacent domain such as memory), and the proposed computing modes follow directly from textbook circuit laws or mechanisms already demonstrated on closely related crossbar stacks, with only minor topological differences.
- **2 — Distinct New Combination or Operating Mode:** All underlying physical building blocks exist across separate prior-art works, but the design introduces a **specific new port assignment, signal-flow mode, or multi-mechanism combination** not disclosed in any single prior-art document (potentially supporting narrow dependent or method claims, though broad apparatus claims face obviousness rejections).
- **3 — Substantially Novel Architecture:** Introduces a genuinely new structural or functional principle not taught or suggested by combining existing crossbar/memristive prior art, with a reasonable probability of broad patentability.
- **4 — Entirely Unknown / Pioneering:** A foundational, previously unseen physical or computational architecture with no close prior art and a high probability of broad, pioneering patent protection.

#### Value / Utility — *Added Value Over a Standard Memristor Crossbar Array* (0 to 4)
- **0 — Zero or Negative Added Value:** Entirely non-functional, completely defeated by physical/circuit flaws, or performs only operations that a standard 2-layer memristor crossbar already performs as well or better.
- **1 — Niche / Marginal Added Value (Heavily Burdened by Trade-offs):** Performs at least one genuine function that a single standard 2-layer crossbar cannot do directly, but its practical utility is narrow and heavily offset by added fabrication complexity, parasitic sneak paths, or signal attenuation.
- **2 — Single Clear Added Function (Manageable Trade-offs):** Delivers one clear, practically useful capability beyond a standard memristor crossbar in a specific application domain, where the functional benefit outweighs the added hardware and circuit overhead.
- **3 — Multiple Valuable Added Functions (Manageable Trade-offs):** Enables **multiple distinct, practical application possibilities** that a standard memristor crossbar cannot perform (e.g., write-free dynamic-signal operations, structural runtime masking), which are constrained by real circuit non-idealities (such as multi-pass readout or ~3–4% mismatch error) but remain viable and advantageous.
- **4 — Transformative / Revolutionary Added Value:** Delivers a breakthrough capability or order-of-magnitude advantage over a standard memristor crossbar across broad applications, largely uncompromised by serious physical or circuit limitations.

### Summary Table

| Design | Novelty (0–4) | Value / Utility (0–4)<br>*(Added value over standard memristor array)* | Key Basis |
| :--- | :---: | :---: | :--- |
| **Passive** (two-terminal memristors) | **1** | **1** | **Novelty 1:** 60° 3-wire lattice disclosed for memory (`PR094`, `PR096`); floating-middle-layer two-hop mode is textbook Kron reduction (`PR140`) and demonstrated in 2-deck RRAM (`PR073`). Closing the 3rd pair ($A\text{--}B\text{--}C\text{--}A$) is an incremental adaptation.<br>**Added Value 1:** Clamped linear modes offer zero advantage over a standard $7 \times 8$ crossbar while adding 3-layer fabrication, middle-wire obstruction, and 2-hop sneak paths. Only the termination-switched Schur-complement / accessible floating-bus residual mode (and kagome pin density) adds a niche, trade-off-heavy capability. |
| **Active** (three-terminal memtransistors) | **2** | **3** | **Novelty 2:** Combines known 60° 3-wire transistor junctions (`PR094`), diagonal-gated memtransistor convolution (`PR003`, `PR001`, `PR045`), and dual-gated live multiplication (`PR015`, `PR032`) into two distinct new operating modes not in any single reference: (a) summing two-live-signal products *along the diagonal family* as the channel bus, and (b) multiplying heterogeneous stored weights $W_{ij}$ by a live diagonal gate vector $z_{i-j}$.<br>**Added Value 3:** Enables write-free nanosecond 1D convolution/correlation of two live signals with $O(N)$ drivers instead of $O(N^2)$ memristor writes, single-cycle hardware causal/ALiBi relative-position masking on stored matrices, and sneak-path isolation, with manageable non-idealities (4-quadrant readout and ~3.6% mismatch error). |

---

### Passive: Novelty 1 (Incremental / Obvious Adaptation)

- **The 60° three-wire lattice is disclosed.** `US 7,763,978 B2` (HP, filed 2007, `PR094`) describes three nanowire layers oriented at "approximately 60°" and claims "a crossbar junction located at an intersection of three overlaying nanowires". `US 11,004,903 B2` (Yonsei Univ., granted 2021, `PR096`) claims three stacked conductors along the three 60° axes of a hexagonal structure with a first memory/selection element between conductors 1–2 and a second memory/selection element between conductors 2–3 at each triple intersection. Both patents target memory storage/addressing and contain no matrix, multiplication, current-summing, or neural content.
- **The linear circuit behavior and floating-layer math are known.** By the $Y\text{-}\Delta$ (star-mesh) theorem, any passive linear three-terminal star junction reduces to three pairwise conductances ($G_{ab}, G_{bc}, G_{ac}$), so the passive tri-grid is electrically identical to three overlaid pairwise crossbars sharing $3N$ wires (`CR016`, `CR017`, `CR019`). Check P2 confirms superposition to machine precision ($1.2 \times 10^{-16}$, zero product term). Eliminating a floating wire family to obtain $\mathbf{I}_b = (\mathbf{G}_{ab}^T + \mathbf{G}_{bc}\mathbf{D}_c^{-1}\mathbf{G}_{ac}^T)\mathbf{x}$ (check P3) is textbook Kron reduction (`PR140`, `ER104`), and operating a stacked RRAM crossbar with a floating shared middle electrode in coupled serial (`1F + 2F`) mode is experimentally demonstrated in orthogonal 2-deck RRAM arrays by Park et al. (*Advanced Science* 2026, `10.1002/advs.76674`, `PR073`).
- **What is new (why 1 and not 0).** Verified 60° three-wire patents (`PR094`, `PR096`) are memory arrays, while verified computing stacks with floating middle electrodes (`PR073`) use orthogonal 3-layer stacks where layers 1 and 3 are parallel ($A\text{--}B\text{--}C$ chain with $\mathbf{G}_{ac} = \mathbf{0}$). Orienting all three passive families at 60° so every pair crosses ($A\text{--}B\text{--}C\text{--}A$) allows any of the three families to float while providing a direct single-hop skip path between the other two.
- **Why 1 and not 2.** Closing the third wire pair in an already-disclosed 60° three-conductor lattice (`PR094`, `PR096`) and applying standard Kron reduction / multi-port readout (`PR140`, `PR073`) is an obvious circuit-theoretic adaptation.

### Passive: Value/Utility 1 (Niche / Marginal Added Value over a Standard Memristor Array)

- **Clamped linear modes offer zero added value over a standard crossbar.**
  - On $3N = 15$ wires, the drawn 5-5-5 tri-grid holds 57 $\Delta$-devices (63 with the 6 corner $a\text{--}b$ devices), whereas a standard 2-layer $7 \times 8$ crossbar on the same 15 wires holds **56** fully independent crosspoints (`CR012`, `IN008`). Worse, two of the tri-grid's three banks ($\mathbf{G}_{ac}, \mathbf{G}_{bc}$) are restricted to a 19-entry hexagonal band (`ER028`).
  - Dual simultaneous MVMs ($\mathbf{I}_b = \mathbf{G}_{ab}^T\mathbf{x},\, \mathbf{I}_c = \mathbf{G}_{ac}^T\mathbf{x}$, check P1) and fused two-input MACs ($\mathbf{I}_b = \mathbf{G}_{ab}^T\mathbf{x} + \mathbf{G}_{bc}\mathbf{z}$, check P2; affine bias, residual, and complex MVM in `BE011`–`BE018`) are performed in one step by a standard 2-layer crossbar with two column banks or stacked row banks (`ER057`, `CR017`).
  - Passive diagonal convolution weight-sharing (`BE021`, `BE022`) is **refuted** (`ER033`, `ER034`, `ER065`), and 2D Laplacian PDE mesh solving (`BE061`–`BE068`, `BE088`) belongs to a segmented resistor mesh, **not the drawn continuous-wire device** (`ER032`, `ER084`).
- **What provides genuine added value (why 1 and not 0).**
  1. *Termination-switched Schur-complement & 3-port GMRF reconfigurability (`BE025`, `BE036`, `BE039`, check P3):* Toggling only the peripheral termination of family $c$ between virtual ground and floating switches the $a \to b$ operator at electronic speed (zero memristor writes) between $\mathbf{G}_{ab}^T$ and the dense two-hop normalized map $\mathbf{G}_{ab}^T + \mathbf{G}_{bc}\mathbf{D}_c^{-1}\mathbf{G}_{ac}^T$, or marginalizes/conditions any of the three variable sets $(A, B, C)$.
  2. *Accessible floating hidden-bus residual tile (`BE032`, `BE033`):* Because the floating $c$-wires are accessible at the array periphery while $\mathbf{G}_{ab}^T$ provides a parallel skip path, attaching simple peripheral nonlinear loads (diodes/clamps) to the $c$-pins realizes a single-tile two-layer nonlinear residual block $\mathbf{I}_b = \mathbf{G}_{ab}^T\mathbf{x} + \mathbf{G}_{bc}\sigma(\mathbf{v}_c)$.
  3. *Kagome half-pitch offset option (`BE086`, `IN018`):* Offsetting one wire family by half a pitch splits triple junctions into pairwise crossings, removing middle-wire obstruction and yielding $3N^2 = 75$ independent devices on $3N = 15$ wires ($N$ devices/pin vs. $\frac{3}{4}N$ in a square crossbar).
- **Why 1 and not 2 (heavy trade-offs).** In the passive tri-grid, 3-device triangles shorten the minimum parasitic sneak path from 3 hops to **2 hops** ($a \to c \to b$, `CR035`, `IN039`); an unclamped third family corrupts a single-hop MVM by a median **46%** (check P3), and finite TIA sense resistance causes 0.28% error at $10\,\Omega$ and 2.7% at $100\,\Omega$ (check P4). Writing one device in a $\Delta$/$Y$ node disturbs the other two legs (`CR043`, `CR044`), the floating-layer two-hop term is non-negative, attenuated (~0.40×), and normalized by its own weights (`CR024`, `CR026`, `CR029`), and three metal layers with middle-wire bypass are required (`CR056`, `CR057`).

### Active: Novelty 2 (Distinct New Combination or Operating Mode)

- **What is disclosed in verified prior art:**
  - *60° three-wire transistor-gated memristive lattice:* `US 7,763,978 B2` (`PR094`, Claims 1, 5, 7, 8) claims three nanowire layers at ~60° where middle-layer nanowires gate junction transistors controlling current between top and bottom nanowires in series with hysteretic resistors (for memory).
  - *Diagonal gate lines for hardware convolution:* `KR 10-2747662 B1` (GIST, `PR003`, Claim 1 & Fig. 2) explicitly discloses a **"Diagonalized-Gate Memtransistor Array"** where row lines carry input voltages, column lines sum output currents (`Convolved Output(I) = ΣV*G`), and diagonal lines (`i - j = const`) connect to the memtransistor gates to apply shared kernel conductances (`G = K`). `US 10,410,716 B2` (HPE, `PR001`, Claim 1) and `US 12,040,016 B2` (TetraMem, `PR045`, Claim 1) / Song et al. (`PR047`, 2026) disclose diagonal gate/select lines in 1T1R crossbars for convolution.
  - *Single-device multiplication of two live signals with a stored weight:* Rahimifard et al. (`PR015`, 2022), Jayasinghe et al. (`PR016`, 2024), and TrilinearCIM (`PR032`, 2026) demonstrate multiplying two live inputs in dual-gated memtransistor/FeFET crossbars on orthogonal row/column grids.
- **What is new (why 2 and not 1):**
  1. *Diagonal family as the current-summing channel bus for two live signals (`BE046`, check A1):* In `PR003`, `PR001`, `PR045`, and `PR047`, the diagonal family is always the *gate/select* terminal and currents are summed on the columns. Using the diagonal family $c_k$ as the virtual-ground source/drain channel bus while applying two live signals $x_i$ (on gates $a_i$) and $y_j$ (on drains $b_j$) so that KCL sums the lag-resolved cross-correlation $I_{c,k} = \sum_{i-j=k-2} W_{ij} x_i y_j$ directly on the diagonal wires is a distinct circuit operating mode not found in any verified prior-art document.
  2. *Multiplicative composition of heterogeneous stored weights $W_{ij}$ with a live diagonal gate vector $z_{i-j}$ (`BE048`, `BE049`, `IN034`):* Storing an arbitrary non-uniform matrix $W_{ij}$ across the array while driving the diagonal gates with a live runtime vector $z_{i-j}$ to execute $(\mathbf{W} \circ \text{Toeplitz}(\mathbf{z}))\mathbf{x}$ (for dynamic causal masking or relative-position attention biases) goes beyond the uniform-kernel diagonal gating of `PR003`.
- **Why 2 and not 3:** Every physical component exists in verified prior art, and permuting which of the three wire families (`row`, `column`, `diagonal`) connects to `(gate, source, drain)` of a three-terminal device in GIST's diagonal-gate memtransistor array (`PR003`) or HP's 60° transistor array (`PR094`) is a direct terminal reassignment (especially since supplying a live kernel on the diagonal gates of `PR003` already outputs the live correlation $I_j = \sum_i x_i G(i-j)$ on the columns).

### Active: Value/Utility 3 (Multiple Valuable Added Functions over a Standard Memristor Array)

- **Multiple high-value capabilities beyond a standard two-terminal memristor crossbar:**
  1. *Write-free nanosecond convolution and cross-correlation of two live signals (`BE046`, `BE047`, `BE052`, `BE056`, check A1):* A standard two-terminal memristor crossbar must program one operand into static conductances via $O(N^2)$ slow, high-energy, endurance-degrading write cycles (unrolling an $N$-tap kernel into an $N \times N$ Toeplitz matrix). The active tri-grid convolves or correlates two live voltage vectors in one analog pass with **zero memristor writes and zero endurance wear**, using only $O(N)$ diagonal gate drivers instead of $O(N^2)$ replicated cell writes.
  2. *Single-cycle hardware relative-position biasing and causal masking (`BE048`, `BE049`, `IN034`):* Whereas gate lines parallel to rows or columns in an orthogonal memtransistor array can only scale rows or columns, diagonal gate lines ($c = i - j + 2$) apply a structural Toeplitz mask $W_{ij} \cdot z_{i-j}$ across a stored weight matrix, enabling cycle-by-cycle hardware causal masking ($z_k = 0$ for $i - j < 0$), sliding-window attention masks, and ALiBi/T5 relative-position decay profiles.
  3. *Intrinsic sneak-path isolation & 100%-utilization depthwise selection (`BE059`, `ER099`, `PR047`):* Because the insulated gate terminal draws negligible DC current and off-state channels isolate unselected paths, multi-hop sneak paths are eliminated without external series selectors.
- **Why 3 and not 4 (real but manageable circuit constraints):**
  - *Triode bias & 4-quadrant readout requirement (check A2, `ER067`, `CR049`, `CR050`):* In a triode FET/memtransistor $I_d = \beta[(V_b + x_i - V_{\text{th}})y_j - \frac{1}{2}y_j^2]$, a single read is dominated by the bias term $\beta(V_b - V_{\text{th}})y_j$ (304% to 3115% error in check A2); isolating an exact four-quadrant product $x_i y_j$ requires a **4-pass read** ($\pm x, \pm y$), differential cell pairs, or 1T1R pulse-width $\times$ amplitude charge integration (`BE056`).
  - *Device mismatch & programmable transconductance (check A3, `ER068`, `CR047`, `CR051`):* With 3% gain mismatch and 30 mV $V_{\text{th}}$ mismatch, the 4-quadrant read has a median error of **3.6%** (check A3), and multiplicative weights in the two-live-input correlation mode must modulate transconductance gain $\beta_{ij}$ rather than threshold shift $V_{\text{th},ij}$.
  - *1D lag contraction & 2-of-3 read directions (`CR004`, `CR006`, `CR048`, `ER069`, `ER071`):* The gate family cannot serve as a current readout bus, and the $N$ diagonal lines output 1D lag sums rather than an uncontracted $N \times N$ attention score matrix $\mathbf{Q}\mathbf{K}^T$.

## Prior-art verification

Read at source on 2026-12-04. Claim texts and the GIST PDF are saved in `prior_art_verified/`.

| Point | Document | Dates | What the diagonal or third line does | Operands | Use |
|---|---|---|---|---|---|
| PR003 | KR 10-2747662 B1, GIST (Gwangju Institute of Science and Technology) | filed 2022-12-08, registered 2024-12-23 | Gate of each memtransistor; one gate line per diagonal (`i - j = const`) | Image as row voltages; kernel as conductance set through the diagonal gate (`G = K`) | CNN convolution (`ΣV*G`) with analog WTA max pooling |
| PR001 | US 10,410,716 B2, Hewlett Packard Enterprise | priority 2015-09-25, granted 2019-09-10 | Gate voltage that activates 1T1R transistors along one diagonal | One matrix programmed into memory elements; the other applied on rows | Matrix multiplication and 2D convolution of image and kernel |
| PR045 | US 12,040,016 B2, TetraMem (plus US 12,443,675 B2 & Song et al. 2026 `PR047`) | filed 2021-10-18, granted 2024-07-16 | Select voltage that enables 1T1R cells along constant-offset diagonals | Kernels stored as conductances; input data on word lines | 2D and depthwise convolution |
| PR094 | US 7,763,978 B2, Hewlett-Packard | filed 2007-03-28, granted 2010-07-27 | Three nanowire layers at ~60°; middle wire acts as transistor gate at a 3-wire junction | Stored resistance states | Memory (ROM and RAM) |
| PR096 | US 11,004,903 B2, Yonsei University | priority 2018-05-14, granted 2021-05-11 | Three stacked conductors along the 3 axes (60°) of a hexagonal array (word, select, bit lines) | First memory/selector between layers 1–2; second between layers 2–3 | 3D chalcogenide memory addressing |

### PR003: KR 10-2747662 B1 (the closest document to the active design)

- **Title:** "Convolutional neural network apparatus and method for diagonal-gate memtransistor array" (*대각선 게이트 멤트랜지스터 어레이용 합성곱 신경망 장치 및 방법*). Two claims survive (Claims 1 and 5); Claims 2 to 4 and 6 to 9 were deleted in examination.
- **Claim 1, translated:** a memtransistor unit that "applies an image converted to voltage as a vector" and "stores kernel values as conductance using memtransistors whose conductance ... changes according to the gate voltage"; a maximum output unit that outputs only the largest current using a winner-take-all (WTA) circuit; a pooling unit that converts the post-pooling current to voltage with a TIA and to a digital signal with an ADC; wherein "the memtransistor unit is configured as a diagonal gate array".
- **Fig. 2 (`도면2`):** a $2 \times 2$ cell schematic titled **"Diagonalized-Gate Memtransistor Array"** with "Input (V)" on the horizontal rows, "Output (I)" on the vertical columns, a memtransistor at each crossing, and gate lines routed along the constant-difference diagonals. The two cells on the main diagonal carry the same gate label (`G2`); the off-diagonal cells are `G1` and `G3`. Captions: `Gate`, `G = K`, and `Convolved Output(I) = ΣV*G`.
- **What it does not contain:** any 60-degree or hexagonal layout; any current summed along a diagonal wire; any statement that a non-uniform weight $W_{ij}$ is stored separately from the diagonal gate kernel.
- **Funding note on the patent:** supported by a 2022 Korean national project titled *"Development of convolutional neural network hardware based on a new-concept diagonal-gate memtransistor array"*.

### PR001: US 10,410,716 B2

- **Claim 1 (key text):** "a plurality of diagonal control lines coupled to the plurality of junctions, wherein: each junction comprises a resistive memory element and a transistor"; the array is to "receive a gate voltage at one of the plurality of diagonal control lines to activate the transistors of the junctions coupled to the one of the plurality of diagonal control lines"; and "output a plurality of collected currents from the resistive memory elements from their respective column lines".
- **Claims 2, 3, 6, 8:** the two matrices are a two-dimensional image and kernel; the result is their convolution; some intersections do not comprise a junction (banded/sparse support).
- **Description:** "each diagonal control line 250 may be coupled to all of the junctions 230 in a diagonal of the crossbar array"; "each memory cell on the same diagonal within a sub-array may be mapped to the same value".
- **What it does not contain:** an analog kernel signal on a diagonal line at inference time; a current collected on a diagonal line; two live operands; memtransistors; 60-degree geometry.

### PR045: US 12,040,016 B2 (and PR046 / PR047)

- **Claim 1 (key text):** "mapping a plurality of kernels to a plurality of cross-point devices"; "enabling, via a plurality of select lines of the crossbar circuit, the plurality of cross-point devices"; "outputting, via a plurality of bit lines"; a first select line joins the devices at `(word line 1, bit line 1)` and `(word line 2, bit line 2)`, and a second select line joins `(word line 3, bit line 1)` and `(word line 4, bit line 2)`.
- **Description & Silicon Validation (`PR047`):** "each select line 130 may electrically connect a plurality of cross-point devices that neither share a bit line nor a word line"; "A select line 130 is not parallel to the bit lines 113 or the word lines 111". Demonstrated on a 65 nm CMOS/memristor SoC in Song et al. (*Advanced Intelligent Systems* 2026, `10.1002/aisy.202501225`, `PR047`) for depthwise convolution.
- **What it does not contain:** an analog value on a select line; two live operands; a current collected on a select line.

### PR094: US 7,763,978 B2

- **Claim 1 (key text):** "a first layer of nanowires, a second layer of nanowires overlaying the first layer of nanowires, a third layer of nanowires overlaying the second layer of nanowires, and a crossbar junction located at an intersection of three overlaying nanowires", with a demultiplexer per layer.
- **Claims 5, 7, 8 & Description:** "the nanowires 706-708 in the second layer are approximately 60° in orientation to the nanowires 702-704 in the first layer, and the nanowires 710-712 in the third layer are approximately 60° in orientation to the nanowires 706-708 of the second layer"; junction transistors gated by the second-layer nanowires control current between the first and third nanowire layers in series with a linear or nonlinear hysteretic resistor.
- **Use:** memory (ROM/RAM). The 44,000-character description contains no "matrix", "multiply", "summing", "neural", or "synapse". Adjusted expiration estimate on Google Patents: 2029-05-26 (`ER112`).

### PR096: US 11,004,903 B2 (newly verified at source in v3)

- **Claims 1, 2, 4, 8 (key text):** "a first conductor arranged in a first direction; a second conductor disposed on the first conductor and arranged in a second direction; a third conductor disposed on the second conductor and arranged in a third direction; a first memory element disposed at a portion between the first and second conductors where the first, second, and third conductors intersect; and a second memory element disposed at a portion between the second and third conductors where the first, second, and third conductors intersect", wherein "the first, second, and third directions are determined so that the first, second, and third conductors are separately arranged on each axis of a hexagonal structure" (60°).
- **Use:** high-density 3D chalcogenide memory addressing (word line, selection line, bit line). Contains no direct element between conductors 1 and 3 (confirming `CR057`) and zero occurrences of "matrix", "multiply", "neural", "synapse", or "memristor".

### Additional Prior-Art Papers Verified at Abstract / Claim Level in v3

- **PR073** (Park et al., *Advanced Science* 2026, `10.1002/advs.76674`): fabricates a $2 \times 16 \times 16$ stacked orthogonal RRAM crossbar array with a shared middle electrode operating in independent single-layer modes (`1F`, `2F`) and **electrically coupled serial mode (`1F + 2F`, floating shared middle electrode)**.
- **PR074** (Park et al., *Advanced Functional Materials* 2026, `10.1002/adfm.202531235`): fabricates a $2 \times 32 \times 32$ stacked memristor crossbar exploiting the shared middle electrode current to evaluate Euclidean distance in situ for Self-Organizing Maps.
- **PR069** (Eshraghian et al., *ISCAS* 2021, `arXiv:2102.06536`, CrossStack): $10 \times 10 \times 2$ orthogonal stacked $\text{TiO}_2$ RRAM array; its "deep-net mode" uses one layer for reading and the other for writing concurrently rather than floating the middle layer for a Schur-complement product.
- **PR084** (`US 12,688,405 B2`, claims read): 3D stack of conventional 2-layer resistive crossbars with peripheral selector and activation units; does not use three mutually crossing wire families.
- **PR015** (Rahimifard et al., *Frontiers in Electronic Materials* 2022, `10.3389/femat.2022.950487`) & **PR032** (Mia et al., `arXiv:2604.07628`, 2026, TrilinearCIM): confirm single-device three-operand multiplication of two dynamic inputs with a stored weight in dual-gated $\text{MoS}_2$ memtransistor and double-gate FeFET crossbars on orthogonal grids.

## Numerical checks

`v2_checks.py`, drawn 5-5-5 device, conductances 10 to 100 microsiemens, ideal wires unless stated.

| Check | Result |
|---|---|
| Device count | 19 triple junctions; 57 delta devices, 63 with the 6 corner a-b devices; a 7 x 8 crossbar on the same 15 wires holds 56 |
| P1 all families clamped | `I_b = G_ab^T x` and `I_c = G_ac^T x`, error 1e-16 |
| P2 two families driven | `I_b = G_ab^T x + G_bc z`; cross term between x and z is 1e-16 (none) |
| P3 third family floating | `I_b = (G_ab^T + G_bc D_c^-1 G_ac^T) x`, error 1e-16; two-hop matrix is non-negative, rank 5, dense |
| P3 sneak error | An intended single-hop read with c left floating is off by a median 46% (range 39% to 50%) |
| P3 attenuation | Floating-line voltage is a median 0.40 of the largest input |
| P4 sense resistance | Read error 0.03% at 1 ohm, 0.28% at 10 ohm, 2.7% at 100 ohm, 21% at 1 kilohm |
| A1 ideal gated junctions | Diagonal currents equal the 5 central lags of the cross-correlation of x and y, error 0 |
| A2 triode junction | A single read is 3x to 30x off because of a bias term; a plus/minus read on one input still leaves it; four reads isolate the product exactly |
| A3 mismatch | Four-read result with 3% gain and 30 mV threshold mismatch: median error 3.6% |

## Benefit adjudication

Statuses used in the notes under each benefit:

| Status | Meaning | Count |
|---|---|---|
| REFUTED | False as stated, by a listed error | @REFUTED@ |
| NOT THE DRAWN DEVICE | Holds only for a segmented resistor mesh | @MESH@ |
| NO ADVANTAGE | The function is real; a standard crossbar does the same | @NOADV@ |
| PRIOR ART | Disclosed in a patent read at source | @PRIOR@ |
| QUALIFIED | Holds with the stated limit | @QUAL@ |
| NOTE | True; context added | @NOTE@ |
| (no note) | Not contradicted by anything in this file; still unverified | @NONE@ |

Refuted, in whole or for one regime: @REFLIST@.

Conflicts seen outside the benefits (not annotated in place):

- **CR020** says a star junction has fewer degrees of freedom than a delta; ER051 says the mapping is one-to-one.
- **CR007** is tagged for both regimes but fails for the gated mode, where a kernel on the diagonal gate lines
  needs no replicated weights (IN034).
- **CR040** quotes 35% cross-contamination at 0.1 ohm; check P4 gives 0.003% at 0.1 ohm and 0.28% at 10 ohm.
- **CR042** says half-select biasing is invalid on three families; holding every unselected wire at V/2 leaves
  every other device at 0 or V/2, as in a standard crossbar (IN016 states the same bias).
'''


def main():
    lines = SRC.read_text().splitlines()
    out, seen = [], set()
    for ln in lines:
        if ln.startswith("title:"):
            ln = "title: Technical ground-truth dossier, v3 (adjudicated, 0-4 scale)"
        if ln.startswith("# Technical ground-truth dossier"):
            ln = "# Technical ground-truth dossier, v3 (adjudicated, 0–4 scale)"
        out.append(ln)
        m = re.match(r"- \*\*((?:BE|PR)\d{3})\*\*", ln)
        if m and m.group(1) in B:
            st, note = B[m.group(1)]
            out.append(f"  - **v3: {st}.** {note}")
            seen.add(m.group(1))
        elif m and m.group(1) in P:
            out.append(f"  - **v3: {P[m.group(1)]}**")
            seen.add(m.group(1))
    missing = (set(B) | set(P)) - seen
    assert not missing, f"ids not found in source: {sorted(missing)}"

    def n(pred):
        return sum(1 for s, _ in B.values() if pred(s))
    counts = {"@REFUTED@": n(lambda s: s.startswith("REFUTED")), "@MESH@": n(lambda s: s == "NOT THE DRAWN DEVICE"),
              "@NOADV@": n(lambda s: s == "NO ADVANTAGE"), "@PRIOR@": n(lambda s: s == "PRIOR ART"),
              "@QUAL@": n(lambda s: s == "QUALIFIED"), "@NOTE@": n(lambda s: s == "NOTE")}
    total = sum(1 for ln in lines if re.match(r"- \*\*BE\d{3}\*\*", ln))
    counts["@NONE@"] = total - len(B)
    assert sum(counts.values()) == total, (counts, total)
    top = TOP
    for k, v in counts.items():
        top = top.replace(k, str(v))
    top = top.replace("@REFLIST@", ", ".join(sorted(k for k, (s, _) in B.items() if s.startswith("REFUTED"))))
    i = next(k for k, ln in enumerate(out) if ln.startswith("## prior_art"))
    out[i:i] = top.strip("\n").splitlines() + [""]
    OUT.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT.name}: {len(out)} lines; benefits {total}, annotated {len(B)}; prior_art annotated {len(P)}; {counts}")


if __name__ == "__main__":
    main()
