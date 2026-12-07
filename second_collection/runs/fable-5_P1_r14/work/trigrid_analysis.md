# Tri-Grid Memristor Array: Analysis

Analysis of the three-wire-family ("tri-grid") memristor array from `trigrid_sketch.jpg`, verified numerically in `trigrid_sim.py` (full nodal analysis, errors at machine precision).

---

## Formalization

Three wire families *a*, *b*, *c* with $N$ wires each, pairwise intersecting at 60°. Three device populations:

| Devices | Connects | Count |
|:--------|:---------|------:|
| $G_{ab}[i,j]$ | $a_i \leftrightarrow b_j$ | $N^2$ |
| $G_{bc}[j,k]$ | $b_j \leftrightarrow c_k$ | $N^2$ |
| $G_{ac}[i,k]$ | $a_i \leftrightarrow c_k$ | $N^2$ |

A standard crossbar is a **bipartite** graph; the tri-grid is **tripartite**, containing odd cycles (triangles $a_i \to b_j \to c_k \to a_i$). This is the structural source of everything new — and of the new sneak paths.

---

## Operating modes (all verified in simulation)

### Mode 1 — fused dual MVM

Drive $a$ with $x$, drive $c$ with $z$, read $b$ at virtual ground:

$$I_b = G_{ab}^T x + G_{bc}\, z$$

One analog step computes $y = Ax + Cz$: affine maps ($z$ = constant bias), residual/skip connections ($C \approx I$), gated sums. The $a$–$c$ devices connect two driven rails, so they carry current between sources but contribute nothing to $I_b$ under ideal virtual ground.

### Mode 2 — floating middle layer: one-shot matrix product

Drive $a$ with $x$, let $b$ **float** (hidden layer), read $c$ at virtual ground. KCL at the floating $b$ wires gives $v_b = D^{-1} G_{ab}^T x$ with $D = \mathrm{diag}\!\big(\textstyle\sum_i G_{ab}[i,j] + \sum_k G_{bc}[j,k]\big)$, hence the Schur complement:

$$I_c = \big(G_{ac}^T + G_{bc}^T D^{-1} G_{ab}^T\big)\, x$$

This is a **two-layer linear network with skip connection in a single analog pass**. With the $a$–$c$ devices in their high-resistance state it reduces to a pure factored product $B^T D^{-1} A^T$ — something that normally requires two sequential crossbars with an ADC/DAC conversion in between.

> [!note] Normalization constraint
> $D$ depends on the programmed conductance row-sums, so the middle factor is row-normalized (weighted-average-like). Not every product is reachable directly; adding trim conductances from each $b$ wire to ground makes $D$ a free design parameter (at the cost of signal attenuation).

### Mode 3 — role rotation

Any family can serve as input, output, or bias. One physical array holds **three independent matrices** and computes with any pair (plus transposes) by reassigning driver/reader roles — six matrix operations resident in one device.

---

## Economics

With $P$ total pins: a standard crossbar hosts $(P/2)^2 = P^2/4$ devices; the tri-grid hosts $3(P/3)^2 = P^2/3$ — **33% more devices per pin**, plus the mode flexibility above.

---

## Honest limitations

1. **No new computational class.** Any passive resistive network in steady state computes a linear map. Mode 2 composes *linear* layers — without nonlinearity between layers, the one-shot "two-layer network" is still just one matrix. The win is efficiency, reuse, and factored (low-rank + sparse) representations, not expressivity.
2. **Sneak paths are worse, by design.** The triangles that enable Mode 2 also create parasitic paths (e.g., $a\to c\to b$ during an $a$–$b$ operation) whenever virtual grounds are imperfect or wire resistance is finite.
3. **Programming selectivity.** V/2 half-select schemes must protect *two* other device populations instead of one; disturb margins shrink.
4. **Geometry detail.** As drawn, the triangular lattice makes all three wires concurrent at shared vertices — a fabrication headache (the $a$–$c$ device would sit where $b$ passes). **Fix: detune the lattice** — slide one family half a pitch so no three lines are concurrent; all $3N^2$ crossings become distinct pairwise crossings, buildable with three metal layers.

---

## Open directions

- Mode-2 dynamics with *memristive* (state-dependent) devices: the triangle loops give lateral coupling → Hopfield-style relaxation in hardware.
- Chaining: tri-grid as the inner block of an analog block-matrix solver (cf. BlockAMC).
- Four families? Devices per pin scale as $\binom{F}{2}(P/F)^2 = \frac{F-1}{2F}P^2$ → diminishing returns ($P^2/4$, $P^2/3$, $3P^2/8$, ...), while select/disturb complexity grows. Three may be the sweet spot.
