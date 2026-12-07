"""Tri-grid (tripartite) resistive network: two claims, verified by brute force.

Claim 1: drive a-lines, virtual-ground c-lines, float b-lines
         => I_c = [G_ca + G_cb D_b^{-1} G_ba] V_a   (one-shot matrix product)
Claim 2: concurrency i+j+k = const => the a->b coupling matrix is Hankel,
         i.e. the grid natively computes a correlation/convolution whose
         kernel taps are addressed by single c-lines (hardware weight sharing).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------- generic network solver (ground truth) ----------
def solve_network(n_nodes, edges, fixed):  # edges: (m,n,g); fixed: {node: V}
    L = np.zeros((n_nodes, n_nodes))
    for m, n, g in edges:
        L[m, m] += g; L[n, n] += g; L[m, n] -= g; L[n, m] -= g
    fixed_idx = np.array(sorted(fixed)); free_idx = np.array([i for i in range(n_nodes) if i not in fixed])
    Vf_known = np.array([fixed[i] for i in fixed_idx])
    V = np.zeros(n_nodes); V[fixed_idx] = Vf_known
    if len(free_idx):
        Lff = L[np.ix_(free_idx, free_idx)]
        Lfd = L[np.ix_(free_idx, fixed_idx)]
        V[free_idx] = np.linalg.solve(Lff, -Lfd @ Vf_known)
    I_into_node = -(L @ V)          # current flowing INTO each fixed terminal
    return V, I_into_node

# ---------- Demo 1: floating middle layer = Schur complement ----------
na = nb = nc = 5
G_ab = rng.uniform(0.1, 1.0, (na, nb))      # device at each a_i <-> b_j crossing
G_bc = rng.uniform(0.1, 1.0, (nb, nc))      # device at each b_j <-> c_k crossing
G_ac = rng.uniform(0.0, 0.3, (na, nc))      # optional direct a<->c devices

A = lambda i: i; B = lambda j: na + j; C = lambda k: na + nb + k
edges = ([(A(i), B(j), G_ab[i, j]) for i in range(na) for j in range(nb)]
       + [(B(j), C(k), G_bc[j, k]) for j in range(nb) for k in range(nc)]
       + [(A(i), C(k), G_ac[i, k]) for i in range(na) for k in range(nc) if G_ac[i, k] > 0])

Va = rng.uniform(-1, 1, na)
fixed = {A(i): Va[i] for i in range(na)} | {C(k): 0.0 for k in range(nc)}  # c = virtual ground, b floats
V, I = solve_network(na + nb + nc, edges, fixed)
I_c_network = I[na + nb:]

D_b = G_ab.sum(axis=0) + G_bc.sum(axis=1)                       # loading on each b line
M_eff = G_ac.T + G_bc.T @ np.diag(1.0 / D_b) @ G_ab.T           # predicted Schur complement
I_c_formula = M_eff @ Va

print("Demo 1: one-shot matrix product via floating b-layer")
print("  network solve :", np.round(I_c_network, 5))
print("  G_ca + G_cb D^-1 G_ba formula :", np.round(I_c_formula, 5))
print("  match:", np.allclose(I_c_network, I_c_formula),
      " max err:", np.max(np.abs(I_c_network - I_c_formula)))
print("  M_eff symmetric?", np.allclose(M_eff, M_eff.T), "(it need not be - true 2-stage map)")

# ---------- Demo 2: concurrency => Hankel coupling => native convolution ----------
# Triangular-grid concurrency: a_i, b_j, c_k meet at one point iff i + j = k.
# Program every a<->b device by selecting the single c-line through its junction:
# g[i,j] = h[i+j]  -> one wire per kernel tap (hardware-enforced weight sharing).
n = 5
h = np.array([0.9, 0.2, 0.55, 0.05, 0.7, 0.3, 0.15, 0.6, 0.4])  # 2n-1 taps, one per c-line
G = np.array([[h[i + j] for j in range(n)] for i in range(n)])    # Hankel by geometry
Va2 = rng.uniform(-1, 1, n)
I_b = G.T @ Va2                                                   # b-lines at virtual ground
corr = np.array([np.sum(h[np.arange(n) + j] * Va2) for j in range(n)])
conv_check = np.convolve(Va2[::-1], h)[n - 1:2 * n - 1]           # same thing via np.convolve

print("\nDemo 2: concurrent tri-grid computes correlation with c-line-addressed kernel")
print("  I_b (grid)      :", np.round(I_b, 5))
print("  correlation     :", np.round(corr, 5))
print("  via np.convolve :", np.round(conv_check, 5))
print("  match:", np.allclose(I_b, corr) and np.allclose(I_b, conv_check))

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].scatter(I_c_formula, I_c_network, s=60, color="crimson", zorder=3)
lims = [I_c_network.min(), I_c_network.max()]
ax[0].plot(lims, lims, "k--", lw=1)
ax[0].set_xlabel(r"predicted $[G_{ca} + G_{cb}D_b^{-1}G_{ba}]\,V_a$")
ax[0].set_ylabel(r"$I_c$ from full network solve")
ax[0].set_title("Demo 1: floating b-layer =\none-shot matrix product (Schur complement)")
ax[1].stem(range(n), I_b, basefmt=" ", linefmt="C2-", markerfmt="C2o", label="tri-grid $I_b$")
ax[1].plot(range(n), conv_check, "k*", ms=12, label="np.convolve")
ax[1].set_xlabel("b-line index"); ax[1].set_title("Demo 2: concurrency ⇒ Hankel ⇒\nnative convolution, taps = c-lines")
ax[1].legend()
fig.tight_layout()
fig.savefig("trigrid_verification.png", dpi=130)
print("\nsaved trigrid_verification.png")
