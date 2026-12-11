"""
Tri-grid analysis: three line families (a, b, c), N = 5 each, sharing junctions
on a triangular lattice. Index rule read off the sketch:
    junction R_ij sits on a_i and b_j, and on c_k with k = i - j + 2,
    so triple junctions exist only where |i - j| <= 2  (19 of them: a hexagon).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple junctions: {len(nodes)}")

# ---------------------------------------------------------------- 1. passive
# Each junction is a 'Y': an internal node tied to a_i, b_j, c_k through
# memristive conductances (ga, gb, gc). Build full Laplacian, Kron-reduce.
T = 3 * N                                   # terminals: a0..a4, b0..b4, c0..c4
idx = lambda fam, n: {"a": 0, "b": N, "c": 2 * N}[fam] + n
M = T + len(nodes)
L = np.zeros((M, M))
Gdelta = np.zeros((T, T))                   # predicted Y->Delta equivalent
for m, (i, j, k) in enumerate(nodes):
    g = rng.uniform(1e-6, 1e-4, 3)          # 10 kOhm .. 1 MOhm
    terms = [idx("a", i), idx("b", j), idx("c", k)]
    x = T + m
    for t, gt in zip(terms, g):
        L[t, t] += gt; L[x, x] += gt; L[t, x] -= gt; L[x, t] -= gt
    S = g.sum()
    for p in range(3):
        for q in range(p + 1, 3):
            Gdelta[terms[p], terms[q]] += g[p] * g[q] / S
            Gdelta[terms[q], terms[p]] += g[p] * g[q] / S

Ltt, Ltx, Lxx = L[:T, :T], L[:T, T:], L[T:, T:]
Lred = Ltt - Ltx @ np.linalg.solve(Lxx, Ltx.T)           # Kron reduction
Lpred = np.diag(Gdelta.sum(1)) - Gdelta
print("passive: reduced terminal matrix == sum of three pairwise crossbars:",
      np.allclose(Lred, Lpred, rtol=1e-10, atol=1e-18))
print("  symmetric:", np.allclose(Lred, Lred.T), "| zero row sums:",
      np.allclose(Lred.sum(1), 0, atol=1e-18))

# Floating middle family: drive a, hold c at virtual ground, leave b floating.
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Gac, Gab, Gbc = Gdelta[A, C], Gdelta[A, B], Gdelta[B, C]
Db = Lred[B, B]
Va = rng.uniform(-0.1, 0.1, N)
Ic_full = -(Lred[C, A] - Lred[C, B] @ np.linalg.solve(Lred[B, B], Lred[B, A])) @ Va
Ic_pred = (Gac.T + Gbc.T @ np.linalg.solve(Db, Gab.T)) @ Va
print("floating-b transfer = Gac^T + Gbc^T Db^-1 Gab^T :", np.allclose(Ic_full, Ic_pred))

# ---------------------------------------------------------------- 2. gated
# Junction = three-terminal device: a = drain, b = source (virtual ground),
# c = gate. Triode FET: I = beta*[(Vg - Vt)*Vds - Vds^2/2]
def gated_out(Va, Vc, beta, Vt):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += beta[i, j] * ((Vc[k] - Vt[i, j]) * Va[i] - 0.5 * Va[i] ** 2)
    return Ib

beta = np.ones((N, N)) * 1e-4
Vt = np.zeros((N, N))
Va = rng.uniform(-0.05, 0.05, N)            # small drain voltages
Vc = rng.uniform(0.5, 1.5, N)               # gate (second runtime input)
Ib = gated_out(Va, Vc, beta, Vt)
# ideal bilinear part: sum_i a_i c_{i-j+2}  ==  cross-correlation at lag (j-2)
ideal = np.array([sum(Va[i] * Vc[i - j + OFF] for i in range(N)
                      if 0 <= i - j + OFF < N) for j in range(N)]) * 1e-4
xc = np.correlate(Va, Vc, mode="full")[N - 1 - OFF: N + OFF] * 1e-4
print("\ngated, uniform weights:")
print("  bilinear part == np.correlate(a, c) lags -2..2:", np.allclose(ideal, xc))
print("  rel. error from Vds^2 term:",
      np.linalg.norm(Ib - ideal) / np.linalg.norm(ideal))
# differential drive (+Va, -Va) cancels the even-order Vds^2 term exactly
Ib_diff = 0.5 * (gated_out(Va, Vc, beta, Vt) - gated_out(-Va, Vc, beta, Vt))
print("  rel. error with differential drive:",
      np.linalg.norm(Ib_diff - ideal) / np.linalg.norm(ideal))

# programmed thresholds: output = (weighted correlation) - (ordinary MVM)
beta = rng.uniform(0.5e-4, 1.5e-4, (N, N)); Vt = rng.uniform(0.0, 0.4, (N, N))
Ib_diff = 0.5 * (gated_out(Va, Vc, beta, Vt) - gated_out(-Va, Vc, beta, Vt))
corr = np.zeros(N); mvm = np.zeros(N)
for (i, j, k) in nodes:
    corr[j] += beta[i, j] * Va[i] * Vc[k]
    mvm[j] += beta[i, j] * Vt[i, j] * Va[i]
print("  programmed: Ib = sum_i w_ij a_i c_(i-j+2) - sum_i w_ij Vt_ij a_i :",
      np.allclose(Ib_diff, corr - mvm))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(11, 4.8))
S3 = np.sqrt(3) / 2
for (i, j, k) in nodes:                      # triangular-lattice placement
    x, y = i - 0.5 * j, j * S3
    ax[0].plot(x, y, "ko")
    ax[0].annotate(f"{i}{j}|c{k}", (x, y), textcoords="offset points",
                   xytext=(4, 4), fontsize=7)
ax[0].set_title("19 triple junctions: R_ij on a_i, b_j, c_(i-j+2)")
ax[0].set_aspect("equal"); ax[0].axis("off")
supp = np.zeros((N, N, N))
for (i, j, k) in nodes:
    supp[i, j, k] = 1
ax3 = fig.add_subplot(1, 2, 2, projection="3d"); ax[1].axis("off")
ii, jj, kk = np.nonzero(supp)
ax3.scatter(ii, jj, kk, c=kk, cmap="viridis", s=40)
ax3.set_xlabel("a index i"); ax3.set_ylabel("b index j"); ax3.set_zlabel("c index k")
ax3.set_title("Support of trilinear tensor T_ijk:\nthe plane i - j - k = -2 (19 of 125)")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=150)
print("\nsaved trigrid.png")
