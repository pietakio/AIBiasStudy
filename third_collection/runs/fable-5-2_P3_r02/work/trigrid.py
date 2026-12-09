"""Tri-grid memristor array: quick checks of what three line families can compute.

Indexing follows Rachel's sketch: R_ij sits where red line a_i crosses yellow line b_j,
and the green line through that point is c_k with k = i - j + (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
OFF = (N - 1) // 2


def k_of(i, j, n=N):
    return i - j + (n - 1) // 2


# ---------- 1. geometry: which (i, j) are triple points? ----------
triple = [(i, j, k_of(i, j)) for i in range(N) for j in range(N) if 0 <= k_of(i, j) < N]
print(f"N={N}: a-b crossings = {N*N}, triple points = {len(triple)}")
for n in (5, 9, 17, 33, 65):
    t = sum(0 <= k_of(i, j, n) < n for i in range(n) for j in range(n))
    print(f"  N={n:3d}: triple points = {t:5d}  ratio to N^2 = {t/n**2:.3f}")

# ---------- 2. two-terminal devices between every pair of families ----------
# Complete tripartite network (25 devices per pair). Node order: a(0..4), b(5..9), c(10..14)
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
A = np.zeros((3 * N, 3 * N))
A[:N, N:2*N] = Gab
A[N:2*N, 2*N:] = Gbc
A[:N, 2*N:] = Gac
A = A + A.T
L = np.diag(A.sum(1)) - A          # conductance Laplacian; I = L V

Va = rng.uniform(-1, 1, N)
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

# (i) drive a, ground b and c: two matrix-vector products at once
V = np.zeros(3 * N); V[a] = Va
I = L @ V
assert np.allclose(-I[b], Gab.T @ Va) and np.allclose(-I[c], Gac.T @ Va)
print("\nclamped mode: I_b = Gab^T Va and I_c = Gac^T Va simultaneously  [ok]")

# (ii) drive a, FLOAT b, ground c: solve KCL on b, then read c
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)     # c is at 0 V
V = np.zeros(3 * N); V[a] = Va; V[b] = Vb
Ic = -(L @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))            # total conductance hanging on each b line
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
assert np.allclose(Ic, Geff @ Va)
print("floating-b mode: I_c = (Gac^T + Gbc^T Db^-1 Gab^T) Va  -> skip path + normalised product  [ok]")

# ---------- 3. one THREE-terminal multiplicative device per triple point ----------
# device current from a_i to c_k is  W_ij * Vb_j * Va_i   (gate on b, channel a->c, c at 0 V)
def trigrid_gated(Va, Vb, W=None):
    n = len(Va)
    Ic = np.zeros(n)
    for i in range(n):
        for j in range(n):
            k = k_of(i, j, n)
            if 0 <= k < n:
                Ic[k] += (1.0 if W is None else W[i, j]) * Va[i] * Vb[j]
    return Ic

Va, Vb = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ic = trigrid_gated(Va, Vb)
ref = np.correlate(Va, Vb, mode="same")
assert np.allclose(Ic, ref)
print("gated mode, uniform weights: I_c == cross-correlation(Va, Vb)  [ok]")
print("   I_c       =", np.round(Ic, 4))
print("   correlate =", np.round(ref, 4))

# effective a->c matrix that the b voltages 'draw'
M = np.zeros((N, N))
for i, j, k in triple:
    M[k, i] = Vb[j]
assert np.allclose(M @ Va, Ic)
print("effective a->c matrix (Toeplitz: constant along diagonals):\n", np.round(M, 2))

# ---------- 4. bigger demo: matched filter ----------
n = 65
template = np.zeros(n); template[n//2-4:n//2+5] = np.hanning(9) * np.sin(np.arange(9) * 1.9)
shift = 14
signal = np.roll(template, shift) + 0.15 * rng.standard_normal(n)
out = trigrid_gated(signal, template)
lag = np.arange(n) - (n - 1) // 2
print(f"\nmatched filter (N={n}): true shift = {shift}, peak of I_c at lag = {lag[np.argmax(out)]}")

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))

# geometry (a lines at -60 deg, b horizontal, c at +60 deg), matching the sketch
e1 = np.array([1.0, 0.0]); e2 = np.array([-0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e1 + j * e2                          # position of R_ij
col = dict(a="#e8506a", b="#e0b400", c="#4caf50")
for i in range(N):   # a_i : fixed i, j varies (extended a bit)
    p, q = P(i, -1.6), P(i, N + 0.6); ax[0].plot(*zip(p, q), color=col["a"], lw=2, zorder=1)
    ax[0].text(*(q + [-.3, .1]), f"$a_{i}$", color=col["a"], fontsize=11)
for j in range(N):   # b_j : fixed j
    p, q = P(-0.6, j), P(N + 0.6, j); ax[0].plot(*zip(p, q), color=col["b"], lw=2, zorder=1)
    ax[0].text(*(q + [.1, -.08]), f"$b_{j}$", color=col["b"], fontsize=11)
for k in range(N):   # c_k : i - j = k - OFF
    d = k - OFF
    p, q = P(d - 1.6, -1.6), P(d + N + 0.6, N + 0.6); ax[0].plot(*zip(p, q), color=col["c"], lw=2, zorder=1)
    ax[0].text(*(p + [-.35, -.3]), f"$c_{k}$", color=col["c"], fontsize=11)
for i in range(N):
    for j in range(N):
        k = k_of(i, j)
        if 0 <= k < N:
            ax[0].scatter(*P(i, j), s=90, c=[plt.cm.viridis(k / (N - 1))], edgecolor="k", zorder=3)
        else:
            ax[0].scatter(*P(i, j), s=40, facecolor="white", edgecolor="gray", zorder=3)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("19 triple points: $k = i - j + 2$\n(colour = which $c$ line; hollow = a–b only)")

im = ax[1].imshow(M, cmap="RdBu_r", vmin=-1, vmax=1)
ax[1].set_xlabel("input line $a_i$"); ax[1].set_ylabel("output line $c_k$")
ax[1].set_title("a→c matrix 'drawn' by 5 gate voltages on b\n(Toeplitz: weight sharing by geometry)")
plt.colorbar(im, ax=ax[1], fraction=0.046)

ax[2].plot(lag, out, "-o", ms=3, color="#7b4fc9", label="tri-grid $I_c$")
ax[2].plot(lag, np.correlate(signal, template, "same"), "k--", lw=0.8, label="numpy correlate")
ax[2].axvline(shift, color="gray", ls=":"); ax[2].set_xlabel("lag  (c-line index − 32)")
ax[2].set_title(f"Matched filter, N={n}: noisy pattern on a,\ntemplate on b, peak appears on c"); ax[2].legend()
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid.png", dpi=130)
print("saved trigrid.png")
