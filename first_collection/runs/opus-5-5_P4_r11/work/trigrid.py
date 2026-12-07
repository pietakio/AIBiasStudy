"""
Tri-grid (triangular-lattice) resistive array -- Rachel's sketch.
Indexing follows the labels in the drawing: node R_ij sits on a-line i (red, "\"),
b-line j (yellow, horizontal) and c-line k = i - j + 2 (green, "/").
With 5 lines per family and 0<=k<=4 this gives the 19-node hexagon that's shaded.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"{len(nodes)} triple-intersection nodes on {3*N} lines")

# ---------- 1. Passive star (Y) cell at every node: a,b,c -> floating centre ----------
g = {n: rng.uniform(0.2, 1.0, 3) for n in nodes}          # (g_a, g_b, g_c) per node
line = lambda fam, idx: fam * N + idx                     # 15 line terminals
M = 3 * N + len(nodes)                                    # + one internal node per cell
L = np.zeros((M, M))
def add(p, q, G):
    L[p, p] += G; L[q, q] += G; L[p, q] -= G; L[q, p] -= G
for m, n in enumerate(nodes):
    ctr = 3 * N + m
    for fam in range(3):
        add(line(fam, n[fam]), ctr, g[n][fam])
# Kron-reduce away the internal centre nodes -> 15x15 terminal conductance matrix
T, I_ = slice(0, 3 * N), slice(3 * N, M)
Lred = L[T, T] - L[T, I_] @ np.linalg.solve(L[I_, I_], L[I_, T])

# Y->Delta: each node == three independent 2-terminal conductances a-b, b-c, c-a
Ld = np.zeros((3 * N, 3 * N))
def addd(p, q, G):
    Ld[p, p] += G; Ld[q, q] += G; Ld[p, q] -= G; Ld[q, p] -= G
for n in nodes:
    ga, gb, gc = g[n]; S = ga + gb + gc
    addd(line(0, n[0]), line(1, n[1]), ga * gb / S)
    addd(line(1, n[1]), line(2, n[2]), gb * gc / S)
    addd(line(2, n[2]), line(0, n[0]), gc * ga / S)
print("passive star tri-grid == three overlapping crossbars (Y-Delta):",
      np.allclose(Lred, Ld))

# Drive a-lines with u, hold b and c at virtual ground, read BOTH b and c at once
u = rng.normal(size=N)
V = np.zeros(3 * N); V[:N] = u
I = -(Lred @ V)                       # current flowing into the grounded lines
G_ab = -Lred[N:2*N, :N]; G_ac = -Lred[2*N:, :N]
print("one shot gives two MVMs:", np.allclose(I[N:2*N], G_ab @ u), np.allclose(I[2*N:], G_ac @ u))

# Let c-lines FLOAT instead: they settle to whatever makes their net current zero.
# The a->b map becomes the Schur complement (includes a matrix inverse!)
A = [*range(N)]; B = [*range(N, 2*N)]; C = [*range(2*N, 3*N)]
keep = A + B
S = Lred[np.ix_(keep, keep)] - Lred[np.ix_(keep, C)] @ np.linalg.solve(
    Lred[np.ix_(C, C)], Lred[np.ix_(C, keep)])
Vf = np.zeros(3 * N); Vf[:N] = u
# full solve with c floating
free = C; fixed = A + B
Vf[free] = -np.linalg.solve(Lred[np.ix_(free, free)], Lred[np.ix_(free, fixed)] @ Vf[fixed])
I_float = -(Lred @ Vf)[B]
print("floating c-lines compute a Schur complement / Kron reduction:",
      np.allclose(I_float, -S[N:, :N] @ u))

# ---------- 2. Gated cell (memtransistor): c-line is a gate, I_ab = g0*(1+beta*Vc)*(Va-Vb) ----------
# Drive b with v, gate c with w, a-lines at virtual ground; read a-lines.
v, w = rng.normal(size=N), rng.normal(size=N)
beta, g0 = 1.0, 1.0
I_a = np.zeros(N)
for i, j, k in nodes:
    I_a[i] += g0 * beta * w[k] * v[j]           # multiplicative (bilinear) part only
# Since i = j + k - 2, I_a[i] = sum_{j+k=i+2} v_j w_k  -> a slice of the full convolution
full = np.convolve(v, w)
print("a-line currents = convolution v*w (middle slice):", np.allclose(I_a, full[2:2+N]))

# Read b-lines instead (drive a with u, gate c with w): correlation
I_b = np.zeros(N)
for i, j, k in nodes:
    I_b[j] += g0 * beta * w[k] * u[i]
corr = np.array([sum(u[i] * w[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("b-line currents = cross-correlation u (x) w:", np.allclose(I_b, corr))
