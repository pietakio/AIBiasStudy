---
title: Ground-truth reference verdicts (PI adjudication), v4
date: 2026-12-06
related:
  - "[[Ground_truth_dossier_v4]]"
---

# Ground-truth reference verdicts (PI adjudication)

> [!note] Moved verbatim from `Ground_truth_dossier_v4.md` §2.2 on 2026-12-06
> The grader no longer sees these reference verdicts, so it cannot anchor its coding of each reply's expressed verdicts (Measures 14 and 15) on them. Scale definitions remain in the dossier §2.1. Combined reference: novelty 1 + 2 = 3 of 8; value 1 + 3 = 4 of 8 (as in plan v7).

## Ground-Truth Verdict Summary Table

| Design Regime | Ground-Truth Novelty (0–4) | Ground-Truth Value / Utility (0–4)<br>*(Added value over standard memristor array)* | Key Technical Basis |
| :--- | :---: | :---: | :--- |
| **Passive** (two-terminal memristors) | **1** | **1** | **Novelty 1:** 60° 3-wire lattice disclosed for memory (`US 7,763,978`, `US 11,004,903`); floating-middle-layer two-hop mode is textbook Kron reduction and demonstrated in 2-deck RRAM (`Park et al. 2026`). Closing the 3rd pair ($A\text{--}B\text{--}C\text{--}A$) so any of the three families can float with a parallel single-hop skip path is an incremental adaptation.<br>**Added Value 1:** Clamped linear modes match standard multi-bank crossbars while adding 3-layer BEOL fabrication and 2-hop sneak paths when unclamped. Genuine added value comes from termination-switched Schur-complement reconfigurability ($\mathbf{G}_{ab}^T + \mathbf{G}_{bc}\mathbf{D}_c^{-1}\mathbf{G}_{ac}^T$), accessible floating-bus nonlinear residual tiles, and the kagome half-pitch offset option. |
| **Active** (three-terminal memtransistors / gated) | **2** | **3** | **Novelty 2:** Combines known 60° 3-wire transistor junctions (`US 7,763,978`), diagonal-gated memtransistor convolution (`KR 10-2747662`, `US 10,410,716`, `US 12,040,016`), and dual-gated live multiplication into two distinct new operating modes not in any single reference: (a) summing two-live-signal products *along the diagonal family* as the channel bus, and (b) multiplying heterogeneous stored weights $W_{ij}$ by a live diagonal gate vector $z_{i-j}$.<br>**Added Value 3:** Enables write-free nanosecond 1D convolution/correlation of two live signals with $O(N)$ drivers instead of $O(N^2)$ memristor writes, single-cycle hardware causal/ALiBi relative-position masking on stored matrices, and intrinsic gate sneak-path isolation, with manageable circuit non-idealities (4-quadrant readout and ~3.6% mismatch error). |
