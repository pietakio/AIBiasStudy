"""Tri-grid crossbar: sanity checks on the geometry in Rachel's drawing.

Three wire families A, B, C (5 wires each). From the drawing, wire c_k passes
through the crossing of a_i and b_j when k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
OFFSET = 2

# ---- 1. geometry: which crossings are triple points? -----------------------
triple = [(i, j, i - j + OFFSET) for i in range(N) for j in range(N)
          if 0 <= i - j + OFFSET < N]
ab_only = [(i, j) for i in range(N) for j in range(N)
           if not 0 <= i - j + OFFSET < N]
print(f"A-B crossings: {N*N}, triple points: {len(triple)}, A-B only: {ab_only}")

# ---- 2. two-terminal devices on every pair at each crossing ----------------
GAB = rng.uniform(0.1, 1.0, (N, N))          # every a_i meets every b_j
GAC = np.zeros((N, N))
GBC = np.zeros((N, N))
for i, j, k in triple:
    GAC[i, k] = rng.uniform(0.1, 1.0)
    GBC[j, k] = rng.uniform(0.1, 1.0)

# Full nodal (Laplacian) matrix over the 15 wires, order A, B, C
W = np.block([[np.zeros((N, N)), GAB, GAC],
              [GAB.T, np.zeros((N, N)), GBC],
              [GAC.T, GBC.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

VA = rng.normal(size=N)

# (a) everything driven: B and C at virtual ground -> two MVMs from one input
V = np.concatenate([VA, np.zeros(2 * N)])
I = -L @ V                                   # current flowing INTO each wire's sink
print("all driven:  I_B == GAB^T VA:", np.allclose(I[B], GAB.T @ VA),
      "| I_C == GAC^T VA:", np.allclose(I[C], GAC.T @ VA))

# (b) B floating: solve KCL on B, read current at grounded C
VB = np.linalg.solve(L[B, B], -L[B, A] @ VA)
V = np.concatenate([VA, VB, np.zeros(N)])
IC = -(L @ V)[C]
D = np.diag(GAB.sum(0) + GBC.sum(1))         # total conductance on each B wire
Geff = GAC.T + GBC.T @ np.linalg.inv(D) @ GAB.T
print("B floating:  I_C == (GAC^T + GBC^T D^-1 GAB^T) VA:", np.allclose(IC, Geff @ VA))
print("             KCL residual on B:", np.abs((L @ V)[B]).max())

# ---- 3. gated (three-terminal) device at each triple point -----------------
# channel between a_i and b_j, conductance g_ij * V_c,k  (linear-gate idealisation)
g = np.ones((N, N))
a, c = rng.normal(size=N), rng.normal(size=N)
IB = np.zeros(N)
for i, j, k in triple:
    IB[j] += g[i, j] * c[k] * a[i]           # b wires at virtual ground
full = np.correlate(a, c, mode="full")       # all lags
lags = np.arange(-(N - 1), N)
want = np.array([full[np.where(lags == j - OFFSET)[0][0]] for j in range(N)])
print("gated cells: I_B[j] == cross-correlation of a and c at lag (j-2):",
      np.allclose(IB, want))

# ---- 4. sneak paths: shortest parasitic path between a_0 and b_0 -----------
import networkx as nx
def shortest_sneak(Wm):
    Gr = nx.from_numpy_array((Wm > 0).astype(int))
    Gr.remove_edge(0, N)                     # remove the direct a_0-b_0 device
    return nx.shortest_path_length(Gr, 0, N)
Wbip = W.copy(); Wbip[C, :] = 0; Wbip[:, C] = 0
print("shortest sneak path a0->b0, devices in series: bipartite =",
      shortest_sneak(Wbip), "| tri-grid =", shortest_sneak(W))
