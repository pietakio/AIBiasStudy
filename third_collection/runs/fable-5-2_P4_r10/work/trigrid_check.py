"""Checks for the tri-grid idea: geometry, passive (2-terminal) mode, multiplying (3-terminal) mode."""
import numpy as np

rng = np.random.default_rng(0)
N = 5
s3 = np.sqrt(3)

# ---------- 1. Geometry: which c-wire passes through the crossing of a_i and b_j? ----------
# b_j: horizontal, y = j*s3/2.  a_i: slope -sqrt(3).  c_k: slope +sqrt(3).  (as in the drawing)
def ab_point(i, j):
    y = j * s3 / 2
    x = i - j / 2            # a_i moves left by 1/2 per row going up
    return x, y

def c_index(x, y):
    # c_k passes through x = (k - 2) + y/sqrt(3)  -> chosen so c_0 passes through R02
    return x - y / s3 + 2

print("c-wire index through each a_i/b_j crossing (rows: j=4..0, cols: i=0..4):")
K = np.zeros((N, N), int)
for j in range(N):
    for i in range(N):
        k = c_index(*ab_point(i, j))
        assert abs(k - round(k)) < 1e-9
        K[i, j] = round(k)
for j in reversed(range(N)):
    print("  ", ["c%d" % K[i, j] if 0 <= K[i, j] < N else " . " for i in range(N)])
assert all(K[i, j] == i - j + 2 for i in range(N) for j in range(N))
inside = (K >= 0) & (K < N)
print("triple points inside hexagon:", inside.sum(), "| a-b crossings with no c wire:", (~inside).sum())
print("-> c_k runs along the diagonal i - j = k - 2 of the a x b matrix\n")

# ---------- 2. Passive mode: three pairwise conductances at each triple point ----------
# G_ab[i,j], G_ac[i,k], G_bc[j,k]; only entries that correspond to a real triple point exist.
G_ab = rng.uniform(0.1, 1, (N, N)) * inside
G_ac = np.zeros((N, N)); G_bc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        if inside[i, j]:
            G_ac[i, K[i, j]] = rng.uniform(0.1, 1)
            G_bc[j, K[i, j]] = rng.uniform(0.1, 1)

# Full nodal analysis: nodes = [a(5), b(5), c(5)]
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(i, N + j, G_ab[i, j]); add(i, 2 * N + j, G_ac[i, j]); add(N + i, 2 * N + j, G_bc[i, j])

Va = rng.uniform(-1, 1, N)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# (i) b and c both at virtual ground: two independent MVMs at once
Ib = G_ab.T @ Va; Ic = G_ac.T @ Va
V = np.concatenate([Va, np.zeros(2 * N)])
assert np.allclose(-(L @ V)[b], Ib) and np.allclose(-(L @ V)[c], Ic)
print("passive, b & c grounded : I_b = G_ab^T V_a and I_c = G_ac^T V_a simultaneously  OK")

# (ii) b floating, c at virtual ground: solve KCL at b nodes
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic_full = -(L[c, a] @ Va + L[c, b] @ Vb)
D = G_ab.sum(0) + G_bc.sum(1)
Ic_formula = (G_ac.T + G_bc.T @ np.diag(1 / D) @ G_ab.T) @ Va
assert np.allclose(Ic_full, Ic_formula)
print("passive, b floating     : I_c = [G_ac^T + G_bc^T D^-1 G_ab^T] V_a               OK")

# superposition still holds in the voltages (it's a linear network)
Va2 = rng.uniform(-1, 1, N)
f = lambda v: (G_ac.T + G_bc.T @ np.diag(1 / D) @ G_ab.T) @ v
assert np.allclose(f(Va + Va2), f(Va) + f(Va2))
print("                          (linear in voltages, but a *product* of conductance matrices)\n")

# ---------- 3. Multiplying 3-terminal element at each triple point ----------
# channel between a_i and b_j, gated by the c wire through that point: I_ij = g_ij * Vc[k] * Va[i]
Vc = rng.uniform(0, 1, N)
g = np.ones((N, N))
Ib = np.array([sum(g[i, j] * Va[i] * Vc[K[i, j]] for i in range(N) if inside[i, j]) for j in range(N)])
ref = np.correlate(Vc, Va, mode="same")[::-1]      # cross-correlation of the two voltage vectors
print("3-terminal, uniform g   : I_b =", np.round(Ib, 4))
print("np.correlate(Vc, Va)    :      ", np.round(ref, 4))
assert np.allclose(Ib, ref)
print("-> one settling step = full cross-correlation of two analog vectors  OK")

# the effective a->b matrix programmed by the c wires is Toeplitz (constant along diagonals)
M = np.array([[Vc[K[i, j]] if inside[i, j] else 0 for j in range(N)] for i in range(N)])
print("\neffective a->b matrix set by the 5 c-voltages (banded Toeplitz):")
print(np.round(M, 2))
