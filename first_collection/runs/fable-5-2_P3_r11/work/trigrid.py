"""Tri-grid crossbar: geometry + two device models (passive delta, gated 3-terminal)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5; m = (N - 1) // 2
rng = np.random.default_rng(0)

# --- Geometry: wire a_i, b_j, c_k meet at one point iff k = i - j + m
sites = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
print(f"triple points: {len(sites)} (formula 3m^2+3m+1 = {3*m*m+3*m+1}); a-b crossings total: {N*N}")
print("a-b crossings with no c wire:", [(i, j) for i in range(N) for j in range(N) if not 0 <= i-j+m < N])

# --- Model A: three passive 2-terminal memristors per triple point (a-b, b-c, a-c)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
W = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W            # Kirchhoff: I_injected = L @ V
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)

# A1: drive a, b and c at virtual ground -> two matvecs at once
V = np.zeros(3*N); V[A] = Va; I = L @ V
print("\n[A1] b,c grounded: I_b = -Gab^T Va ?", np.allclose(I[B], -Gab.T @ Va),
      "| I_c = -Gac^T Va ?", np.allclose(I[C], -Gac.T @ Va))

# A2: drive a, FLOAT b (no net current), ground c -> Schur complement
Lbb = L[B, B]
Vb = np.linalg.solve(Lbb, -(L[B, A] @ Va))          # c at 0
V = np.zeros(3*N); V[A] = Va; V[B] = Vb; I = L @ V
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("[A2] b floating: net I_b = 0 ?", np.allclose(I[B], 0),
      "| I_c = -(Gac + Gab Db^-1 Gbc)^T Va ?", np.allclose(I[C], -Geff.T @ Va))
print("     hidden voltages = conductance-weighted averages:", np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))

# --- Model B: 3-terminal device, a-b conductance set by the c wire: I = g0 * Vc[k] * (Va[i] - Vb[j])
g0 = 1.0
Vc = rng.normal(size=N)          # "kernel" on the c wires
Ib = np.zeros(N)
for i, j, k in sites:
    Ib[j] += g0 * Vc[k] * Va[i]  # b at virtual ground
print("\n[B1] drive a, kernel on c, read b  == cross-correlation(Va, Vc)?",
      np.allclose(Ib, np.correlate(Va, Vc, mode="same")))
Vb_in = rng.normal(size=N); Ia = np.zeros(N)
for i, j, k in sites:
    Ia[i] += g0 * Vc[k] * Vb_in[j]
print("[B2] drive b, kernel on c, read a  == convolution(Vb, Vc)?",
      np.allclose(Ia, np.convolve(Vb_in, Vc, mode="same")))
M = np.zeros((N, N))
for i, j, k in sites: M[i, j] = g0 * Vc[k]
print("[B3] effective a->b matrix is Toeplitz (constant along diagonals):",
      all(np.allclose(np.diag(M, d), np.diag(M, d)[0]) for d in range(-m, m+1)))
# product-collecting variant: c wire sums Va[i]*Vb[j] along its diagonal
Ic = np.zeros(N)
for i, j, k in sites: Ic[k] += Va[i] * Vb_in[j]
print("[B4] inputs on a AND b, read c == central lags of correlate(Va, Vb)?",
      np.allclose(Ic, np.correlate(Va, Vb_in, mode="full")[N-1-m:N+m]))

# --- Figure: the lattice with (i,j,k) labels
fig, ax = plt.subplots(figsize=(8, 7.5))
ea, eb = np.array([0.5, -np.sqrt(3)/2]), np.array([1.0, 0.0])   # step along an a-wire / b-wire
def pos(i, j):   # point where a_i meets b_j
    return i * eb + j * np.array([-0.5, np.sqrt(3)/2])
col = dict(a="#e8576b", b="#e0b800", c="#4caf50")
ext = 1.6
for i in range(N):   # a_i: fixed i, runs upper-left -> lower-right
    js = [j for (ii, j, k) in sites if ii == i]; p0, p1 = pos(i, max(js)), pos(i, min(js))
    d = (p1 - p0) / np.linalg.norm(p1 - p0) if len(js) > 1 else ea
    ax.plot(*zip(p0 - ext*d, p1 + 0.4*d), color=col["a"], lw=3, zorder=1)
    ax.text(*(p0 - (ext+0.25)*d), f"$V_{{a{i}}}$", color=col["a"], ha="center", va="center", fontsize=12)
for j in range(N):   # b_j: horizontal
    is_ = [i for (i, jj, k) in sites if jj == j]; p0, p1 = pos(min(is_), j), pos(max(is_), j)
    ax.plot(*zip(p0 - 0.4*eb, p1 + ext*eb), color=col["b"], lw=3, zorder=1)
    ax.text(*(p1 + (ext+0.3)*eb), f"$V_{{b{j}}}$", color="#a08400", ha="center", va="center", fontsize=12)
for k in range(N):   # c_k: fixed i-j
    pts = sorted([pos(i, j) for (i, j, kk) in sites if kk == k], key=lambda p: p[1])
    d = (pts[-1] - pts[0]) / np.linalg.norm(pts[-1] - pts[0])
    ax.plot(*zip(pts[0] - ext*d, pts[-1] + 0.4*d), color=col["c"], lw=3, zorder=1)
    ax.text(*(pts[0] - (ext+0.25)*d), f"$V_{{c{k}}}$", color=col["c"], ha="center", va="center", fontsize=12)
for i, j, k in sites:
    p = pos(i, j)
    ax.plot(*p, "o", color="k", ms=5, zorder=3)
    ax.text(p[0], p[1] + 0.17, f"({i},{j},{k})", ha="center", fontsize=8.5, zorder=4,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
ax.set_title("Tri-grid: wires $a_i$, $b_j$, $c_k$ meet only where  $k = i - j + 2$\n"
             "19 triple points, labelled (i, j, k)", fontsize=12)
ax.set_aspect("equal"); ax.axis("off"); fig.tight_layout(); fig.savefig("trigrid_lattice.png", dpi=140)
print("\nsaved trigrid_lattice.png")
