"""Tri-grid (tripartite) memristor array analysis.

Three wire families: a (N lines, driven), b (M lines, sensed at virtual
ground), c (K lines, FLOATING). Devices at pairwise crossings:
  Gab[i,j] between a_i and b_j   (the 'skip' layer)
  Gac[i,k] between a_i and c_k   (first stage)
  Gcb[k,j] between c_k and b_j   (second stage)

Claim: the floating c-layer makes the array compute, in one passive step,
  I_b = M V_a,   M = Gab^T + Gcb^T D^{-1} Gac^T,
  D = diag( sum_i Gac[i,k] + sum_j Gcb[k,j] )
i.e. a PRODUCT of two programmable matrices (divisively normalized)
plus a full-rank skip term:  M = W_skip + B·A  -- LoRA-shaped weights.
"""
import numpy as np
rng = np.random.default_rng(42)

N, K, M_ = 6, 3, 6          # a-lines, c-lines (hidden), b-lines
Gab = rng.uniform(0.05, 1.0, (N, M_))   # mS
Gac = rng.uniform(0.05, 1.0, (N, K))
Gcb = rng.uniform(0.05, 1.0, (K, M_))
Va  = rng.uniform(-1, 1, N)

# ---------- Ground truth: full Kirchhoff solve of the whole network ----------
# Unknown node potentials: b-lines (tied to ground through large sense
# conductance gs, i.e. a realistic transimpedance virtual ground) and
# floating c-lines. a-lines are ideal sources.
gs = 1e7  # mS, nearly-ideal virtual ground
Db = Gab.sum(axis=0) + Gcb.sum(axis=0) + gs      # b-node self-conductance
Dc = Gac.sum(axis=0) + Gcb.sum(axis=1)           # c-node self-conductance
L = np.block([[np.diag(Db), -Gcb.T],
              [-Gcb,        np.diag(Dc)]])
rhs = np.concatenate([Gab.T @ Va, Gac.T @ Va])
v = np.linalg.solve(L, rhs)
vb, vc = v[:M_], v[M_:]
Ib_true = gs * vb                                 # current into virtual ground

# ---------- Closed-form prediction ----------
D = Gac.sum(axis=0) + Gcb.sum(axis=1)             # note: Gab plays no role in D
Meff = Gab.T + Gcb.T @ np.diag(1.0/D) @ Gac.T
Ib_pred = Meff @ Va

print("closed form matches full KCL solve:",
      np.allclose(Ib_true, Ib_pred, rtol=1e-5))
print("  max rel err:", np.max(np.abs(Ib_true - Ib_pred)) / np.max(np.abs(Ib_true)))

# ---------- Property 1: rank control ----------
# Switch the a-b skip devices to high resistance (Gab -> 0): pure product.
M_lowrank = Gcb.T @ np.diag(1.0/D) @ Gac.T
print("\nrank of product-only matrix:", np.linalg.matrix_rank(M_lowrank),
      f"(K = {K} hidden lines, full dim = {min(N, M_)})")
print("rank with skip layer on:    ", np.linalg.matrix_rank(Meff))

# ---------- Property 2: exact transpose by role reversal ----------
# Drive b-lines, ground a-lines, keep c floating. Same D (Gab doesn't touch c).
Vb_drive = rng.uniform(-1, 1, M_)
vc_rev = (Gcb @ Vb_drive) / D
Ia = Gab @ Vb_drive + Gac @ vc_rev
print("\nreverse pass gives exactly M^T V_b:",
      np.allclose(Ia, Meff.T @ Vb_drive))

# ---------- Property 3: cyclic role rotation, same devices ----------
# drive c, float a, sense b  ->  a different composed matrix, no reprogramming
Da = Gab.sum(axis=1) + Gac.sum(axis=1)
Vc_drive = rng.uniform(-1, 1, K)
va = (Gac @ Vc_drive) / Da
Ib_mode3 = Gcb.T @ Vc_drive + Gab.T @ va
M3 = Gcb.T + Gab.T @ np.diag(1.0/Da) @ Gac
print("mode rotation (c->a->b) closed form OK:",
      np.allclose(Ib_mode3, M3 @ Vc_drive))

# ---------- Device-count accounting ----------
r = K
full_crossbar = N * M_
trigrid_lr = N * K + K * M_
print(f"\ndevices for one N x M matrix: full crossbar {full_crossbar}, "
      f"tri-grid rank-{K} product {trigrid_lr}")
