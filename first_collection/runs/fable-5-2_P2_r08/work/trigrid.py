"""Tri-grid (three line families at 60 deg) crossbar: geometry + circuit checks.

Families a_i, b_j, c_k, i,j,k = 0..N-1.  On a triangular lattice the three
lines meet at a common point iff i + j + k = s  (s = 3(N-1)/2 centres the hexagon).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
s = 3 * (N - 1) // 2

# ---------- 1. geometry / counting ----------
triples = [(i, j, s - i - j) for i in range(N) for j in range(N) if 0 <= s - i - j < N]
print(f"N={N}: a-b crossings = {N*N}, triple points (i+j+k={s}) = {len(triples)}")

# ---------- 2. passive two-terminal devices: complete tripartite network ----------
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W                     # weighted graph Laplacian
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# (a) every line driven: I = L V   (three superposed MVMs, nothing more)
V = rng.uniform(-0.2, 0.2, 3 * N)
I = L @ V
print("all-driven: sum of line currents (KCL) =", f"{I.sum():.2e}")

# (b) drive a, virtual-ground b, float c  -> Kron reduction (Schur complement)
Va = rng.uniform(-0.2, 0.2, N)
Dc = np.diag(L[C, C].diagonal())
Vc = np.linalg.solve(L[C, C], -L[C, A] @ Va)          # KCL on floating lines, Vb=0
Ib = L[B, A] @ Va + L[B, C] @ Vc                       # current out of b sources
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T         # predicted effective map
print("float-c: max |Ib + Geff Va| =", f"{np.abs(Ib + Geff @ Va).max():.2e}")
P = np.linalg.inv(Dc) @ Gac.T
print("float-c: hidden map row sums in [%.3f, %.3f] (sub-stochastic: weighted mean with b at 0 V)"
      % (P.sum(1).min(), P.sum(1).max()))
print("rank(Gab)=%d ; effective map = direct + two-hop term" % np.linalg.matrix_rank(Gab))

# ---------- 3. three-terminal multiplying device at each triple point ----------
# I_ds = w_ij * Vc_k * Va_i  (gated conductance, linear/triode regime), k = s-i-j
def trilinear_readout(a, c, w, Nb, s):
    Ib = np.zeros(Nb)
    for j in range(Nb):
        for i in range(len(a)):
            k = s - i - j
            if 0 <= k < len(c):
                Ib[j] += w[i, j] * a[i] * c[k]
    return Ib

a, c = rng.normal(size=N), rng.normal(size=N)
# N b-lines: central window of the convolution
Ib5 = trilinear_readout(a, c, np.ones((N, N)), N, s)
print("N b-lines   : max err vs np.convolve(a,c,'same') reversed =",
      f"{np.abs(Ib5 - np.convolve(a, c, 'same')[::-1]).max():.2e}")
# 2N-1 b-lines (b family spans the whole a-c rhombus): full polynomial product
Nb, s_full = 2 * N - 1, 2 * N - 2
Ibf = trilinear_readout(a, c, np.ones((N, Nb)), Nb, s_full)
print("2N-1 b-lines: max err vs np.convolve(a,c,'full') reversed =",
      f"{np.abs(Ibf - np.convolve(a, c, 'full')[::-1]).max():.2e}")

# ---------- figure ----------
e = {"a": np.array([1.0, 0.0]), "b": np.array([0.5, np.sqrt(3) / 2])}
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
for i in range(N):
    for j in range(N):
        p = i * e["a"] + j * e["b"]
        k = s - i - j
        tri = 0 <= k < N
        ax[0].plot(*p, "o", ms=11, color="tab:red" if tri else "0.75")
        ax[0].annotate(f"{i}{j}" + (f"|{k}" if tri else ""), p, ha="center", va="center",
                       fontsize=6, color="w" if tri else "k")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title(f"a-b crossings (i j); red = c-line k=s-i-j also passes\n{len(triples)} of {N*N} are triple points")
m = np.arange(2 * N - 1)
ax[1].stem(m, np.convolve(a, c, "full"), linefmt="C0-", markerfmt="C0o", basefmt="k-", label="np.convolve(a, c)")
ax[1].plot(m, Ibf[::-1], "rx", ms=11, mew=2, label="tri-grid b-line currents (2N-1 lines)")
ax[1].axvspan(1.5, 6.5, color="0.9", zorder=0, label="window read by N b-lines")
ax[1].set_xlabel("output index m = s - j"); ax[1].legend(fontsize=8)
ax[1].set_title("Gated (multiplying) node: b read-out = a * c")
fig.tight_layout(); fig.savefig("trigrid_checks.png", dpi=150)
print("saved trigrid_checks.png")
