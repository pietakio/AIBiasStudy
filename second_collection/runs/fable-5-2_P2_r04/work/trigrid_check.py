"""Numerical checks for the tri-grid (three wire families A, B, C) resistive network.

Each wire is one node. Two-terminal conductances sit at A-B, B-C and A-C crossings.
"""
import numpy as np

rng = np.random.default_rng(0)


def laplacian(GAB, GBC, GAC):
    nA, nB = GAB.shape
    nC = GBC.shape[1]
    n = nA + nB + nC
    W = np.zeros((n, n))
    a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
    W[a, b] = GAB
    W[b, c] = GBC
    W[a, c] = GAC
    W = W + W.T
    return np.diag(W.sum(1)) - W, (a, b, c)


# ---------------------------------------------------------------- check 1
# A driven, C at virtual ground, B floating. Claim:
#   I_C = (GAC^T + GBC^T D_B^-1 GAB^T) V_A,  D_B = diag(row sums of B wires)
nA, nB, nC = 6, 3, 5
GAB, GBC, GAC = rng.uniform(1e-6, 1e-4, (nA, nB)), rng.uniform(1e-6, 1e-4, (nB, nC)), rng.uniform(1e-6, 1e-4, (nA, nC))
L, (a, b, c) = laplacian(GAB, GBC, GAC)
VA = rng.uniform(-0.2, 0.2, nA)
VC = np.zeros(nC)
# solve KCL on floating B nodes
VB = np.linalg.solve(L[b, b], -(L[b, a] @ VA + L[b, c] @ VC))
V = np.concatenate([VA, VB, VC])
I_C = -(L @ V)[c]  # current flowing into the virtual-ground C wires
DB = np.diag(GAB.sum(0) + GBC.sum(1))
Geff = GAC + GAB @ np.linalg.inv(DB) @ GBC
print("check 1  max |I_C - Geff^T V_A| / |I_C| :", np.abs(I_C - Geff.T @ VA).max() / np.abs(I_C).max())
print("         rank of the B-mediated term     :", np.linalg.matrix_rank(GAB @ np.linalg.inv(DB) @ GBC), "(nB =", nB, ")")
print("         floating V_B inside [min,max] of driven nodes:", VB.min() >= min(VA.min(), 0), VB.max() <= max(VA.max(), 0))

# ---------------------------------------------------------------- check 2
# Signed weights in one footprint: +v on A, -v on B, read C.
GAB0 = np.zeros((4, 4)); GAC, GBC = rng.uniform(0, 1, (4, 5)), rng.uniform(0, 1, (4, 5))
v = rng.uniform(-1, 1, 4)
L, (a, b, c) = laplacian(GAB0, GBC, GAC)
V = np.concatenate([v, -v, np.zeros(5)])
print("check 2  signed MVM error:", np.abs(-(L @ V)[c] - (GAC - GBC).T @ v).max())

# ---------------------------------------------------------------- check 3
# Sneak-path shunt on one selected A-B cell, all devices at G_on, unselected wires floating.
def read_conductance(N, tri):
    G = 1.0
    GAB = np.full((N, N), G)
    GBC = np.full((N, N), G if tri else 0.0)
    GAC = np.full((N, N), G if tri else 0.0)
    L, _ = laplacian(GAB, GBC, GAC)
    if not tri:
        L = L[:2 * N, :2 * N]
    n = L.shape[0]
    src, snk = 0, N  # A_0 and B_0
    keep = [k for k in range(n) if k != snk]
    rhs = np.zeros(n); rhs[src] = 1.0
    Vv = np.zeros(n); Vv[keep] = np.linalg.solve(L[np.ix_(keep, keep)], rhs[keep])
    return 1.0 / Vv[src]  # effective conductance seen between the selected pair


print("check 3  effective read conductance / G_on (ideal = 1):")
for N in (8, 32, 128):
    print(f"         N={N:4d}  bilayer {read_conductance(N, False):8.2f}   tri-grid {read_conductance(N, True):8.2f}")

# ---------------------------------------------------------------- check 4
# Triple-point geometry: C wire k passes over the A-B crossing (i, j) iff i + j = k.
# With a multiplying (three-terminal) junction whose current is collected on C:
#   I_k = sum_{i+j=k} T_ij a_i b_j   ->  plain convolution when T = 1.
N = 7
a_, b_ = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
I = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I[i + j] += a_[i] * b_[j]
print("check 4  anti-diagonal collection == np.convolve:", np.allclose(I, np.convolve(a_, b_)))

# verify the incidence statement geometrically: three line families at 0/60/120 degrees
ang = np.deg2rad([90, 210, 330])           # normals of the three families
nrm = np.stack([np.cos(ang), np.sin(ang)], 1)   # n_A + n_B + n_C = 0
ok = True
for i in range(-3, 4):
    for j in range(-3, 4):
        p = np.linalg.solve(nrm[:2], [i, j])      # crossing of A_i (n_A.x = i) and B_j
        ok &= np.isclose(nrm[2] @ p, -(i + j))    # lies on C wire with index -(i+j)
print("         crossing (A_i, B_j) lies on C_{-(i+j)} for all i, j:", bool(ok))
