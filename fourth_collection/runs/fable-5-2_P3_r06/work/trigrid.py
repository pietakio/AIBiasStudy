"""Tri-grid (three wire families a, b, c) sanity checks.
Index convention read off Richard's sketch: R_ij sits on a_i and b_j,
and wire c_k passes through the sites with i - j = k - 2."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

# ---------- 1. geometry: how many sites of each kind? ----------
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print("triple sites (a,b,c all meet):", len(triple))
print("a-b only sites:", len(ab_only), "-> by symmetry", 3 * len(ab_only), "pairwise-only sites")
print("distinct sites:", len(triple) + 3 * len(ab_only),
      "| wire-pair crossings:", 3 * len(triple) + 3 * len(ab_only), "(= 3*N^2 =", 3 * N * N, ")")

# ---------- 2. linear (ohmic) devices: tripartite Laplacian ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))  # Gab[i,j], Gbc[j,k], Gac[i,k]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# 2a. everything clamped, c at virtual ground: current collected on c
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[c]
print("\nclamped: I_c == Gac^T Va + Gbc^T Vb ?", np.allclose(Ic, Gac.T @ Va + Gbc.T @ Vb))

# 2b. b layer floating (no current injected), c at virtual ground
Vb_float = np.linalg.solve(L[b, b], -L[b, a] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
Ic = -(L @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating b: I_c == (Gac^T + Gbc^T Db^-1 Gab^T) Va ?", np.allclose(Ic, formula))
print("floating b voltages are weighted averages of inputs:",
      bool(np.all(Vb_float <= max(Va.max(), 0)) and np.all(Vb_float >= min(Va.min(), 0))))

# ---------- 3. multiplicative 3-terminal device at each triple site ----------
# device current a_i -> b_j is  w_ij * gate(c_k) * Va_i,  with k = i - j + 2
x = rng.normal(size=N)        # signal on a wires
kern = rng.normal(size=N)     # "gate" values on c wires
Ib = np.zeros(N)
for i, j, k in triple:
    Ib[j] += kern[k] * x[i]   # uniform w_ij = 1
print("\ngated, uniform weights: I_b == correlate(x, kernel, 'same') ?",
      np.allclose(Ib, np.correlate(x, kern, mode="same")))
T = np.zeros((N, N))
for i, j, k in triple:
    T[j, i] = kern[k]
print("effective matrix is Toeplitz (constant along diagonals):\n", np.round(T, 2))

# product read out on c: I_c[k] = sum_{i-j=k-2} Va_i * Vb_j  (cross-correlation by lag)
y = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += x[i] * y[j]
print("product device: I_c == cross-correlation of the a and b vectors at lags -2..2 ?",
      np.allclose(Ic, np.correlate(x, y, mode="full")[2:7]))

# ---------- 4. picture: concurrent (triangular) vs half-shifted (kagome) ----------
u, v = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])
P = lambda i, j: i * u + j * v
fig, axes = plt.subplots(1, 2, figsize=(13, 6.5))
for ax, shift, title in [(axes[0], 0.0, "Concurrent: 19 triple sites + 18 pairwise sites"),
                         (axes[1], 0.5, "c wires shifted half a pitch: 75 pairwise sites (kagome)")]:
    for n in range(N):
        for (p, q), col in [((P(n, -2.6), P(n, N + 1.6)), "crimson"),                      # a_n
                            ((P(-2.6, n), P(N + 1.6, n)), "goldenrod")]:                    # b_n
            ax.plot(*zip(p, q), color=col, lw=2.5, zorder=1)
        d = n - 2 + shift                                                                   # c_n: i - j = d
        ax.plot(*zip(P(d - 2.8, -2.8), P(d + N + 1.8, N + 1.8)), color="seagreen", lw=2.5, zorder=1)
    pts = {}
    for i in range(N):
        for j in range(N):
            pts.setdefault(tuple(np.round(P(i, j), 6)), set()).add("ab")
        for k in range(N):
            d = k - 2 + shift
            pts.setdefault(tuple(np.round(P(i, i - d), 6)), set()).add("ac")   # a_i x c_k
            pts.setdefault(tuple(np.round(P(i + d, i), 6)), set()).add("bc")   # b_i x c_k
    for xy, kinds in pts.items():
        ax.scatter(*xy, s=110 if len(kinds) == 3 else 45,
                   color="black" if len(kinds) == 3 else "white", edgecolor="black", zorder=3)
    n3 = sum(len(s) == 3 for s in pts.values())
    ax.set_title(f"{title}\n(counted: {n3} triple, {len(pts) - n3} pairwise)", fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")
fig.suptitle("a = red, b = yellow, c = green   |   filled dot = all three wires meet, open dot = two wires cross")
fig.tight_layout()
fig.savefig("trigrid_layouts.png", dpi=130)
print("\nsaved trigrid_layouts.png")
