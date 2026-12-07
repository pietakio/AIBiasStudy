"""
Tri-grid (triangular-lattice) crossbar: numerical exploration.

Geometry (rhombus patch of a triangular lattice):
  a-lines  i = 0..n-1        (red, slanted)
  b-lines  j = 0..n-1        (yellow, horizontal)
  c-lines  k = 0..2n-2       (green, slanted the other way)
Three straight lines meet at one point only if  k = i - j + (n-1).
So each triple point is labelled by (i, j); k is fixed by the geometry.

Part A  passive linear junctions (star / "Y" of 3 conductances per node)
Part B  same, but one family left floating  -> Schur complement
Part C  gated junction (FeFET / memtransistor in triode): a = gate,
        b = drain, c = source at virtual ground -> I_c = correlation of
        two RUNTIME vectors (both operands are voltages)
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 6
K = 2 * n - 1
nodes = [(i, j, i - j + (n - 1)) for i in range(n) for j in range(n)]

# ---------------------------------------------------------------- Part A
ga, gb, gc = (rng.uniform(1e-6, 1e-4, (n, n)) for _ in range(3))  # siemens
Va, Vb = rng.uniform(-0.2, 0.2, n), rng.uniform(-0.2, 0.2, n)
Vc = np.zeros(K)                                   # c-lines at virtual ground

# exact circuit solution: every line is an ideal source, so each internal
# star node is independent:  Vn = (ga Va + gb Vb + gc Vc)/(ga+gb+gc)
Ic = np.zeros(K)
for i, j, k in nodes:
    S = ga[i, j] + gb[i, j] + gc[i, j]
    Vn = (ga[i, j] * Va[i] + gb[i, j] * Vb[j] + gc[i, j] * Vc[k]) / S
    Ic[k] += gc[i, j] * (Vn - Vc[k])

# Y-Delta transform -> two ordinary crossbar matrices
Gca, Gcb = np.zeros((K, n)), np.zeros((K, n))
for i, j, k in nodes:
    S = ga[i, j] + gb[i, j] + gc[i, j]
    Gca[k, i] += ga[i, j] * gc[i, j] / S
    Gcb[k, j] += gb[i, j] * gc[i, j] / S
Ic_block = np.hstack([Gca, Gcb]) @ np.concatenate([Va, Vb])
print("Part A  |circuit - ordinary 2n-row crossbar| / |I| =",
      np.linalg.norm(Ic - Ic_block) / np.linalg.norm(Ic))
print("        nonzeros in Gca (band structure):", np.count_nonzero(Gca),
      "of", Gca.size)

# ---------------------------------------------------------------- Part B
# full nodal analysis: drive a, hold b at 0 V (read current), c FLOATING
# unknowns: n*n star nodes + K floating c-lines
N = n * n + K
Y = np.zeros((N, N)); rhs = np.zeros(N)
idx = lambda i, j: i * n + j
for i, j, k in nodes:
    p, c = idx(i, j), n * n + k
    Y[p, p] += ga[i, j] + gb[i, j] + gc[i, j]
    rhs[p] += ga[i, j] * Va[i]
    Y[p, c] -= gc[i, j]; Y[c, p] -= gc[i, j]; Y[c, c] += gc[i, j]
x = np.linalg.solve(Y, rhs)
Ib = np.zeros(n)
for i, j, k in nodes:
    Ib[j] += gb[i, j] * x[idx(i, j)]               # current into b at 0 V
# prediction: Delta-equivalent with c eliminated (Schur complement)
Gab = np.zeros((n, n)); Gbc = np.zeros((n, K)); Gac = np.zeros((n, K))
for i, j, k in nodes:
    S = ga[i, j] + gb[i, j] + gc[i, j]
    Gab[j, i] += ga[i, j] * gb[i, j] / S
    Gbc[j, k] += gb[i, j] * gc[i, j] / S
    Gac[i, k] += ga[i, j] * gc[i, j] / S
Dc = np.diag(Gbc.sum(0) + Gac.sum(0))
Ib_pred = (Gab + Gbc @ np.linalg.solve(Dc, Gac.T)) @ Va
print("Part B  floating-c Schur complement error:",
      np.linalg.norm(Ib - Ib_pred) / np.linalg.norm(Ib))

# ---------------------------------------------------------------- Part C
# gated junction, triode model: I = beta*[(Vg - Vt)*Vds - Vds^2/2]
beta, Vt = 1e-4, 0.4
x_sig = rng.uniform(0, 0.3, n)      # runtime vector on a-lines (gate, offset)
y_sig = rng.uniform(0, 0.1, n)      # runtime vector on b-lines (drain)
def array_current(Vgate):
    I = np.zeros(K)
    for i, j, k in nodes:
        Vds = y_sig[j]
        I[k] += beta * ((Vgate[i] - Vt) * Vds - Vds**2 / 2)
    return I
# two-phase read (or a differential reference column) cancels Vt and Vds^2
I_corr = (array_current(Vt + x_sig) - array_current(np.full(n, Vt))) / beta
ref = np.correlate(x_sig, y_sig, mode="full")   # sum_{i-j = k-(n-1)} x_i y_j
print("Part C  |array - np.correlate| / |ref| =",
      np.linalg.norm(I_corr - ref) / np.linalg.norm(ref))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
h = np.sqrt(3) / 2
P = lambda i, j: (i - 0.5 * j, h * j)            # triangular lattice coords
A = ax[0]
for i in range(n):
    A.plot(*zip(P(i, -0.6), P(i, n - 0.4)), color="crimson", lw=2)
for j in range(n):
    A.plot(*zip(P(-0.6, j), P(n - 0.4, j)), color="gold", lw=2)
for k in range(K):
    pts = [P(i, j) for i, j, kk in nodes if kk == k]
    pts = sorted(pts)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    if len(pts) == 1:
        x1, y1 = x0 + 0.25, y0 + h * 0.5; x0, y0 = x0 - 0.25, y0 - h * 0.5
    A.plot([x0, x1], [y0, y1], color="limegreen", lw=2)
    A.text(x0 - 0.15, y0 - 0.3, f"c{k}", color="green", fontsize=8)
for i, j, k in nodes:
    A.plot(*P(i, j), "ko", ms=5)
A.set_aspect("equal"); A.axis("off")
A.set_title("Rhombus tri-grid: triple point (i,j) lies on c-line k = i - j + n-1")
B = ax[1]
B.stem(np.arange(K) - (n - 1), ref, linefmt="C0-", markerfmt="C0o",
       basefmt=" ", label="np.correlate(x, y)")
B.plot(np.arange(K) - (n - 1), I_corr, "rx", ms=10, label="c-line currents")
B.set_xlabel("lag  (k - (n-1))"); B.set_ylabel("value")
B.set_title("Gated tri-grid computes correlation of two runtime vectors")
B.legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
