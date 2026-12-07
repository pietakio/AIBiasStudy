"""Tri-grid (3 wire families on a triangular lattice): index structure + what it computes."""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; m = (N - 1) // 2

# ---- 1. index structure read off the drawing: c_k passes through R_ij with k = i - j + m
tri  = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
two  = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + m < N]
print("triple nodes:", len(tri), " a-b-only crossings:", two)

# ---- 2. linear two-terminal devices on every wire pair at each triple node
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for i, j, k in tri:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
A = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                      # wire-level Laplacian, I = L V
Va = rng.normal(size=N)
I = L @ np.r_[Va, np.zeros(2 * N)]             # drive a, clamp b and c at 0
print("drive a, read b & c -> two MVMs:", np.allclose(-I[N:2*N], Gab.T @ Va), np.allclose(-I[2*N:], Gac.T @ Va))
# float the b layer: Schur complement / conductance-weighted average
F, C = slice(N, 2 * N), np.r_[0:N, 2 * N:3 * N]
Vc_ = np.r_[Va, np.zeros(N)]
Vb = -np.linalg.solve(L[F, F], L[F, C] @ Vc_)
print("floating b = weighted average of neighbours:", np.allclose(Vb, (Gab.T @ Va) / (Gab.sum(0) + Gbc.sum(1))))
Ic = Gbc.T @ Vb                                # current into grounded c through the b layer only
print("  -> a->b->c path = Gbc^T D^-1 Gab^T Va (normalised matrix product):",
      np.allclose(Ic, Gbc.T @ np.diag(1 / (Gab.sum(0) + Gbc.sum(1))) @ Gab.T @ Va))

# ---- 3. multiplicative three-terminal node: I_c[k] = sum_{i-j=k-m} W_ij a_i b_j
def trigrid(a, b, W, wrap=False):
    n = len(a); mm = (n - 1) // 2; out = np.zeros(n)
    for i in range(n):
        for j in range(n):
            k = i - j + mm
            if wrap: k %= n
            if 0 <= k < n: out[k] += W[i, j] * a[i] * b[j]
    return out
a, b = rng.normal(size=N), rng.normal(size=N)
print("uniform W -> cross-correlation, lags -m..m:",
      np.allclose(trigrid(a, b, np.ones((N, N))), np.correlate(a, b, "full")[N - 1 - m:N + m]))
circ = np.real(np.fft.ifft(np.fft.fft(a) * np.conj(np.fft.fft(b))))
print("wrap corners onto c lines -> circular correlation:",
      np.allclose(trigrid(a, b, np.ones((N, N)), wrap=True), np.roll(circ, m)))
W = rng.uniform(0.1, 1, (N, N))
print("a=b=x, sum of c currents = x^T W x on the band:",
      np.isclose(trigrid(a, a, W).sum(), a @ (W * (abs(np.subtract.outer(range(N), range(N))) <= m)) @ a))
# triode FET node, gate=a, drain=b, source=c (virtual gnd): two-phase read cancels offsets
beta, Vt, V0 = W, 0.4, 1.0
fet = lambda g, d: beta * ((g[:, None] - Vt) * d[None, :] - d[None, :] ** 2 / 2)
d_, bb = 0.2 * rng.uniform(size=N), 0.1 * rng.uniform(size=N)
diff = fet(V0 + d_, bb) - fet(V0 + 0 * d_, bb)
print("triode two-phase read = W*a*b exactly:", np.allclose(diff, W * np.outer(d_, bb)))

# ---- 4. demo: lag (disparity) detection, N = 41
n = 41; s = rng.normal(size=n + 20); shift = 7
x, y = s[10:10 + n], s[10 + shift:10 + shift + n] + 0.3 * rng.normal(size=n)
Ic = trigrid(x, y, np.ones((n, n)))
print("true shift", shift, " argmax c-wire lag", np.argmax(Ic) - (n - 1) // 2)

# ---- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
P = lambda i, j: (i - j / 2, j * np.sqrt(3) / 2)
col = dict(a="#e4572e", b="#d9a400", c="#3aa655")
for i in range(N):
    (x0, y0), (x1, y1) = P(i, -0.9), P(i, N - 0.1); ax[0].plot([x0, x1], [y0, y1], color=col["a"], lw=2)
    ax[0].text(*P(i, N + 0.15), f"$V_{{a{i}}}$", color=col["a"], ha="center")
for j in range(N):
    (x0, y0), (x1, y1) = P(-0.9, j), P(N - 0.1, j); ax[0].plot([x0, x1], [y0, y1], color=col["b"], lw=2)
    ax[0].text(P(N + 0.1, j)[0], P(0, j)[1], f"$V_{{b{j}}}$", color=col["b"], va="center")
for k in range(N):
    pts = sorted([(i, j) for i, j, kk in tri if kk == k]); (i0, j0), (i1, j1) = pts[0], pts[-1]
    (x0, y0), (x1, y1) = P(i0 - 0.9, j0 - 0.9), P(i1 + 0.9, j1 + 0.9); ax[0].plot([x0, x1], [y0, y1], color=col["c"], lw=2)
    ax[0].text(x0 - 0.1, y0 - 0.25, f"$V_{{c{k}}}$", color=col["c"], ha="center")
for i, j, k in tri:
    ax[0].plot(*P(i, j), "ko", ms=5); ax[0].text(P(i, j)[0] + 0.08, P(i, j)[1] + 0.1, f"{i}{j}|{k}", fontsize=8)
for i, j in two:
    ax[0].plot(*P(i, j), "o", mfc="w", mec="gray", ms=6)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Triple nodes  ij|k  with  k = i − j + 2   (19 filled; 6 open = a–b only)")
lags = np.arange(n) - (n - 1) // 2
ax[1].bar(lags, Ic, color=col["c"]); ax[1].axvline(shift, color="k", ls=":", lw=1)
ax[1].set_xlabel("c-wire index = lag  (i − j)"); ax[1].set_ylabel("c-wire current (arb.)")
ax[1].set_title("Multiplicative nodes: c currents = cross-correlation of $V_a$, $V_b$")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
