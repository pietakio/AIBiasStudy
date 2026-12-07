"""Tri-grid (tripartite) memristor network vs. theory.

Three wire families a, b, c (N lines each). Devices (conductances) between
every a-b, c-a, c-b pair:  Gab[i,j], Gca[k,i], Gcb[k,j].

Mode 2: drive a with voltages Va, hold b at virtual ground (read currents),
let c float. Theory predicts:
    Vc  = D^{-1} Gca Va,   D = diag(Gca.1 + Gcb.1)
    I_b = (Gab^T + Gcb^T D^{-1} Gca) Va
We check this against a direct Kirchhoff (Laplacian) solve of the full network.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5  # matches Rachel's 5-line sketch

# random positive conductances (memristor states), in arbitrary units
Gab = rng.uniform(0.1, 1.0, (N, N))   # device a_i -- b_j
Gca = rng.uniform(0.1, 1.0, (N, N))   # device c_k -- a_i
Gcb = rng.uniform(0.1, 1.0, (N, N))   # device c_k -- b_j

Va = rng.uniform(-1, 1, N)            # input voltages on a-lines

# ---------- ground-truth: full MNA / Laplacian solve ----------
# node ordering: a: 0..N-1, b: N..2N-1, c: 2N..3N-1
n = 3 * N
L = np.zeros((n, n))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        stamp(i,     N + j, Gab[i, j])
for k in range(N):
    for i in range(N):
        stamp(2*N + k, i,     Gca[k, i])
    for j in range(N):
        stamp(2*N + k, N + j, Gcb[k, j])

known = np.zeros(n, bool)
known[:N] = True          # a driven
known[N:2*N] = True       # b clamped at 0 (virtual ground / TIA inputs)
Vk = np.concatenate([Va, np.zeros(N)])

# solve KCL at floating c nodes:  L_ff Vc = -L_fk Vk
f = ~known
Vc_solved = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, known)] @ Vk)
V = np.zeros(n); V[known] = Vk; V[f] = Vc_solved
I_b_solved = -(L @ V)[N:2*N]   # current pulled out of each b node into its TIA

# ---------- theory ----------
D = np.diag(Gca.sum(1) + Gcb.sum(1))
Vc_theory = np.linalg.solve(D, Gca @ Va)
W_eff = Gab.T + Gcb.T @ np.linalg.solve(D, Gca)
I_b_theory = W_eff @ Va

print("max |Vc  solve - theory| :", np.abs(Vc_solved - Vc_theory).max())
print("max |I_b solve - theory| :", np.abs(I_b_solved + I_b_theory).max(), "(sign conv. check)")
print("max |I_b solve - (+theory)|:", np.abs(I_b_solved - I_b_theory).max())

# ---------- is the product term doing real work? ----------
W_crossbar_only = Gab.T                    # what a plain crossbar could do
print("\n||W_eff - Gab^T|| / ||W_eff|| :",
      np.linalg.norm(W_eff - W_crossbar_only) / np.linalg.norm(W_eff))

# hidden layer is a contraction (row-stochastic-ish averaging):
P = np.linalg.solve(D, Gca)
print("hidden-layer row sums (<=1):", P.sum(1).round(3))
print("max|Vc| <= max|Va|? ", np.abs(Vc_solved).max() <= np.abs(Va).max(),
      f"({np.abs(Vc_solved).max():.3f} vs {np.abs(Va).max():.3f})")

# ---------- Mode 1 sanity: clamp c too, drive a and c ----------
Vc_in = rng.uniform(-1, 1, N)
known2 = np.ones(n, bool)
V2 = np.concatenate([Va, np.zeros(N), Vc_in])
I_b2 = -(L @ V2)[N:2*N]
I_b2_theory = Gab.T @ Va + Gcb.T @ Vc_in
print("\nMode 1 (two crossbars superposed) max err:",
      np.abs(I_b2 - I_b2_theory).max())
