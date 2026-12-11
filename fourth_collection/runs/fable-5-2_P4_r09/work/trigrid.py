import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; s3 = np.sqrt(3)

# ---- 1. Geometry: three line families at 60 deg, as in Richard's drawing ----
# line = (point, direction). b_j horizontal; a_i slope -sqrt3; c_k slope +sqrt3
h = s3/2
b = [((0, j*h), (1, 0)) for j in range(N)]
a = [((i - 1.0, 0), (-0.5, h)) for i in range(N)]      # a_i hits b_0 at x=i-1
c = [((1.0 - k + 0, 0), (0.5, h)) for k in range(N)]   # placeholder, fixed below
# choose c offsets so c_0 passes through (a0,b2),(a1,b3),(a2,b4) like the sketch
def X(l1, l2):
    (p, d), (q, e) = l1, l2
    t = np.linalg.solve(np.array([d, [-e[0], -e[1]]]).T, np.subtract(q, p))
    return np.add(p, t[0]*np.array(d))
p02 = X(a[0], b[2])
c = [((p02[0] - 2*h/s3 + k, 0), (0.5, h)) for k in range(N)]
def on(pt, l):
    (p, d) = l; v = np.subtract(pt, p); return abs(v[0]*d[1] - v[1]*d[0]) < 1e-9
triples = [(i, j, k) for i in range(N) for j in range(N) for k in range(N) if on(X(a[i], b[j]), c[k])]
print("triple points:", len(triples), "| a-b crossings with no c line:", N*N - len(triples))
print("rule k = i - j + 2 holds for all:", all(k == i - j + 2 for i, j, k in triples))
print("pairwise-only a-b crossings:", sorted(set(itertools.product(range(N), repeat=2)) - {(i, j) for i, j, k in triples}))

# ---- 2. Linear two-terminal reading: tripartite network, float one family ----
Gab, Gbc, Gca = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))   # Gab[i,j], Gbc[j,k], Gca[k,i]
n = 3*N; L = np.zeros((n, n))
def add(u, v, g): L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i in range(N):
    for j in range(N):
        add(i, N+j, Gab[i, j]); add(N+i, 2*N+j, Gbc[i, j]); add(2*N+i, j, Gca[i, j])
Va = rng.normal(size=N)
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
# a driven, b virtual ground, c floating  -> brute-force nodal solve
Vc = np.linalg.solve(L[C, C], -L[C, A] @ Va)
Ib = -(L[B, A] @ Va + L[B, C] @ Vc)                # current collected by b lines
Dc = np.diag(Gca.sum(1) + Gbc.sum(0))
Meff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca
print("Schur form  I_b = (Gba + Gbc Dc^-1 Gca) Va :", np.allclose(Ib, Meff @ Va))
print("floating c = normalised weighted mean of a :", np.allclose(Vc, np.linalg.inv(Dc) @ Gca @ Va))

# ---- 3. Multiplicative triple-point device (gate on c, channel a->b) ----
Vc_k = rng.normal(size=N)                           # kernel on the c lines
Ib2 = np.zeros(N)
for i, j, k in triples: Ib2[j] += Vc_k[k] * Va[i]   # ideal I = g0 * Vgate * Vdrain
T = np.zeros((N, N))
for i, j, k in triples: T[j, i] = Vc_k[k]
print("b-line currents == correlate(a, kernel, 'same'):", np.allclose(Ib2, np.correlate(Va, Vc_k[::-1], 'same')) or np.allclose(Ib2, np.convolve(Va, Vc_k, 'same')) or np.allclose(Ib2, np.correlate(Va, Vc_k, 'same')))
print("which:", [nm for nm, v in [("convolve(a,c)", np.convolve(Va, Vc_k, 'same')), ("correlate(a,c)", np.correlate(Va, Vc_k, 'same')), ("convolve(a,c[::-1])", np.convolve(Va, Vc_k[::-1], 'same'))] if np.allclose(Ib2, v)])
print("effective matrix is Toeplitz (constant on diagonals):\n", np.round(T, 2))
# outer-product reading: a and b both inputs, c sums diagonals
Vb = rng.normal(size=N); Ic = np.zeros(N)
for i, j, k in triples: Ic[k] += Va[i]*Vb[j]
print("centre c line = inner product a.b:", np.isclose(Ic[2], Va @ Vb))
print("all c lines = cross-correlation, lags -2..2:", np.allclose(Ic, np.correlate(Va, Vb, 'full')[N-1-2:N-1+3]))

# ---- figure ----
fig, ax = plt.subplots(figsize=(7, 7))
for fam, col, nm in [(a, "tab:red", "a"), (b, "goldenrod", "b"), (c, "tab:green", "c")]:
    for idx, (p, d) in enumerate(fam):
        ts = np.array([-3.2, 5.2]) if nm == "b" else np.array([-2.6, 6.2])
        if nm == "b": ts = np.array([-2.2, 5.4])
        P = np.array(p)[:, None] + np.array(d)[:, None]*ts
        ax.plot(P[0], P[1], color=col, lw=2.5, alpha=.75)
        e = P[:, 1] if nm != "c" else P[:, 0]
        ax.text(e[0], e[1], f" {nm}{idx} ", color=col, fontsize=11, ha="center", va="center", bbox=dict(fc="w", ec="none", pad=0.5))
for i, j, k in triples:
    x, y = X(a[i], b[j]); ax.plot(x, y, "ko", ms=7); ax.text(x+.08, y+.09, f"{i}{j}{k}", fontsize=8)
for i in range(N):
    for j in range(N):
        if abs(i-j) > 2:
            x, y = X(a[i], b[j]); ax.plot(x, y, "o", mfc="w", mec="k", ms=7)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: 19 triple points (label = i j k, with k = i − j + 2)\nopen circles: pairwise-only a–b crossings")
fig.savefig("trigrid_geometry.png", dpi=130, bbox_inches="tight")
