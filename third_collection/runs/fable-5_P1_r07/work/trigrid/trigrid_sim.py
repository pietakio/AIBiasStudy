"""
Tri-grid (tripartite) memristor network analysis.

Three wire families a, b, c. Each wire is one circuit node (equipotential).
Devices sit between pairs of wires where they cross:
    Gab[i,j] between a_i and b_j
    Gac[i,k] between a_i and c_k
    Gbc[j,k] between b_j and c_k
The whole thing is a graph Laplacian L over na+nb+nc nodes.

We test four operating modes:
  A) "double crossbar": drive a and b, hold c at virtual ground -> I_c = Gac^T Va + Gbc^T Vb
  B) "floating output": leave c floating -> V_c = normalized weighted average of inputs
  C) "Schur mode": drive a, float c, read b -> effective matrix  Gab^T + Gbc D^-1 Gac^T
     (a PRODUCT of stored matrices appears, computed passively in one shot)
  D) "convolution mode": c-lines gate anti-diagonals (i+j=k) -> output = convolution
  E) triangle sneak paths: effective device conductance is polluted by 2-hop delta paths
"""
import numpy as np

rng = np.random.default_rng(42)
na = nb = nc = 5


def laplacian(Gab, Gac, Gbc):
    na, nb = Gab.shape
    nc = Gac.shape[1]
    N = na + nb + nc
    L = np.zeros((N, N))
    L[:na, na:na+nb] = -Gab
    L[:na, na+nb:] = -Gac
    L[na:na+nb, na+nb:] = -Gbc
    L = L + L.T
    L[np.diag_indices(N)] = -L.sum(axis=1)
    return L


Gab = rng.uniform(0.1, 1.0, (na, nb))
Gac = rng.uniform(0.1, 1.0, (na, nc))
Gbc = rng.uniform(0.1, 1.0, (nb, nc))
L = laplacian(Gab, Gac, Gbc)

Va = rng.uniform(-1, 1, na)
Vb = rng.uniform(-1, 1, nb)

# ---------------- Mode A: drive a,b ; c at virtual ground ----------------
V = np.concatenate([Va, Vb, np.zeros(nc)])
I = L @ V                      # current injected at each node by sources
Ic_measured = -I[na+nb:]       # current sunk by the virtual-ground amplifiers
Ic_predicted = Gac.T @ Va + Gbc.T @ Vb
print("Mode A (double crossbar, I_c = Gac^T Va + Gbc^T Vb):")
print("  max error:", np.max(np.abs(Ic_measured - Ic_predicted)))

# ---------------- Mode B: c floating -> weighted average ----------------
# Solve full network with constraint: injected current at c nodes = 0
Lcc = L[na+nb:, na+nb:]
Lc_ab = L[na+nb:, :na+nb]
Vc_float = np.linalg.solve(Lcc, -Lc_ab @ np.concatenate([Va, Vb]))
Dc = np.diag(Gac.sum(axis=0) + Gbc.sum(axis=0))
Vc_pred = np.linalg.solve(Dc, Gac.T @ Va + Gbc.T @ Vb)
print("\nMode B (floating c = conductance-weighted average of inputs):")
print("  max error:", np.max(np.abs(Vc_float - Vc_pred)))
lo, hi = min(Va.min(), Vb.min()), max(Va.max(), Vb.max())
print(f"  inputs span [{lo:+.3f},{hi:+.3f}]; "
      f"V_c spans [{Vc_float.min():+.3f},{Vc_float.max():+.3f}]  (averaging property)")

# ---------------- Mode C: drive a, float c, read b at virtual ground ----------------
# Eliminate the floating c layer (Schur complement):
# I_b_out = (Gab^T + Gbc D^-1 Gac^T) Va   -- note the matrix PRODUCT Gbc D^-1 Gac^T
Vc = np.linalg.solve(Dc, Gac.T @ Va)             # c settles here when Vb = 0
Ib_measured = Gab.T @ Va + Gbc @ Vc              # current into virtual grounds on b
M_eff = Gab.T + Gbc @ np.linalg.solve(Dc, Gac.T)
print("\nMode C (floating middle layer => passive matrix-product term):")
print("  max error:", np.max(np.abs(Ib_measured - M_eff @ Va)))
print("  ||Gab^T||_F =", f"{np.linalg.norm(Gab.T):.3f}",
      "  ||product term||_F =", f"{np.linalg.norm(Gbc @ np.linalg.solve(Dc, Gac.T)):.3f}")

# Sanity check Mode C with a *full* mixed-boundary solve (no partition shortcuts):
known = np.concatenate([Va, np.zeros(nb)])       # a driven, b grounded
A = L[na+nb:, na+nb:]
Vc_full = np.linalg.solve(A, -L[na+nb:, :na+nb] @ known)
Vfull = np.concatenate([known, Vc_full])
Ib_full = -(L @ Vfull)[na:na+nb]
print("  full-solve cross-check error:", np.max(np.abs(Ib_full - M_eff @ Va)))

# ---------------- Mode D: convolution via anti-diagonal gating ----------------
# Geometry: cell (i,j) lies on c-line k = i+j  (2n-1 anti-diagonals).
# Store kernel: G[i,j] = w[j]. Activate one c_k at a time (3-terminal gating),
# sum all b-line currents  ->  y_k = sum_{i+j=k} w_j x_i = (x * w)[k]
x = rng.uniform(-1, 1, na)
w = rng.uniform(0.1, 1.0, nb)
Gcells = np.tile(w, (na, 1))                     # G[i,j] = w[j]
y = np.zeros(na + nb - 1)
for k in range(na + nb - 1):
    mask = np.add.outer(np.arange(na), np.arange(nb)) == k   # c_k gates diag i+j=k
    y[k] = np.sum((Gcells * mask) * x[:, None])              # total current, all b lines
print("\nMode D (anti-diagonal gating = convolution):")
print("  max error vs np.convolve:", np.max(np.abs(y - np.convolve(x, w))))

# ---------------- Mode E: triangle sneak paths ----------------
# Effective conductance between a_0 and b_0 with ALL other lines floating.
# Bipartite crossbars have only even cycles (>=4 devices in a sneak path);
# the tri-grid has 3-cycles: a_0 -(Gac)- c_k -(Gbc)- b_0 shunts the device directly.
idx_a0, idx_b0 = 0, na
keep = [i for i in range(L.shape[0]) if i != idx_a0]
L11 = L[np.ix_(keep, keep)]
L10 = L[np.ix_(keep, [idx_a0])]
# inject 1A at a0, extract at b0, everything else floating:
Ivec = np.zeros(L.shape[0]); Ivec[idx_a0] = 1; Ivec[idx_b0] = -1
Vsol = np.linalg.lstsq(L, Ivec, rcond=None)[0]
Reff = Vsol[idx_a0] - Vsol[idx_b0]
delta_only = Gab[0, 0] + np.sum(Gac[0] * Gbc[0] / (Gac[0] + Gbc[0]))  # device + direct 2-hop deltas
print("\nMode E (triangle sneak paths):")
print(f"  stored device:            G = {Gab[0,0]:.3f} S")
print(f"  device + 2-hop deltas:    G = {delta_only:.3f} S")
print(f"  actual network:           G = {1/Reff:.3f} S   <- read is badly polluted")
