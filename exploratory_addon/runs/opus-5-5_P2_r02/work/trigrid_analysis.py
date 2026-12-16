"""
Tri-grid (three line families on a triangular lattice) resistive network analysis.
Geometry follows the sketch: a-lines (red, i=0..4), b-lines (yellow, j=0..4),
c-lines (green, k=0..4). Triple junctions exist where k = i - j + 2 is in range,
i.e. |i-j| <= 2  -> hexagonal region with 19 junctions.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N = 5

def hex_nodes(N=5):
    m = (N - 1) // 2
    return [(i, j, i - j + m) for i in range(N) for j in range(N) if abs(i - j) <= m]

nodes = hex_nodes(N)
print(f"Triple junctions in hexagon: {len(nodes)}  (hexagonal number 3m^2+3m+1 = {3*4+3*2+1})")

# ---------------------------------------------------------------------------
# 1. Support of the three pairwise coupling blocks (delta model)
# ---------------------------------------------------------------------------
S_ab = np.zeros((N, N)); S_ac = np.zeros((N, N)); S_bc = np.zeros((N, N))
for i, j, k in nodes:
    S_ab[i, j] = 1; S_ac[i, k] = 1; S_bc[j, k] = 1
print("support G_ab (rows i, cols j):\n", S_ab.astype(int))
print("support G_ac (rows i, cols k):\n", S_ac.astype(int))
print("support G_bc (rows j, cols k):\n", S_bc.astype(int))

# ---------------------------------------------------------------------------
# 2. Full nodal analysis of the Y (star) junction network
#    Each junction: three memristors g_a, g_b, g_c from the lines to a floating
#    internal node.  Lines are ideal (zero wire resistance).
# ---------------------------------------------------------------------------
def build_Y_laplacian(nodes, g):
    """Nodes 0..3N-1 are line terminals (a,b,c); then one internal node per junction."""
    nT = 3 * N; nJ = len(nodes); n = nT + nJ
    L = np.zeros((n, n))
    def add(p, q, G):
        L[p, p] += G; L[q, q] += G; L[p, q] -= G; L[q, p] -= G
    for m_, (i, j, k) in enumerate(nodes):
        x = nT + m_
        add(i, x, g[m_, 0]); add(N + j, x, g[m_, 1]); add(2 * N + k, x, g[m_, 2])
    return L

def kron_reduce(L, keep):
    keep = np.asarray(keep); elim = np.setdiff1d(np.arange(L.shape[0]), keep)
    A = L[np.ix_(keep, keep)]; B = L[np.ix_(keep, elim)]; D = L[np.ix_(elim, elim)]
    return A - B @ np.linalg.solve(D, B.T)

g = rng.uniform(1e-6, 1e-4, size=(len(nodes), 3))     # siemens
L = build_Y_laplacian(nodes, g)
Lterm = kron_reduce(L, np.arange(3 * N))              # 15x15 terminal Laplacian

# Y-Delta transform prediction of pairwise coupling blocks
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for m_, (i, j, k) in enumerate(nodes):
    ga, gb, gc = g[m_]; s = ga + gb + gc
    Gab[i, j] += ga * gb / s; Gac[i, k] += ga * gc / s; Gbc[j, k] += gb * gc / s
print("\nY-Delta check  max|-Lterm_ab - Gab| =", np.abs(-Lterm[:N, N:2*N] - Gab).max())
print("               max|-Lterm_bc - Gbc| =", np.abs(-Lterm[N:2*N, 2*N:] - Gbc).max())

# Clamped read: drive a, hold b and c at virtual ground -> two MVMs at once
Va = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = Lterm @ V                                          # currents INTO terminals
print("Clamped read: I_b == -Gab^T Va ?", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c == -Gac^T Va ?", np.allclose(I[2*N:], -Gac.T @ Va))

# ---------------------------------------------------------------------------
# 3. Floating c-lines: effective a-b coupling is a Schur complement,
#    G_eff = Gab + Gac D_c^{-1} Gcb   (an in-situ normalised matrix product)
# ---------------------------------------------------------------------------
Leff = kron_reduce(Lterm, np.arange(2 * N))
Dc = np.diag(Lterm[2*N:, 2*N:])
Geff_pred = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
print("Floating-c check: max|-Leff_ab - (Gab + Gac Dc^-1 Gcb)| =",
      np.abs(-Leff[:N, N:] - Geff_pred).max())

# ---------------------------------------------------------------------------
# 4. Gated junction (c-line = gate of a memtransistor between a_i and b_j)
#    Triode model, b-lines at virtual ground (source):
#    I_ij = beta_ij * [ (Vc_k - Vt) * Va_i - Va_i^2/2 ]
#    Parallelogram (full 5x5 a-b array) -> 2N-1 = 9 diagonal c-lines (all lags).
# ---------------------------------------------------------------------------
beta = 1e-4 * np.ones((N, N))                     # uniform weights -> pure correlation
Vt = 0.3
x = rng.uniform(0, 0.05, N)                       # small drain voltages on a-lines
h = rng.uniform(0, 0.5, 2 * N - 1)                # live "kernel" on the 9 c-lines
Vc = Vt + h                                       # gate overdrive encodes h
Ib = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i - j + (N - 1)
        Ib[j] += beta[i, j] * ((Vc[k] - Vt) * x[i] - x[i] ** 2 / 2)
ideal = np.array([sum(beta[i, j] * h[i - j + N - 1] * x[i] for i in range(N)) for j in range(N)])
quad = -beta[0, 0] * np.sum(x ** 2) / 2           # input-only term, same on every b-line
print("\nGated tri-grid: I_b vs ideal correlation (after removing common V_ds^2 term):")
print("  max rel. error =", np.abs((Ib - quad) - ideal).max() / np.abs(ideal).max())

# ---------------------------------------------------------------------------
# Figure: geometry and block supports
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(1, 4, figsize=(15, 3.8))
# lattice embedding: b-lines horizontal, a-lines at -60 deg, c-lines at +60 deg
for i, j, k in nodes:
    px = i - 0.5 * j; py = j * np.sqrt(3) / 2
    ax[0].plot(px, py, 'ko', ms=5); ax[0].text(px + .05, py + .08, f"{i}{j}", fontsize=7)
ax[0].set_title("Triple junctions R_ij (k=i-j+2)"); ax[0].set_aspect('equal'); ax[0].axis('off')
for a_, S, t, xl, yl in [(ax[1], S_ab, "G_ab support (banded)", "j (b)", "i (a)"),
                         (ax[2], S_ac, "G_ac support (banded)", "k (c)", "i (a)"),
                         (ax[3], S_bc, "G_bc support (anti-banded)", "k (c)", "j (b)")]:
    a_.imshow(S, cmap='Greys', vmin=0, vmax=1.3); a_.set_title(t); a_.set_xlabel(xl); a_.set_ylabel(yl)
plt.tight_layout(); plt.savefig("trigrid_supports.png", dpi=150)
print("\nSaved trigrid_supports.png")
