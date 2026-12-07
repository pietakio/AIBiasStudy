"""Tri-grid (triangular-lattice) memristor array: index structure + two operating modes.

Rachel's drawing, as I read it:
  a-lines (red)    index i = 0..4, slanting down-right
  b-lines (yellow) index j = 0..4, horizontal
  c-lines (green)  index k = 0..4, slanting up-right
Device R_ij sits where a_i meets b_j; the green line through it is k = i - j + 2.
So the c-lines run along the DIAGONALS of the a x b matrix, and the hexagon is the band |i - j| <= 2.
"""
import numpy as np
import matplotlib.pyplot as plt

N, off = 5, 2
rng = np.random.default_rng(0)
verts = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"{len(verts)} three-way vertices (hexagon of side 3 has 19)")

# ---------- Mode A: passive, each vertex = star of 3 memristors to a floating node ----------
Ga, Gb, Gc = (rng.uniform(1, 10, len(verts)) for _ in range(3))
Va = rng.normal(size=N)
Ib, Ic = np.zeros(N), np.zeros(N)
for n, (i, j, k) in enumerate(verts):                  # b and c lines held at virtual ground
    Vn = Ga[n] * Va[i] / (Ga[n] + Gb[n] + Gc[n])      # Millman's theorem for the floating node
    Ib[j] += Gb[n] * Vn
    Ic[k] += Gc[n] * Vn

# Star -> delta: G_ab = Ga*Gb/sum etc.  Prediction: just two ordinary crossbar matvecs.
W_ab, W_ac = np.zeros((N, N)), np.zeros((N, N))
for n, (i, j, k) in enumerate(verts):
    S = Ga[n] + Gb[n] + Gc[n]
    W_ab[i, j] = Ga[n] * Gb[n] / S
    W_ac[i, k] = Ga[n] * Gc[n] / S
print("passive  I_b == W_ab^T Va :", np.allclose(Ib, W_ab.T @ Va))
print("passive  I_c == W_ac^T Va :", np.allclose(Ic, W_ac.T @ Va))
print("  -> linear passive tri-grid = three pairwise crossbars sharing nodes (no 3-way products)")

# ---------- Mode B: gated, c-line voltage modulates the a->b conductance ----------
# I_ab = W_ij * g(V_c,k) * V_a,i with k = i - j + 2; take g linear in V_c (small-signal).
x = rng.normal(size=N)        # input on a-lines
h = rng.normal(size=N)        # *runtime* kernel on c-lines (voltages, not stored weights)
W = np.ones((N, N))           # stored conductances all equal
y = np.zeros(N)
for (i, j, k) in verts:
    y[j] += W[i, j] * h[k] * x[i]
y_ref = np.array([sum(h[i - j + off] * x[i] for i in range(N) if 0 <= i - j + off < N) for j in range(N)])
print("gated    I_b == windowed correlation of x with c-line vector h :", np.allclose(y, y_ref))
# same thing written as a Toeplitz matrix built from h
T = np.array([[h[i - j + off] if 0 <= i - j + off < N else 0 for j in range(N)] for i in range(N)])
print("gated    I_b == (W ⊙ Toeplitz(h))^T x :", np.allclose(y, (W * T).T @ x))

# ---------- Figure ----------
fig, ax = plt.subplots(figsize=(7, 6))
P = lambda i, j: np.array([i - 0.5 * j, j * np.sqrt(3) / 2])  # triangular-lattice embedding
for i in range(N):
    p = np.array([P(i, j) for j in range(N) if 0 <= i - j + off < N]); ax.plot(*p.T, c="tab:red", lw=2)
for j in range(N):
    p = np.array([P(i, j) for i in range(N) if 0 <= i - j + off < N]); ax.plot(*p.T, c="gold", lw=2)
for k in range(N):
    p = np.array([P(i, i - k + off) for i in range(N) if 0 <= i - k + off < N]); ax.plot(*p.T, c="tab:green", lw=2)
for (i, j, k) in verts:
    ax.plot(*P(i, j), "ko", ms=5)
    ax.annotate(f"{i}{j}{k}", P(i, j), xytext=(4, 4), textcoords="offset points", fontsize=8)
ax.set_title("Tri-grid vertices labelled (a,b,c) = (i, j, i-j+2)\nred=a, yellow=b, green=c: green lines are the diagonals of the a×b matrix")
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_indices.png", dpi=150)
print("saved trigrid_indices.png")
