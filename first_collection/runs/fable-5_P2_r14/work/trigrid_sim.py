"""
Tri-grid (triangular three-family) memristor network: MNA verification.

Geometry: a-lines i=0..n-1, b-lines j=0..n-1, c-lines k=0..2n-2 (k=i+j).
At each triple point (i,j) a Delta of three conductances couples
a_i--b_j (g_ab), b_j--c_{i+j} (g_bc), a_i--c_{i+j} (g_ac).
Each wire is one electrical node (ideal wire). Laplacian L over 2n + (2n-1) nodes.
"""
import numpy as np

rng = np.random.default_rng(7)
n = 4
nc = 2 * n - 1
Na, Nb, Nc = n, n, nc
N = Na + Nb + Nc
A = lambda i: i            # node index of a_i
B = lambda j: Na + j       # node index of b_j
C = lambda k: Na + Nb + k  # node index of c_k

# random positive conductances (mS scale)
g_ab = rng.uniform(0.1, 1.0, (n, n))
g_bc = rng.uniform(0.1, 1.0, (n, n))   # stored per-node; couples b_j -- c_{i+j}
g_ac = rng.uniform(0.1, 1.0, (n, n))   # couples a_i -- c_{i+j}

L = np.zeros((N, N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

for i in range(n):
    for j in range(n):
        k = i + j
        stamp(A(i), B(j), g_ab[i, j])
        stamp(B(j), C(k), g_bc[i, j])
        stamp(A(i), C(k), g_ac[i, j])

# Block coupling matrices implied by the geometry
G_ba = g_ab.T                                  # (j,i): full
G_ca = np.zeros((nc, n)); G_cb = np.zeros((nc, n))
for i in range(n):
    for j in range(n):
        G_ca[i + j, i] += g_ac[i, j]           # banded (Toeplitz support)
        G_cb[i + j, j] += g_bc[i, j]

Va = rng.standard_normal(n)
Vb = rng.standard_normal(n)

def terminal_currents(V):
    """All wires driven (voltage sources); current INTO each source."""
    return L @ V

# ---- Mode 1 (fan-out): drive a; b and c at virtual ground ----
V = np.zeros(N); V[:Na] = Va
I = terminal_currents(V)
Ib = -I[Na:Na+Nb]   # current delivered into the TIA virtual grounds
Ic = -I[Na+Nb:]
err1b = np.max(np.abs(Ib - G_ba @ Va))
err1c = np.max(np.abs(Ic - G_ca @ Va))
print(f"Mode 1  (drive a; read b,c @ VG):  |Ib - G_ba Va|_max = {err1b:.2e}   "
      f"|Ic - G_ca Va|_max = {err1c:.2e}")

# ---- Mode 2 (fan-in): drive a and b; read c @ VG ----
V = np.zeros(N); V[:Na] = Va; V[Na:Na+Nb] = Vb
I = terminal_currents(V)
Ic = -I[Na+Nb:]
err2 = np.max(np.abs(Ic - (G_ca @ Va + G_cb @ Vb)))
print(f"Mode 2  (drive a,b; read c @ VG):  |Ic - (G_ca Va + G_cb Vb)|_max = {err2:.2e}")

# ---- Failure mode: drive a, read b @ VG, but c left FLOATING ----
idx_f = np.arange(Na + Nb, N)                      # floating c nodes
idx_d = np.arange(0, Na + Nb)                      # driven/grounded nodes
Lff = L[np.ix_(idx_f, idx_f)]; Lfd = L[np.ix_(idx_f, idx_d)]
Vd = np.concatenate([Va, np.zeros(Nb)])
Vc_float = np.linalg.solve(Lff, -Lfd @ Vd)
Vfull = np.concatenate([Vd, Vc_float])
Ib_float = -(L @ Vfull)[Na:Na+Nb]
true = G_ba @ Va
xtalk = np.linalg.norm(Ib_float - true) / np.linalg.norm(true)
print(f"Float c (drive a; read b; c open):  relative MVM error from a->c->b sneak "
      f"paths = {100*xtalk:.1f}%")

# ---- Full three-port: L is a symmetric PSD weighted-graph Laplacian ----
eig = np.linalg.eigvalsh(L)
print(f"Three-port L: symmetric={np.allclose(L, L.T)}, eigenvalues in "
      f"[{eig[0]:.2e}, {eig[-1]:.2f}], nullity={np.sum(eig < 1e-10)} (the all-ones vector)")

# ---- Sparsity-pattern figure ----
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 4, figsize=(13, 3.4),
                         gridspec_kw=dict(width_ratios=[1, 1.4, 1.4, 1.9]))
for ax, M, title in [
    (axes[0], G_ba, r"$G_{ba}$  (full, $n\times n$)"),
    (axes[1], G_ca.T, r"$G_{ca}^{\top}$  (banded)"),
    (axes[2], G_cb.T, r"$G_{cb}^{\top}$  (banded)"),
    (axes[3], np.abs(L), r"full 3-port Laplacian $L$"),
]:
    ax.imshow(M != 0 if M is not L else M, cmap="Greys", interpolation="nearest")
    ax.set_title(title, fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
axes[3].axhline(Na - 0.5, color="tab:red", lw=0.8); axes[3].axvline(Na - 0.5, color="tab:red", lw=0.8)
axes[3].axhline(Na + Nb - 0.5, color="tab:red", lw=0.8); axes[3].axvline(Na + Nb - 0.5, color="tab:red", lw=0.8)
fig.suptitle("Tri-grid coupling structure (n = 4 per family, k = i + j concurrency)", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_structure.png", dpi=150, bbox_inches="tight")
print("Saved figure: trigrid_structure.png")
