"""Tri-grid crossbar: geometry + three quick computational checks."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5

# ---------- 1. Geometry: three line families at 60 degrees ------------------
# Line m of family f:  n_f . p = (m - 2).  b horizontal, a falling, c rising.
ang = {"a": np.deg2rad(30), "b": np.deg2rad(90), "c": np.deg2rad(330)}
nrm = {f: np.array([np.cos(t), np.sin(t)]) for f, t in ang.items()}
off = lambda m: m - (N - 1) / 2


def cross(f, m, g, n):
    M = np.array([nrm[f], nrm[g]])
    return np.linalg.solve(M, [off(m), off(n)])


triple, pair_only = {}, []
for i in range(N):
    for j in range(N):
        p = cross("a", i, "b", j)
        kf = nrm["c"] @ p + (N - 1) / 2          # which c-line passes here?
        k = int(round(kf))
        if abs(kf - k) < 1e-9 and 0 <= k < N:
            triple[(i, j)] = k
        else:
            pair_only.append((i, j))

print(f"a-b crossings: {N*N}, triple points: {len(triple)}, a-b only: {len(pair_only)}")
rule = {k - (i - j) for (i, j), k in triple.items()}
print("k - (i - j) over all triple points:", rule)

# figure
fig, ax = plt.subplots(figsize=(7, 7))
col = {"a": "tab:red", "b": "goldenrod", "c": "tab:green"}
for f in "abc":
    d = np.array([-nrm[f][1], nrm[f][0]])
    for m in range(N):
        p0 = nrm[f] * off(m)
        ax.plot(*np.array([p0 - 4.6 * d, p0 + 4.6 * d]).T, color=col[f], lw=2)
        ax.text(*(p0 + 4.9 * d), f"{f}{m}", color=col[f], ha="center", va="center", fontsize=11)
for (i, j), k in triple.items():
    p = cross("a", i, "b", j)
    ax.plot(*p, "o", color="k", ms=15, mfc="white")
    ax.text(*p, f"{i}{j}{k}", ha="center", va="center", fontsize=6.5)
for (i, j) in pair_only:
    ax.plot(*cross("a", i, "b", j), "s", color="gray", ms=7)
ax.set_title("Tri-grid: triple points labelled (a,b,c) indices — always c = a − b + 2\n"
             "grey squares: a–b-only crossings")
ax.set_aspect("equal"); ax.axis("off")
fig.savefig("trigrid_geometry.png", dpi=150, bbox_inches="tight")

# ---------- 2. Linear pairwise devices: full nodal solve vs. formula --------
A = rng.uniform(0.1, 1, (N, N))   # G between a_i and b_j
B = rng.uniform(0.1, 1, (N, N))   # G between b_j and c_k
C = rng.uniform(0.1, 1, (N, N))   # G between c_k and a_i
W = np.block([[np.zeros((N, N)), A, C.T],
              [A.T, np.zeros((N, N)), B],
              [C, B.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W                      # Kirchhoff: I = L V
ia, ib, ic = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)

Va = rng.normal(size=N)
# mode: drive a, ground b, FLOAT c (I_c = 0)
Vc = np.linalg.solve(L[np.ix_(ic, ic)], -L[np.ix_(ic, ia)] @ Va)
V = np.concatenate([Va, np.zeros(N), Vc])
Ib_full = (L @ V)[ib]
Dc = np.diag(C.sum(1) + B.sum(0))
Ib_formula = -(A.T + B @ np.linalg.inv(Dc) @ C) @ Va
print("floating-c: nodal solve == -(A^T + B Dc^-1 C) Va ?", np.allclose(Ib_full, Ib_formula))
print("floating c voltages are weighted averages, inside input range?",
      bool(Vc.max() <= max(Va.max(), 0) and Vc.min() >= min(Va.min(), 0)))

# ---------- 3. Gated 3-terminal devices at the triple points ----------------
# device (i,j,k): current into c_k  =  G_ij * x_i * z_j   (multiplicative cell)
x, z = rng.normal(size=N), rng.normal(size=N)
y = np.zeros(N)
for (i, j), k in triple.items():
    y[k] += x[i] * z[j]
print("hexagon, unit weights: c-currents == cross-correlation(x, z)?",
      np.allclose(y, np.correlate(x, z, "same")))
ac = np.zeros(N)
for (i, j), k in triple.items():
    ac[k] += x[i] * x[j]
print("same signal on a and b -> autocorrelation of x?",
      np.allclose(ac, np.correlate(x, x, "same")))

# flip the a numbering -> rule becomes i + j = const + k  -> convolution.
# Use a parallelogram patch (all N^2 a-b crossings, 2N-1 c-lines) for the full product.
p, q = rng.integers(-5, 6, N), rng.integers(-5, 6, N)
prod = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        prod[i + j] += p[i] * q[j]
print("parallelogram patch: polynomial product?", np.allclose(prod, np.polymul(p[::-1], q[::-1])[::-1]))
circ = prod[:N].copy(); circ[: N - 1] += prod[N:]           # tie c_k to c_{k+N}
print("tie c_k to c_(k+N): circular convolution (FFT check)?",
      np.allclose(circ, np.fft.ifft(np.fft.fft(p) * np.fft.fft(q)).real))
