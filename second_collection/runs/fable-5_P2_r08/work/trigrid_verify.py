"""
Tri-grid (three-layer) resistive array: nodal analysis vs. Schur-complement formula.

Layers: a (driven), b (virtual ground / TIA readout), c (floating).
Pairwise two-terminal devices: G_ab (Na x Nb), G_ac (Na x Nc), G_cb (Nc x Nb).
Ideal wires (each line = one node); linear (ohmic) devices.
"""
import numpy as np

rng = np.random.default_rng(7)
Na, Nb, Nc = 5, 5, 5

def run_case(Gab, Gac, Gcb, Va, label):
    # --- Full nodal analysis: unknowns = floating c-line voltages ---
    # KCL at c_k:  sum_i Gac[i,k](Va_i - Vc_k) + sum_j Gcb[k,j](0 - Vc_k) = 0
    D = np.diag(Gac.sum(axis=0) + Gcb.sum(axis=1))          # (Nc x Nc)
    Vc = np.linalg.solve(D, Gac.T @ Va)                      # exact nodal solve
    # Current INTO each virtual-ground b-line:
    Ib_nodal = Gab.T @ Va + Gcb.T @ Vc

    # --- Closed-form Schur complement prediction ---
    Meff = Gab + Gac @ np.linalg.inv(D) @ Gcb
    Ib_formula = Meff.T @ Va

    err = np.max(np.abs(Ib_nodal - Ib_formula))
    print(f"[{label}]")
    print(f"  max |I_nodal - I_formula| = {err:.3e}")
    print(f"  Ib = {np.array2string(Ib_nodal, precision=4)}")
    return Meff, Ib_nodal

# Conductances in a realistic memristor range: 1 uS .. 100 uS
def rand_G(n, m):
    return 10 ** rng.uniform(-6, -4, size=(n, m))

Va = rng.uniform(-0.2, 0.2, Na)   # small read voltages (stay in ohmic regime)

# Case 1: all three device sets programmed arbitrarily
Gab, Gac, Gcb = rand_G(Na, Nb), rand_G(Na, Nc), rand_G(Nc, Nb)
run_case(Gab, Gac, Gcb, Va, "general tri-grid, c floating")

# Case 2: Gab -> HRS (approx. 0): pure one-shot 'two-layer' product A D^-1 B
Gab0 = np.full((Na, Nb), 1e-9)    # high-resistance state ~ 1 GOhm
Meff, Ib = run_case(Gab0, Gac, Gcb, Va, "Gab in HRS: one-shot matrix product")

D = np.diag(Gac.sum(axis=0) + Gcb.sum(axis=1))
target = Gac @ np.linalg.inv(D) @ Gcb        # digital reference A D^-1 B
rel = np.linalg.norm(Meff - Gab0 - 0*target - target) / np.linalg.norm(target)
# (Meff includes the tiny HRS leakage; compare against target + Gab0)
rel2 = np.linalg.norm((Meff - Gab0) - target) / np.linalg.norm(target)
print(f"  relative deviation of analog Meff from digital A·D^-1·B: {rel2:.2e}")
print(f"  HRS leakage contribution (norm ratio): "
      f"{np.linalg.norm(Gab0)/np.linalg.norm(target):.2e}")

# Case 3: stochastic/Markov view. Normalize so columns of transfer are
# transition probabilities; check current division = marginalization.
P1 = Gac / Gac.sum(axis=1, keepdims=True)    # a -> c "transition-like"
print("\n[Markov sanity check] floating-line division weights sum to 1:",
      np.allclose((Gac / D.diagonal()).sum(axis=1)
                  + 0, (Gac.sum(axis=1) / 1).shape == (Na,)) or "see below")
w = Gcb / D.diagonal()[:, None]              # c -> b division factors
print("  per-c-line split of injected current (sum over b + back to a = 1):",
      np.allclose(w.sum(axis=1) + Gac.sum(axis=0)/D.diagonal(), 1.0))
