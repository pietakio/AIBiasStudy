"""Tri-grid crossbar: geometry as read from the sketch, plus two junction models.
Vertex (i,j) = crossing of a-line i and b-line j; c-line through it is k = i - j + 2.
Triple junctions exist only where 0 <= k <= 4  (|i-j| <= 2): the shaded hexagon, 19 sites.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
V = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple-junction sites:", len(V), "of", N * N, "a-b crossings")

# ---- Model 1: passive Y (star) junction, all 3N lines voltage-clamped (TIAs) ----
g = rng.uniform(0.1, 1.0, size=(len(V), 3))        # (g_a, g_b, g_c) per vertex
def currents(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in zip(V, g):
        Vx = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga+gb+gc)  # island node
        Ia[i] += ga*(Vx-Va[i]); Ib[j] += gb*(Vx-Vb[j]); Ic[k] += gc*(Vx-Vc[k])
    return np.concatenate([Ia, Ib, Ic])
# Extract the full 3N x 3N response matrix and check it is a weighted graph Laplacian
L = np.column_stack([currents(*np.split(e, 3)) for e in np.eye(3*N)])
x = rng.normal(size=3*N)
print("linear (superposition holds):", np.allclose(currents(*np.split(x, 3)), L @ x))
print("symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0))
# Off-diagonal blocks = three ordinary crossbars with star-mesh weights g_p g_q / S
print("rank of a->b block:", np.linalg.matrix_rank(L[N:2*N, :N]),
      "| b<->c block nonzeros:", np.count_nonzero(np.abs(L[N:2*N, 2*N:]) > 1e-12),
      "| a<->c nonzeros:", np.count_nonzero(np.abs(L[:N, 2*N:]) > 1e-12))

# ---- Model 2: multiplicative (3-terminal) junction: I = w_ij * x_i * y_j, summed on c ----
x, y = rng.normal(size=N), rng.normal(size=N)
w = np.ones((N, N))
Ic = np.zeros(N)
for (i, j, k) in V:
    Ic[k] += w[i, j] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[N-1-2:N-1+3]   # lags i-j = -2..+2
print("\nmultiplicative junction, uniform w, read on c-lines:")
print("  I_c          =", np.round(Ic, 4))
print("  xcorr(x,y)   =", np.round(ref, 4), " match:", np.allclose(Ic, ref))
# Opposite c-line orientation (k = i + j) gives linear convolution instead
Ic2 = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        Ic2[i+j] += x[i]*y[j]
print("  k=i+j variant equals np.convolve:", np.allclose(Ic2, np.convolve(x, y)))
