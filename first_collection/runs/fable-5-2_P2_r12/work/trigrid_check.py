"""Numerical checks for the three-family ("tri-grid") crossbar.

Indexing follows the sketch: R_ij sits at the a_i / b_j crossing, and the
c-wire through that point (if any) is k = i - j + 2.
"""
import numpy as np
from scipy.linalg import toeplitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N, s = 5, 2
kof = lambda i, j: i - j + s

# ---------------------------------------------------------------- 1. incidence
triples = [(i, j, kof(i, j)) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
orphans_ab = [(i, j) for i in range(N) for j in range(N) if not 0 <= kof(i, j) < N]
print("1. Incidence")
print(f"   a-b crossings: {N*N}, triple points: {len(triples)}, a-b only: {len(orphans_ab)}")
print(f"   a-b-only crossings: {['R%d%d' % p for p in orphans_ab]}")
print(f"   distinct crossing points in total: {len(triples) + 3*len(orphans_ab)}")

# ------------------------------------------- 2. complete tripartite, b floating
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
Va = rng.uniform(-0.2, 0.2, N)
# full nodal solve: unknowns V_b; a clamped at Va, c clamped at 0 (virtual ground)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(Db, Gab.T @ Va)
Ic_nodal = Gac.T @ Va + Gbc.T @ Vb
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\n2. Floating middle family (Kron reduction)")
print(f"   max |I_c(nodal) - (Gac^T + Gbc^T Db^-1 Gab^T) Va| = {np.abs(Ic_nodal - Geff @ Va).max():.2e} A")
# cross-check against a brute-force Laplacian of the whole 3N-node network
L = np.zeros((3*N, 3*N))
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
L[A, B], L[B, A] = -Gab, -Gab.T
L[B, C], L[C, B] = -Gbc, -Gbc.T
L[A, C], L[C, A] = -Gac, -Gac.T
L -= np.diag(L.sum(1))
schur = L[C, A] - L[C, B] @ np.linalg.solve(L[B, B], L[B, A])
print(f"   same thing as Schur complement of the Laplacian: {np.allclose(-schur, Geff)}")

# -------------------- 3. linear 3-terminal junctions give no V_a * V_c cross term
def Ib_linear(Va, Vc, g):
    """Y-junction (3 arms to a floating centre) at each triple point; b at 0 V."""
    Ib = np.zeros(N)
    for (i, j, k) in triples:
        ga, gb, gc = g[i, j]
        Vn = (ga*Va[i] + gc*Vc[k]) / (ga + gb + gc)
        Ib[j] += gb * Vn
    return Ib

def Ib_gated(Va, Vc, w):
    """Channel a_i -> b_j with conductance w_ij * V_c,k (gate = c wire); b at 0 V."""
    Ib = np.zeros(N)
    for (i, j, k) in triples:
        Ib[j] += w[i, j] * Vc[k] * Va[i]
    return Ib

g = rng.uniform(1e-6, 1e-4, (N, N, 3))
Vc = rng.uniform(-0.2, 0.2, N)
z = np.zeros(N)
mixed = lambda f, p: f(Va, Vc, p) - f(Va, z, p) - f(z, Vc, p) + f(z, z, p)
print("\n3. Mixed second difference of I_b in (V_a, V_c)  [zero <=> no bilinear term]")
print(f"   linear Y-junctions : {np.abs(mixed(Ib_linear, g)).max():.2e}")
print(f"   gated junctions    : {np.abs(mixed(Ib_gated, np.ones((N, N)))).max():.2e}")

# ------------------------------- 4. gated junctions: correlation / convolution
a, b, c = (rng.integers(-3, 4, N).astype(float) for _ in range(3))
one = np.ones((N, N))
Ib = Ib_gated(a, c, one)                       # drive a, gate c, read b
Ia = np.zeros(N)                                # drive b, gate c, read a
for (i, j, k) in triples:
    Ia[i] += b[j] * c[k]
print("\n4. Gated junctions, unit weights")
print(f"   read b: I_b == correlate(a, c, 'same')  -> {np.allclose(Ib, np.correlate(a, c, 'same'))}")
print(f"   read a: I_a == convolve(b, c, 'same')   -> {np.allclose(Ia, np.convolve(b, c, 'same'))}")
T = toeplitz(np.r_[c[s:], np.zeros(s)], np.r_[c[s::-1], np.zeros(N - s - 1)])
print(f"   a<-b operator is the Toeplitz matrix built from V_c -> {np.allclose(T @ b, Ia)}")

# full convolution needs N_a = N_b + N_c - 1 a-wires (parallelogram, no orphans)
Nb, Nc = 4, 6
bb, cc = rng.normal(size=Nb), rng.normal(size=Nc)
Na = Nb + Nc - 1
Ia_full = np.zeros(Na)
for j in range(Nb):
    for k in range(Nc):
        Ia_full[j + k] += bb[j] * cc[k]         # every b-c crossing has an a wire
print(f"   N_a = N_b + N_c - 1 = {Na}: I_a == convolve(b, c, 'full') -> "
      f"{np.allclose(Ia_full, np.convolve(bb, cc))}")
print(f"   independent weights: {Nb*Nc} (one per triple point) vs {Na*Nb*Nc} for a general rank-3 tensor")

# ------------------------------------------------------------------ 5. figure
h = np.sqrt(3) / 2
fig, ax = plt.subplots(figsize=(7.5, 7))
ext = 2.0
for j in range(N):                              # b: horizontal
    ax.plot([-3.4, 5.8], [j*h, j*h], color="goldenrod", lw=1.6, zorder=1)
    ax.text(5.9, j*h, f"$b_{j}$", va="center", color="darkgoldenrod")
for i in range(N):                              # a: x = i - y/sqrt(3)
    y = np.array([-ext, 4*h + ext])
    ax.plot(i - y/np.sqrt(3), y, color="crimson", lw=1.6, zorder=1)
    ax.text(i - y[1]/np.sqrt(3) - 0.1, y[1] + 0.08, f"$a_{i}$", ha="center", color="crimson")
for k in range(N):                              # c: x = k - 2 + y/sqrt(3)
    y = np.array([-ext, 4*h + ext])
    ax.plot(k - 2 + y/np.sqrt(3), y, color="seagreen", lw=1.6, zorder=1)
    ax.text(k - 2 + y[0]/np.sqrt(3) - 0.1, y[0] - 0.22, f"$c_{k}$", ha="center", color="seagreen")
for (i, j, k) in triples:
    ax.plot(i - j/2, j*h, "o", ms=9, color="k", zorder=3)
    ax.text(i - j/2 + 0.09, j*h + 0.09, f"{i}{j}|{k}", fontsize=7.5, zorder=4)
for (i, j) in orphans_ab:
    ax.plot(i - j/2, j*h, "s", ms=8, mfc="w", mec="k", zorder=3)
    ax.text(i - j/2 + 0.09, j*h + 0.09, f"{i}{j}", fontsize=7.5)
for i in range(N):                              # a-c only and b-c only crossings
    for k in range(N):
        j = i - k + s                           # a_i meets c_k at row j
        if not 0 <= j < N:
            ax.plot(i - j/2, j*h, "s", ms=8, mfc="w", mec="k", zorder=3)
for j in range(N):
    for k in range(N):
        i = j + k - s
        if not 0 <= i < N:
            ax.plot(i - j/2, j*h, "s", ms=8, mfc="w", mec="k", zorder=3)
ax.plot([], [], "o", color="k", label="triple point (label: i j | k,  k = i - j + 2)")
ax.plot([], [], "s", mfc="w", mec="k", label="two-wire crossing only")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=8, framealpha=1)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid incidence, indexed as in the sketch: 19 triple points, 18 two-wire crossings")
fig.tight_layout()
fig.savefig("trigrid_incidence.png", dpi=160)
print("\nSaved trigrid_incidence.png")
