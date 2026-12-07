"""
Tri-grid (triangular / tripartite) memristor network analysis.
Three wire families a, b, c. Triple points where a_i, b_j, c_k meet
satisfy i + j + k = s (isometric-grid concurrency condition).
At each triple point: a delta of three memristors (a-b, b-c, c-a).
"""
import numpy as np

rng = np.random.default_rng(7)
n = 6          # wires per family
s = n - 1      # concurrency constant -> triangular patch of n(n+1)/2 nodes

# --- enumerate triple points -------------------------------------------------
nodes = [(i, j, s - i - j) for i in range(n) for j in range(n)
         if 0 <= s - i - j < n]
print(f"{len(nodes)} triple points (vs n^2={n*n} in a crossbar, n^3={n**3} full tensor)")

# --- random positive conductances for the three devices at each node ---------
g_ab = {nd: rng.uniform(0.1, 1.0) for nd in nodes}
g_bc = {nd: rng.uniform(0.1, 1.0) for nd in nodes}
g_ca = {nd: rng.uniform(0.1, 1.0) for nd in nodes}

# --- build full 3n x 3n conductance Laplacian over wire-nodes ----------------
# node ordering: a_0..a_{n-1}, b_0..b_{n-1}, c_0..c_{n-1}
N = 3 * n
L = np.zeros((N, N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for (i, j, k) in nodes:
    a, b, c = i, n + j, 2 * n + k
    add(a, b, g_ab[(i, j, k)])
    add(b, c, g_bc[(i, j, k)])
    add(c, a, g_ca[(i, j, k)])

# coupling matrices (nonneg weights)
A = np.zeros((n, n))   # A[j,i] : a_i -> b_j
B = np.zeros((n, n))   # B[k,j] : b_j -> c_k
C = np.zeros((n, n))   # C[k,i] : a_i -> c_k
for (i, j, k) in nodes:
    A[j, i] += g_ab[(i, j, k)]
    B[k, j] += g_bc[(i, j, k)]
    C[k, i] += g_ca[(i, j, k)]

Va = rng.normal(size=n)

# ============ MODE 1: drive a, virtual-ground b AND c  =======================
# read currents on b: should be I_b = A @ Va   (and also drive c -> sum of two MVMs)
Vc = rng.normal(size=n)
# solve with a,c fixed, b fixed at 0, compute current INTO each b wire
V = np.concatenate([Va, np.zeros(n), Vc])
I = L @ V                      # current injected at each node to hold these voltages
I_b_read = -I[n:2*n]           # current flowing from network into the virtual grounds
pred = A @ Va + B.T @ Vc
print("\nMODE 1  (drive a and c, read b at virtual ground):")
print("  I_b = A@Va + B^T@Vc ?  max err =", np.max(np.abs(I_b_read - pred)))

# ============ MODE 2: drive a, FLOAT b, read c at virtual ground =============
# prediction: I_c = (C + B D^{-1} A) Va   with D = diag(total conductance on b_j)
D = np.diag(A.sum(axis=1) + B.sum(axis=0))
# solve network: unknown Vb from KCL=0 on b rows
Lbb = L[n:2*n, n:2*n]
rhs = -(L[n:2*n, :n] @ Va + L[n:2*n, 2*n:] @ np.zeros(n))
Vb = np.linalg.solve(Lbb, rhs)
V = np.concatenate([Va, Vb, np.zeros(n)])
I = L @ V
I_c_read = -I[2*n:]
pred2 = (C + B @ np.linalg.inv(D) @ A) @ Va
print("\nMODE 2  (drive a, float b, read c): passive two-layer product")
print("  I_c = (C + B D^-1 A) @ Va ?  max err =", np.max(np.abs(I_c_read - pred2)))
P = np.linalg.inv(D) @ A
print("  row sums of D^-1 A (sub-stochastic 'routing' matrix):",
      np.round(P.sum(axis=1), 3))

# ============ MODE 3: gated 3-terminal devices -> convolution ================
# If each triple point holds a device whose a-b conductance is modulated by
# wire c (e.g. transistor gate on c), current collected on c_k when driving
# a and b is  I_c[k] ~ sum_{i+j = s-k} w_ijk * Va_i * Vb_j  -> convolution!
x = rng.normal(size=n)
y = rng.normal(size=n)
I_c = np.zeros(n)
for (i, j, k) in nodes:            # unit weights w_ijk = 1
    I_c[k] += x[i] * y[j]
conv = np.convolve(x, y)           # length 2n-1, index m = i+j
# geometry picks out m = s - k = n-1-k  ->  I_c[k] = conv[n-1-k]
print("\nMODE 3  (gated devices, drive a & b, collect on c):")
print("  I_c[k] == conv(x,y)[n-1-k] ?  max err =",
      np.max(np.abs(I_c - conv[s::-1][:n])))
print("  I_c      =", np.round(I_c, 4))
print("  conv rev =", np.round(conv[s::-1][:n], 4))
