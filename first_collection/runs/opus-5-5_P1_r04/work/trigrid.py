"""Tri-grid (three-family, triangular-lattice) crossbar: geometry + three computing modes.

Indexing follows the hand drawing: node R_ij = a_i ∩ b_j, and c-line k runs along the
diagonal i - j = k - (s-1).  Hexagon of side s  ->  N = 2s-1 lines per family.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)


def lattice(s):
    N = 2 * s - 1
    nodes = [(i, j, i - j + s - 1) for i in range(N) for j in range(N) if abs(i - j) <= s - 1]
    return N, nodes


# ---------------------------------------------------------------- 1. geometry
for s in (3, 5, 10, 50):
    N, nodes = lattice(s)
    print(f"s={s:3d}  N={N:4d} lines/family  nodes={len(nodes):6d}  (3N^2+1)/4={(3*N*N+1)//4}"
          f"   square crossbar w/ same 3N terminals: {(3*N/2)**2:.0f} cells")

# ---------------------------------------------------------------- 2. passive linear network
# Each node = star (Y) of three random conductances to its a, b, c line.
s = 3
N, nodes = lattice(s)
M = len(nodes)
T = 3 * N                                  # terminals: a0..a4, b0..b4, c0..c4
n_tot = T + M
L = np.zeros((n_tot, n_tot))
gY = rng.uniform(0.1, 1.0, size=(M, 3))    # (g_a, g_b, g_c) per node


def add(L, p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g


for n, (i, j, k) in enumerate(nodes):
    centre = T + n
    for f, line in enumerate((i, N + j, 2 * N + k)):
        add(L, centre, line, gY[n, f])

# Kron reduction (Schur complement) onto the 3N line terminals = Dirichlet-to-Neumann map
A, B, D = L[:T, :T], L[:T, T:], L[T:, T:]
R = A - B @ np.linalg.solve(D, B.T)
print("\nresponse matrix symmetric:", np.allclose(R, R.T), "  rows sum to 0:", np.allclose(R.sum(1), 0))

# Star-mesh (Y->Delta) prediction: three overlaid ordinary crossbars
Gab, Gbc, Gca = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    ga, gb, gc = gY[n]; S = ga + gb + gc
    Gab[i, j] = ga * gb / S; Gbc[j, k] = gb * gc / S; Gca[k, i] = gc * ga / S
print("a-b block == -Gab:", np.allclose(R[:N, N:2*N], -Gab),
      "  b-c block == -Gbc:", np.allclose(R[N:2*N, 2*N:], -Gbc),
      "  c-a block == -Gca:", np.allclose(R[2*N:, :N], -Gca))
# Drive a, virtual-ground b and c: two MVMs at once
Va = rng.normal(size=N)
V = np.concatenate([Va, np.zeros(2 * N)])
I = -R @ V   # current flowing *into* the virtual-ground lines
print("I_b == Gab^T Va:", np.allclose(I[N:2*N], Gab.T @ Va), "  I_c == Gca Va:", np.allclose(I[2*N:], Gca @ Va))

# ---------------------------------------------------------------- 3. multiplicative cells -> correlation
# Three-terminal cell: current = w * x_i * y_j  (e.g. gated cell, or subthreshold MOSFET with
# gate on a, source on b: I ∝ exp(κVa/UT)·exp(-Vb/UT) — a translinear product), drained into c_k.
s = 21
N, nodes = lattice(s)
true_lag = 7
src = rng.normal(size=N + 40)
x = src[20:20 + N]
y = src[20 - true_lag:20 - true_lag + N] + 0.5 * rng.normal(size=N)   # y is x delayed, + noise
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += x[i] * y[j]
lags = np.arange(N) - (s - 1)
ref = np.correlate(x, y, mode="full")           # index n <-> lag n-(N-1)
ref = ref[(N - 1) - (s - 1):(N - 1) + s]
print("\ntri-grid c-line currents == np.correlate(x, y) for lags -20..20:", np.allclose(Ic, ref))
print("peak at lag", lags[np.argmax(Ic)], "(true delay", true_lag, ")")

# ---------------------------------------------------------------- 4. sparse readout / ghosts
def ghosts(nhits, s, trials=4000, views=3):
    N, nodes = lattice(s)
    node_arr = np.array(nodes)
    tot = 0
    for _ in range(trials):
        hits = node_arr[rng.choice(len(node_arr), nhits, replace=False)]
        fa, fb, fc = set(hits[:, 0]), set(hits[:, 1]), set(hits[:, 2])
        cand = [n for n in nodes if n[0] in fa and n[1] in fb and (views == 2 or n[2] in fc)]
        tot += len(cand) - nhits
    return tot / trials

ks = [1, 2, 3, 4, 6, 8]
g2 = [ghosts(k, 21, views=2) for k in ks]
g3 = [ghosts(k, 21, views=3) for k in ks]
print("\nmean ghost candidates (N=41 lines/family):")
for k, a, b in zip(ks, g2, g3):
    print(f"  {k} hits: a+b only {a:6.2f}   a+b+c {b:6.3f}")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
s = 3; N, nodes = lattice(s)
e1, e2 = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])   # i along b-lines, j up along a-lines
P = lambda i, j: i * e1 + j * e2
cols = {"a": "tab:red", "b": "gold", "c": "tab:green"}
for t in range(N):
    p = np.array([P(t, j) for j in range(N) if abs(t - j) <= s - 1]); ax[0].plot(*p.T, c=cols["a"], lw=3)
    p = np.array([P(i, t) for i in range(N) if abs(i - t) <= s - 1]); ax[0].plot(*p.T, c=cols["b"], lw=3)
    p = np.array([P(i, j) for i, j, k in nodes if k == t]); ax[0].plot(*p.T, c=cols["c"], lw=3)
for i in range(N):
    for j in range(N):
        p = P(i, j)
        if abs(i - j) <= s - 1:
            ax[0].plot(*p, "ko", ms=5); ax[0].annotate(f"R{i}{j}", p, (4, 4), textcoords="offset points", fontsize=8)
        else:
            ax[0].plot(*p, "o", mfc="none", mec="grey"); ax[0].annotate(f"R{i}{j}", p, (4, 4), textcoords="offset points", fontsize=8, color="grey")
ax[0].set_title("Your lattice: a (red), b (yellow), c (green)\nc-line k = diagonal i−j = k−2; grey = no c-line")
ax[0].set_aspect("equal"); ax[0].axis("off")

ax[1].stem(lags, Ic)
ax[1].axvline(-true_lag, color="r", ls="--", label=f"y = x delayed by {true_lag}  →  expect m = −{true_lag}")
ax[1].set_xlabel("c-line index → lag  m = i − j"); ax[1].set_ylabel("c-line current (a.u.)")
ax[1].set_title("Multiplicative cells: c-lines output the\ncross-correlation of two live inputs (N=41)")
ax[1].legend()

ax[2].plot(ks, g2, "o-", label="read a + b only (ordinary crossbar)")
ax[2].plot(ks, g3, "s-", label="read a + b + c (tri-grid)")
ax[2].set_xlabel("simultaneous active nodes"); ax[2].set_ylabel("mean ghost candidates")
ax[2].set_title("Line-sum readout of a sparse pattern:\nthird direction removes ghosts"); ax[2].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
