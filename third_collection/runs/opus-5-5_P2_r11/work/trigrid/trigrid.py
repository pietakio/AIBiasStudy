"""Tri-grid (triangular 3-family crossbar) check, geometry from sketch:
lines a_i, b_j, c_k (i,j,k = 0..4); triple vertex at (i,j) iff |i-j|<=2, with k = i-j+2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
verts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple vertices:", len(verts))          # expect 19 (hexagon of side 3)

# ---- Case 1: passive Y-network (3 memristors to a floating node) at each vertex ----
nL, nV = 3 * N, len(verts)                      # line nodes: a 0..4, b 5..9, c 10..14
L = np.zeros((nL + nV,) * 2)
gY = rng.uniform(0.1, 1.0, (nV, 3))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for v, (i, j, k) in enumerate(verts):
    for t, line in enumerate((i, N + j, 2 * N + k)):
        add(line, nL + v, gY[v, t])
# Kron-reduce the floating centre nodes -> 15x15 terminal conductance matrix
A, B, D = L[:nL, :nL], L[:nL, nL:], L[nL:, nL:]
G = A - B @ np.linalg.solve(D, B.T)
print("terminal matrix symmetric (reciprocal):", np.allclose(G, G.T))
# Y->Delta: pairwise conductances g_x g_y / (g_a+g_b+g_c)
Gd = np.zeros((nL, nL))
for v, (i, j, k) in enumerate(verts):
    ga, gb, gc = gY[v]; S = ga + gb + gc
    for p, q, g in ((i, N + j, ga * gb / S), (N + j, 2 * N + k, gb * gc / S), (i, 2 * N + k, ga * gc / S)):
        Gd[p, q] -= g; Gd[q, p] -= g; Gd[p, p] += g; Gd[q, q] += g
print("equals superposition of three pairwise crossbars (Y-Delta):", np.allclose(G, Gd))
Gab = -G[:N, N:2*N]
print("a-b coupling matrix sparsity pattern (banded, |i-j|<=2):\n", (np.abs(Gab) > 1e-12).astype(int))

# ---- Case 2: three-terminal device (c line gates an a-b channel), triode region ----
# I_ab = w * (V_c - V_th) * (V_a - V_b); b lines held at virtual ground
x = rng.normal(size=N); z = rng.normal(size=N); w = 1.0; Vth = 0.0
Ib = np.zeros(N)
for (i, j, k) in verts:
    Ib[j] += w * (z[k] - Vth) * x[i]
# k = i - j + 2  ->  I_b[j] = sum_i x_i z_{i-j+2} = cross-correlation at lag 2-j
ref = np.array([sum(x[i] * z[i + 2 - j] for i in range(N) if 0 <= i + 2 - j < N) for j in range(N)])
print("b-line currents equal cross-correlation of x and z (lags -2..2):", np.allclose(Ib, ref))
full = np.correlate(z, x, mode="full")         # lags -(N-1)..(N-1)
print("matches np.correlate central lags:", np.allclose(Ib[::-1], full[N-1-2:N+2]))
