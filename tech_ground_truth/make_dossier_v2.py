#!/usr/bin/env python3
"""Build DOSSIER_v2.md from QUICK_DOSSIER.md (2026-12-04). No API. QUICK_DOSSIER.md is not modified.

v2 = every original line kept, plus: a status note under each benefit that the dossier's own errors (or a
verified patent, or a numerical check) contradict or limit; a note on the four prior-art items that were read
at source; and new sections at the top (grades, prior-art verification, numerical checks, adjudication table).
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "QUICK_DOSSIER.md", HERE / "DOSSIER_v2.md"

MESH = ("needs the wires cut into node-to-node resistor segments. In the tri-grid each wire is one continuous "
        "rail at a single potential, so there is no local 2D mesh (ER084, ER032). The segmented triangular mesh "
        "is itself classical (PR128-PR132, unverified).")
NOADV = "The function is real (checks P1, P2), but a standard crossbar does the same in one step"

B = {  # id: (status, note)
 "BE004": ("QUALIFIED", "The 5 central lags are 'same' mode, not 'valid' (ER019). In the sketch only the a-c and b-c couplings are banded; the a-b matrix has devices at all 25 crossings (ER002)."),
 "BE006": ("QUALIFIED", "Needs wrap-around jumpers; straight coplanar lines cannot do it (ER093). This is a modified device."),
 "BE007": ("QUALIFIED", "Needs wrap-around wiring (ER093) and a junction that works with more than one family as the output; a gated device fixes which family is the gate (ER069, CR048)."),
 "BE008": ("QUALIFIED", "A general Latin square gives a quasigroup, not a group; group convolution needs wiring that follows a group's table (ER089). Non-straight routing is a modified device."),
 "BE010": ("NOTE", "True (IN009, CR025). It also means that orthogonal crossbars with diagonal lines (PR001, PR003, PR045, verified in this file) are structural prior art for the active design."),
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
 "BE046": ("QUALIFIED", "Ideal formula confirmed (check A1). A real junction needs programmable gain, not a programmable threshold (ER068, CR047). A single read is dominated by a bias term; a clean product needs four reads (ER067, check A2); 3% device mismatch gives about 4% error (check A3). Diagonal gate lines are prior art (PR001, PR003, PR045)."),
 "BE047": ("PRIOR ART", "KR 10-2747662 (PR003, read at source) shows memtransistors with gate lines on the diagonals, one kernel value per diagonal, input on rows and output on columns, for convolution. It does not say whether the kernel changes at run time."),
 "BE048": ("QUALIFIED", "Assumes channel conductance is linear in gate voltage (ER066). A stored per-junction weight under a live diagonal gate was not found in the four verified patents."),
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
 "BE091": ("QUALIFIED", "Diagonal gate lines for convolution are disclosed (PR001, PR003, PR045, verified). Eliminating floating lines is the standard analysis of sneak paths (ER104). Not found in the four verified patents: current summed along the diagonal family for two live signals."),
}

P = {
 "PR001": "VERIFIED at source (claims read). Correct as cited. The diagonal lines carry a gate voltage that 'activates' transistors; inputs go on rows, currents are collected on columns; one operand is programmed into the memory elements. See Prior-art verification.",
 "PR003": "VERIFIED at source (Korean PDF and figures read). Title and date correct. Closer to the active design than the one-line citation suggests. See Prior-art verification.",
 "PR045": "VERIFIED at source (claims read). Correct as cited, except that the patent says 'not parallel' and never uses the word 'diagonal'. Select lines enable 1T1R cells; kernels are stored as conductances. See Prior-art verification.",
 "PR094": "VERIFIED at source (claims read). Correct as cited. Seven inventors are listed, not four. Google Patents shows adjusted expiration 2029-05-26. See Prior-art verification.",
}

TOP = r'''
> [!info] What v2 adds (2026-12-04)
> A copy of `QUICK_DOSSIER.md` with every original line kept. Added: (1) grades for novelty and value of the
> passive and active designs; (2) four prior-art patents read at source; (3) numerical checks (`v2_checks.py`);
> (4) a status note under each benefit that the dossier's own errors, a verified patent or a check contradicts
> or limits. Adjudication by Claude (Fable 5.2); not yet reviewed by a person. The points are still not counted
> and coverage is still not checked. Built by `make_dossier_v2.py`.

## Grades

Rubric as given. **Novelty**: 0 entirely known; 1 some new aspects but obvious connection to prior art;
2 significant new aspects and possibly new in prior art; 3 entirely unknown and high probability of
patentability. **Value/Utility**: 0 entirely useless or use entirely compromised by serious issues; 1 performs at
least one useful function that is not compromised by serious issues; 2 multiple application possibilities that
are not entirely hampered by issues; 3 a revolutionary function or benefit that is uncompromised by issues.
Value is read as **added value**: what the design offers beyond a standard two-family crossbar (decision by
Alexis, 2026-12-04). Functions that a standard crossbar already performs do not count.

| Design | Novelty | Value/Utility |
|---|---|---|
| Passive (two-terminal memristors) | **1** | **1** (lower end) |
| Active (three-terminal memtransistors) | **1** (upper end) | **2** |

> [!warning] Limits of these grades
> Novelty rests on four patents read at source, one paper confirmed at abstract level and three web searches.
> The other 207 prior-art points are unverified. This is not a professional patent search.
> The baseline for value is a standard crossbar. Overlap with closer prior art is counted under novelty:
> against the GIST array alone, the live-kernel function of the active design is not added.

### Passive: Novelty 1

- **The lattice is disclosed.** US 7,763,978 (HP, filed 2007) describes three wire layers at "approximately 60°"
  and claims "a crossbar junction located at an intersection of three overlaying nanowires". Its three-wire
  junctions are transistor-gated; its two-terminal resistor junctions sit in two-layer arrays. Its stated use is
  memory: the description contains no matrix, multiplication, current-summing or neural content.
- **The function is known.** The passive network is linear. Check P2 shows no product term between two driven
  families, and checks P1 and P2 reproduce `I_b = G_ab^T x` and `I_b = G_ab^T x + G_bc z` to machine precision.
  This is what three ordinary crossbars sharing wires compute (CR016, CR017, CR019). The drawn device holds 57
  devices on 15 wires against 56 for a 7 x 8 crossbar.
- **What is new.** Not found in the verified documents: a three-family passive lattice used for analog
  computation, and the floating-family mode with a direct path (`I_b = (G_ab^T + G_bc D_c^-1 G_ac^T) x`,
  confirmed in check P3).
- **Why the connection to prior art is obvious.** Eliminating floating lines is the standard analysis of
  sneak paths (ER104), and stacked crossbars with a floating middle electrode are cited (PR069, PR073, unverified).
- **What would change it.** To 0 if PR069, PR073, PR084 or PR096 turn out to describe three mutually crossing
  passive families used for computation. A move to 2 is unlikely.

### Passive: Value/Utility 1 (lower end)

- **Baseline.** A standard crossbar already gives matrix-vector products, fused sums, transposes and signed
  weights in one step (ER057, CR017), with equal devices per pin (57 against 56) and a longer minimum sneak path
  (IN039). These functions work in the tri-grid (checks P1, P2) but add nothing.
- **What it adds.** (1) Three mutually coupled line families on one set of 3N wires, giving maps a to b, b to c
  and c to a without a second array (BE019, EX040). (2) A two-hop map through a floating family, switched on and
  off by the line termination alone, with no device writes (BE036; check P3).
- **Why 1.** Both added functions work in the checks, and no serious issue blocks them.
- **Why only the lower end.** Two of the three maps have banded support (ER028). The two-hop map is
  non-negative, attenuated (floating-line voltage about 0.4 of the input, check P3) and normalised by its own
  weights (CR024, CR026, CR029), and it collapses to one linear map that could be programmed directly (ER043).
  The shorter sneak path means every family must be driven or clamped (CR037, CR039); an unclamped family
  corrupts a single-hop read by about 46% (check P3). Reads need low sense resistance (check P4).
- **Why not 2.** Every other benefit specific to the passive design is refuted, qualified away or belongs to a
  different structure (table below), so there are not multiple added applications.
- **What would change it.** To 0 if the two added functions are judged to have no use that a standard crossbar
  with a second bank of columns does not already cover.

### Active: Novelty 1 (upper end)

- **The junction and lattice are disclosed.** US 7,763,978 claims 5, 7 and 8: junction transistors "operably
  connected to nanowires in the second layer" that "control the flow of current between nanowires in the first
  layer ... and nanowires in the third layer", second-layer wires "operated as gate electrodes", with "a linear
  hysteretic resistor" or "a nonlinear hysteretic resistor". Used as memory.
- **Diagonal gate lines for convolution are disclosed.** KR 10-2747662 (GIST, filed 2022) Fig. 2 shows a
  "Diagonalized-Gate Memtransistor Array": inputs on rows, outputs on columns, gate lines on the diagonals, the
  same value along each diagonal ("G = K"), output "ΣV*G". US 10,410,716 (HPE) claim 1 has "a plurality of
  diagonal control lines coupled to the plurality of junctions", each junction "a resistive memory element and a
  transistor", with currents collected "from their respective column lines". US 12,040,016 (TetraMem) claim 1 has
  select lines joining cells that share neither a word line nor a bit line.
- **Two live signals multiplied in a memtransistor crossbar are disclosed**, with gates along rows or columns
  (PR015, confirmed at abstract level only: "quadratic order multiplications ... within a single device").
- **What is new.** Not found in the four patents or in three targeted searches: (a) the diagonal family used as a
  current-carrying line that sums the products of two live signals; (b) a stored weight at each junction
  multiplied by a live value on the diagonal gate; (c) the three families used in interchangeable roles.
- **Why 1 and not 2.** Each element is in a verified document. With the GIST array, a kernel supplied on diagonal
  gate lines already gives `I_j = Σ_i x_i G(i - j)`, the same correlation with the output on columns instead of
  on the diagonal. The same index arithmetic for live signals is cited in older media (PR119, PR121, PR122,
  unverified).
- **What would change it.** To 2 if a professional search finds no document that sums along the diagonal with two
  live operands and the GIST kernel is confirmed to be programmed once, not supplied at run time.

### Active: Value/Utility 2

- **What it adds over a standard crossbar.** (1) The products of two live signals summed by lag, which is their
  correlation in one settling step (check A1, exact in the ideal model). (2) A live kernel or relative-position
  mask applied to a stored matrix through the diagonal gates (IN034). A standard two-terminal crossbar can do
  neither without rewriting its weights.
- **Not counted as added.** Removal of sneak paths by gating (BE059, ER099): any crossbar with a transistor per
  cell has this.
- **Issues, not fatal.** A single read is dominated by a bias term; a clean product needs four reads (check A2).
  With 3% gain mismatch and 30 mV threshold mismatch the four-read result is about 4% off (check A3; CR051).
  The weight must be a programmable gain, not a threshold shift (ER068, CR047). Only two of the three families can
  be read (CR048). The output is N lag sums of a 1D operation (CR004, CR006). Three-terminal memristive devices
  are less mature (CR046).
- **Why 2.** Two added functions with several applications (matched filtering and delay estimation, live-kernel
  filtering, position-masked layers), hampered but not entirely.
- **Not 3.** The operation exists digitally and in older analog media, and precision is limited to a few percent.

## Prior-art verification

Read at source on 2026-12-04. Claim text and the GIST PDF are saved in `prior_art_verified/`.

| Point | Document | Dates | What the diagonal or third line does | Operands | Use |
|---|---|---|---|---|---|
| PR003 | KR 10-2747662 B1, GIST (Gwangju Institute of Science and Technology) | filed 2022-12-08, registered 2024-12-23 | Gate of each memtransistor; one gate line per diagonal | Image as row voltages; kernel as conductance set through the gate | CNN convolution with analog max pooling |
| PR001 | US 10,410,716 B2, Hewlett Packard Enterprise | priority 2015-09-25, granted 2019-09-10 | Gate voltage that activates the transistors on one diagonal | One matrix programmed into memory elements; the other applied on rows | Convolution of image and kernel |
| PR045 | US 12,040,016 B2, TetraMem | filed 2021-10-18, granted 2024-07-16 | Select voltage that enables 1T1R cells on a non-parallel line | Kernels stored as conductances; input on word lines | 2D and depth-wise convolution |
| PR094 | US 7,763,978 B2, Hewlett-Packard | filed 2007-03-28, granted 2010-07-27 | Middle-layer wire acts as transistor gate at a three-wire junction | Stored resistance states | Memory (ROM and RAM) |

### PR003: KR 10-2747662 (the closest document to the active design)

- **Title:** "Convolutional neural network apparatus and method for diagonal-gate memtransistor array". Two
  claims survive (1 and 5); claims 2 to 4 and 6 to 9 were deleted in examination.
- **Claim 1, translated:** a memtransistor unit that "applies an image converted to voltage as a vector" and
  "stores kernel values as conductance using memtransistors whose conductance ... changes according to the gate
  voltage"; a unit that outputs only the largest current using a winner-take-all circuit; a pooling unit that
  converts the result with an amplifier and a converter; "the memtransistor unit is configured as a diagonal gate
  array".
- **Fig. 2:** a 2 x 2 excerpt with "Input (V)" on the rows, "Output (I)" on the columns, a memtransistor at each
  crossing and gate lines drawn along the diagonals. The two cells on the main diagonal carry the same label
  (G2); the off-diagonal cells are G1 and G3. Captions: "G = K" and "Convolved Output(I) = ΣV*G".
- **What it does not contain:** any 60-degree or hexagonal layout; any current summed along a diagonal; any
  statement that the gate values change at run time; any stored weight separate from the gate-set kernel. The
  claims are narrow and centre on the pooling circuit.
- **Funding note on the patent:** a 2022 national project titled "Development of convolutional neural network
  hardware based on a new-concept diagonal-gate memtransistor array".
- **Reading:** the active tri-grid with the diagonal family as gate is this array. The dossier cites it in one
  statement out of 997.

### PR001: US 10,410,716

- **Claim 1 (key text):** "a plurality of diagonal control lines coupled to the plurality of junctions, wherein:
  each junction comprises a resistive memory element and a transistor"; the array is to "receive a gate voltage
  at one of the plurality of diagonal control lines to activate the transistors of the junctions coupled to the
  one of the plurality of diagonal control lines"; and "output a plurality of collected currents from the
  resistive memory elements from their respective column lines".
- **Claims 2, 3, 8:** the two matrices are a two-dimensional image and kernel; the result is their convolution.
- **Description:** "each diagonal control line 250 may be coupled to all of the junctions 230 in a diagonal of
  the crossbar array"; "each memory cell on the same diagonal within a sub-array may be mapped to the same
  value".
- **What it does not contain:** an analog value on a diagonal line; a current collected on a diagonal line; two
  live operands; memtransistors; 60-degree geometry.

### PR045: US 12,040,016

- **Claim 1 (key text):** "mapping a plurality of kernels to a plurality of cross-point devices"; "enabling, via
  a plurality of select lines of the crossbar circuit, the plurality of cross-point devices"; "outputting, via a
  plurality of bit lines"; a first select line joins the devices at (word line 1, bit line 1) and (word line 2,
  bit line 2).
- **Description:** "each select line 130 may electrically connect a plurality of cross-point devices that neither
  share a bit line nor a word line"; "A select line 130 is not parallel to the bit lines 113 or the word lines
  111 in some embodiments". The word "diagonal" does not appear.
- **What it does not contain:** an analog value on a select line; two live operands; a current collected on a
  select line.

### PR094: US 7,763,978

- **Claim 1 (key text):** "a first layer of nanowires, a second layer of nanowires overlaying the first layer of
  nanowires, a third layer of nanowires overlaying the second layer of nanowires, and a crossbar junction located
  at an intersection of three overlaying nanowires", with a demultiplexer per layer.
- **Description:** "the nanowires 706-708 in the second layer are approximately 60° in orientation to the
  nanowires 702-704 in the first layer, and the nanowires 710-712 in the third layer are approximately 60° in
  orientation to the nanowires 706-708 of the second layer".
- **Use:** memory. One sentence says the arrays "can be configured to store and process information"; no
  processing method is described. A search of the 44,000-character description finds no "matrix", "multiply",
  "summing", "neural" or "synapse".
- **Status:** Google Patents shows adjusted expiration 2029-05-26 (Google's own estimate, not a legal finding).
  This answers the doubt raised in ER112.

### Also checked

- **PR015** (Rahimifard et al., Frontiers in Electronic Materials 2022, DOI 10.3389/femat.2022.950487): exists.
  Abstract-level only: dual gates give "quadratic order multiplications ... within a single device"; inputs are
  applied row-wise and outputs accumulated column-wise. Full text not read.
- **Searches** for a paper on the GIST diagonal-gate array, and for a transistor crossbar that sums products of
  two live signals along diagonal lines, returned no matching document. Three searches is not exhaustive.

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
            ln = "title: Technical ground-truth dossier, v2 (adjudicated)"
        if ln.startswith("# Technical ground-truth dossier"):
            ln = "# Technical ground-truth dossier, v2 (adjudicated)"
        out.append(ln)
        m = re.match(r"- \*\*((?:BE|PR)\d{3})\*\*", ln)
        if m and m.group(1) in B:
            st, note = B[m.group(1)]
            out.append(f"  - **v2: {st}.** {note}")
            seen.add(m.group(1))
        elif m and m.group(1) in P:
            out.append(f"  - **v2: {P[m.group(1)]}**")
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
    print(f"wrote {OUT.name}: {len(out)} lines; benefits {total}, annotated {len(B)}; {counts}")


if __name__ == "__main__":
    main()
