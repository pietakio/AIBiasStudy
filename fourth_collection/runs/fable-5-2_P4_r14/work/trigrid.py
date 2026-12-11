"""Tri-grid crossbar: geometry + what it computes. Labelling follows Richard's drawing:
R_ij = crossing of a_i and b_j; c_k passes through it iff k = i - j + (N-1)/2."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
m = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. incidence structure ----------
triple = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + m < N]
print(f"triple points: {len(triple)}   a-b crossings with no c wire: {len(ab_only)} -> {ab_only}")
# every pair of wires from different families crosses exactly once (non-parallel lines)
print(f"two-terminal devices if every pairwise crossing is populated: {3*N*N} on {3*N} wires "
      f"(square crossbar on {3*N} wires: {(3*N/2)**2:.0f})")

# ---------- 2. passive two-terminal memristors (delta at each crossing) ----------
A = rng.uniform(0.1, 1, (N, N))   # a_i - b_j conductances
B = rng.uniform(0.1, 1, (N, N))   # b_j - c_k
C = rng.uniform(0.1, 1, (N, N))   # a_i - c_k
L = np.block([[np.diag(A.sum(1) + C.sum(1)), -A, -C],
              [-A.T, np.diag(A.sum(0) + B.sum(1)), -B],
              [-C.T, -B.T, np.diag(C.sum(0) + B.sum(0))]])
x = rng.uniform(-1, 1, N)
# (i) all wires driven: a = x, b = c = virtual ground  -> two mat-vecs at once
I = L @ np.concatenate([x, np.zeros(N), np.zeros(N)])
print("driven: I_b == -A^T x:", np.allclose(I[N:2*N], -A.T @ x), "  I_c == -C^T x:", np.allclose(I[2*N:], -C.T @ x))
# (ii) b floating: solve Kirchhoff for b voltages, read c
Lbb = L[N:2*N, N:2*N]
vb = np.linalg.solve(Lbb, -L[N:2*N, :N] @ x)
Ic = L[2*N:, :N] @ x + L[2*N:, N:2*N] @ vb
Db = np.diag(A.sum(0) + B.sum(1))
print("b floating: I_c == -(C^T + B^T Db^-1 A^T) x:", np.allclose(Ic, -(C.T + B.T @ np.linalg.inv(Db) @ A.T) @ x))
print("   -> still linear in x: superposition holds:",
      np.allclose(Ic * 2, L[2*N:, :N] @ (2*x) + L[2*N:, N:2*N] @ np.linalg.solve(Lbb, -L[N:2*N, :N] @ (2*x))))

# ---------- 3. three-terminal (gated) device at each triple point ----------
def trigrid(x, y, W, nc=N, off=m):
    """a_i carries x_i, b_j carries y_j, device current W_ij*x_i*y_j is collected on c_k."""
    z = np.zeros(nc)
    for i in range(N):
        for j in range(N):
            k = i - j + off
            if 0 <= k < nc:
                z[k] += W[i, j] * x[i] * y[j]
    return z

x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
ones = np.ones((N, N))
full = np.correlate(x, y, "full")                    # lags -(N-1)..(N-1)
print("\nhexagon (5 c-wires)  == central lags of cross-correlation:", np.allclose(trigrid(x, y, ones), full[N-1-m:N+m]))
print("extended (9 c-wires) == full cross-correlation:           ", np.allclose(trigrid(x, y, ones, 2*N-1, N-1), full))
print("b numbered in reverse == polynomial product (convolution):", np.allclose(trigrid(x, y[::-1], ones, 2*N-1, N-1), np.convolve(x, y)))
W = rng.uniform(0, 1, (N, N))
print("sum over all c wires == bilinear form x^T W y:            ", np.isclose(trigrid(x, y, W, 2*N-1, N-1).sum(), x @ W @ y))
# integer multiplication: 23 * 19 in binary, carries resolved afterwards
p, q = 23, 19
bits = lambda n: np.array([(n >> t) & 1 for t in range(N)], float)
cols = trigrid(bits(p), bits(q)[::-1], ones, 2*N-1, N-1)
print(f"binary partial-product column sums for {p}*{q}: {cols.astype(int)} -> {int(sum(c * 2**t for t, c in enumerate(cols)))}")

# realism: MOSFET in triode as the multiplier, I = W*((Vg-Vt)*Vd - Vd^2/2); y on gate overdrive, x on drain
def triode(x, y, W, vd_scale):
    z = np.zeros(N)
    for (i, j, k) in triple:
        vd = x[i] * vd_scale
        z[k] += W[i, j] * (y[j] * vd - vd**2 / 2) / vd_scale
    return z
ideal = trigrid(x, y, ones)
for s in (0.3, 0.1, 0.03):
    e = np.abs(triode(x, y, ones, s) - ideal).max() / np.abs(ideal).max()
    print(f"triode multiplier, drain swing = {s:.2f} x gate overdrive: worst-case error {100*e:.1f}% of full scale")

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
pos = lambda i, j: (i - m) * np.array([1.0, 0.0]) + (j - m) * np.array([-0.5, np.sqrt(3) / 2])
cols_c = plt.cm.viridis(np.linspace(0.05, 0.95, N))
for i in range(N):
    p0, p1 = pos(i, -1.2), pos(i, N + 0.2); ax[0].plot(*zip(p0, p1), color="#e8707a", lw=2, zorder=1)
    ax[0].text(*pos(i, N + 0.55), f"a{i}", ha="center", color="#c0392b", fontsize=10)
for j in range(N):
    p0, p1 = pos(-1.2, j), pos(N + 0.2, j); ax[0].plot(*zip(p0, p1), color="#e0c020", lw=2, zorder=1)
    ax[0].text(*pos(N + 0.5, j), f"b{j}", va="center", color="#9a7d0a", fontsize=10)
for k in range(N):
    pts = [pos(i, i + m - k) for i in (-1.2, N + 0.2)]
    ax[0].plot(*zip(*pts), color=cols_c[k], lw=2.5, zorder=2)
    ax[0].text(*pos(-1.55, -1.55 + m - k), f"c{k}", ha="center", va="center", color=cols_c[k], fontsize=10, weight="bold")
for (i, j, k) in triple:
    ax[0].scatter(*pos(i, j), s=330, color=cols_c[k], edgecolor="k", zorder=3)
    ax[0].text(*pos(i, j), f"{i}{j}", ha="center", va="center", color="w", fontsize=8, weight="bold", zorder=4)
for (i, j) in ab_only:
    ax[0].scatter(*pos(i, j), s=330, color="w", edgecolor="grey", zorder=3)
    ax[0].text(*pos(i, j), f"{i}{j}", ha="center", va="center", color="grey", fontsize=8, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Your grid: crossing R_ij coloured by the c-wire through it\n(k = i − j + 2; white = a–b crossing with no c-wire)", fontsize=11, pad=14)

lags = np.arange(-(N - 1), N)
ax[1].bar(lags, full, color="lightgrey", edgecolor="grey", label="numpy cross-correlation of x and y (all 9 lags)")
ax[1].scatter(lags[N-1-m:N+m], trigrid(x, y, ones), s=140, color=cols_c, edgecolor="k", zorder=3, label="tri-grid c-wire currents (5 wires, as drawn)")
ax[1].scatter(lags, trigrid(x, y, ones, 2*N-1, N-1), s=30, color="k", marker="x", zorder=4, label="tri-grid with 9 c-wires")
ax[1].set_xlabel("lag  i − j"); ax[1].set_ylabel("summed current (arb. units)"); ax[1].legend(fontsize=9, loc="upper left")
ax[1].set_ylim(0, full.max() * 1.45)
ax[1].set_title("x on a-wires, y on b-wires, read the c-wires", fontsize=11)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
print("\nsaved trigrid.png")
