"""Tri-grid toy model.
Lines: a_i (i=0..N-1), b_j (j=0..N-1), c_k (k=0..2N-2).
Triangular lattice => a_i, b_j and c_{i+j} all meet at node (i,j).
Only N^2 triple points exist (not N^3): the third index is forced, k = i + j.
"""
import numpy as np
rng = np.random.default_rng(1)
N = 5
K = 2 * N - 1

# ---------- (1) Passive node: star (Y) of three conductances -> purely linear ----------
ga, gb, gc = rng.uniform(0.5, 2, (3, N, N))
def passive_currents(Va, Vb, Vc):
    """Currents flowing INTO each line from the node stars."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            g = (ga[i, j], gb[i, j], gc[i, j])
            Vn = (g[0]*Va[i] + g[1]*Vb[j] + g[2]*Vc[k]) / sum(g)   # floating centre node
            Ia[i] += g[0]*(Vn - Va[i]); Ib[j] += g[1]*(Vn - Vb[j]); Ic[k] += g[2]*(Vn - Vc[k])
    return np.concatenate([Ia, Ib, Ic])

# Linearity check + extract the (3N-ish x 3N-ish) conductance matrix
M = 2 * N + K
Gmat = np.column_stack([passive_currents(*np.split(e, [N, 2*N])) for e in np.eye(M)])
x, y = rng.normal(size=M), rng.normal(size=M)
lin_err = np.abs(passive_currents(*np.split(x + 2*y, [N, 2*N]))
                 - Gmat @ (x + 2*y)).max()
print(f"[passive] superposition error: {lin_err:.2e}  -> it's linear, just a block Laplacian")
print(f"[passive] symmetric: {np.allclose(Gmat, Gmat.T)}, rows sum to 0: {np.allclose(Gmat.sum(1), 0)}")
# Blocks a-a, b-b, c-c off-diagonals are zero => tripartite graph (crossbar = bipartite)
A, B = slice(0, N), slice(N, 2*N)
print(f"[passive] a-a block off-diagonal all zero: {np.allclose(Gmat[A, A] - np.diag(np.diag(Gmat[A, A])), 0)}")

# ---------- (2) Gated 3-terminal node (memtransistor-like) -> bilinear ----------
# channel between a_i and c_k, gate on b_j:  I = W_ij * Vb_j * (Va_i - Vc_k)
W = np.ones((N, N))                       # uniform weights first
a, b = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic[i + j] += W[i, j] * b[j] * (a[i] - 0.0)   # c lines held at virtual ground
print(f"\n[gated] c-line currents      : {np.round(Ic, 4)}")
print(f"[gated] np.convolve(a, b)    : {np.round(np.convolve(a, b), 4)}")
print(f"[gated] match: {np.allclose(Ic, np.convolve(a, b))}  -> full convolution of TWO live signals in one shot")

# Read the b-side instead (gate on c, channel a-b): correlation at every lag
c = rng.normal(size=K)
Ib = np.array([sum(a[i] * c[i + j] for i in range(N)) for j in range(N)])
ref = np.array([np.dot(a, c[j:j+N]) for j in range(N)])
print(f"[gated] b-readout = sliding dot product (correlation) of a over c: {np.allclose(Ib, ref)}")

# ---------- (3) Passive but square-law device: quarter-square multiplier ----------
# I = g*(dV)^2 (sign-preserving ignored for demo).  Drive a and b into a node, read c.
def sq_node(va, vb): return ((va + vb) / 2) ** 2     # centre of equal-g star ~ average, squared
prod = sq_node(0.7, 0.3) - sq_node(0.7, -0.3)       # two phases (or differential pair of nodes)
print(f"\n[square-law] (a+b)^2-(a-b)^2 trick: {prod:.4f} vs a*b = {0.7*0.3:.4f}")
