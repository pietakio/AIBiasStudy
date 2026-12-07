"""Tri-grid (triangular-lattice) resistive network: nodal-analysis checks."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
# Line indices: a_i, b_j, c_k.  From Rachel's drawing: triple points where k = i - j + 2 (|i-j|<=2) -> 19 nodes.
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(triple))
# Every pair of non-parallel lines crosses exactly once in the plane; device at each crossing (Delta model).
Gab = rng.uniform(0.1, 1, (N, N)); Gbc = rng.uniform(0.1, 1, (N, N)); Gac = rng.uniform(0.1, 1, (N, N))

def laplacian(Gab, Gbc, Gac):
    L = np.zeros((3*N, 3*N)); A, B, C = 0, N, 2*N
    for (P, Q, G) in [(A, B, Gab), (B, C, Gbc), (A, C, Gac)]:
        for p in range(N):
            for q in range(N):
                g = G[p, q]; u, v = P+p, Q+q
                L[u,u]+=g; L[v,v]+=g; L[u,v]-=g; L[v,u]-=g
    return L

# Experiment 1: drive a with x, hold b at virtual ground (0 V), leave c FLOATING. Read currents into b.
L = laplacian(Gab, Gbc, Gac)
x = rng.uniform(-1, 1, N)
a, b, c = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)
# solve for floating c voltages: L_cc Vc = -L_ca x - L_cb*0
Vc = np.linalg.solve(L[np.ix_(c, c)], -L[np.ix_(c, a)] @ x)
V = np.concatenate([x, np.zeros(N), Vc])
I_b_sim = -(L @ V)[b]          # current flowing out of the network into the virtual grounds
Dc = Gbc.sum(0) + Gac.sum(0)    # total conductance on each c line
I_b_pred = Gab.T @ x + Gbc @ np.diag(1/Dc) @ Gac.T @ x
print("floating-c readout matches  Gab^T x + Gbc D^-1 Gac^T x :", np.allclose(I_b_sim, I_b_pred))

# Experiment 2: gated (memtransistor-style) triple nodes: I(i->j) = W_ij * h_k * x_i, k = i-j+2
h = rng.uniform(0, 1, N); W = np.ones((N, N))
I_b = np.zeros(N)
for (i, j, k) in triple: I_b[j] += W[i, j] * h[k] * x[i]
# compare with cross-correlation of two DYNAMIC vectors x and h
ref = np.array([sum(x[i]*h[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
print("gated tri-grid output:", np.round(I_b, 4))
print("= sliding correlation of x with kernel h:", np.allclose(I_b, ref))
