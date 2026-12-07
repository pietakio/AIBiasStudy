"""Numerical checks for the tri-grid (three wire families at 0/60/120 deg) analysis.

1. Geometry: where three line families meet at common points, the third index is
   fixed by the other two (k = i + j).
2. Linear network, family B floating: output currents equal a Schur complement
   of the network Laplacian,  I_C = -(G_CA + G_CB D_B^-1 G_BA) V_A.
3. Linear network, B and C both floating: V_C = P V_A with P row-stochastic,
   involving a genuine matrix inverse (resolvent over B<->C round trips).
4. Bilinear (three-terminal) elements at triple points: the C-family currents
   are a weighted convolution of the A and B input vectors.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- 1. geometry --------------------------------------------------
# Family A: lines parallel to e2, indexed by i (lattice coordinate along e1)
# Family B: lines parallel to e1, indexed by j (lattice coordinate along e2)
# Family C: lines parallel to (e1 - e2), i.e. at 120 deg; perpendicular n_C.
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
dC = e1 - e2                                  # direction of C wires
nC = np.array([-dC[1], dC[0]])                # normal to C wires
nC /= nC @ e1                                 # scale so that spacing index is integer
ok = True
for i in range(N):
    for j in range(N):
        p = i * e1 + j * e2                   # A_i meets B_j here
        k = nC @ p                            # which C line passes through p
        ok &= np.isclose(k, i + j)
print("1. triple points satisfy k = i + j:", ok)
print("   wires: A =", N, " B =", N, " C =", 2 * N - 1, " sites =", N * N)

# ---------- helpers -------------------------------------------------------
def laplacian(GAB, GBC, GAC):
    nA, nB = GAB.shape
    nC_ = GBC.shape[1]
    n = nA + nB + nC_
    W = np.zeros((n, n))
    A = slice(0, nA); B = slice(nA, nA + nB); C = slice(nA + nB, n)
    W[A, B] = GAB; W[B, A] = GAB.T
    W[B, C] = GBC; W[C, B] = GBC.T
    W[A, C] = GAC; W[C, A] = GAC.T
    return np.diag(W.sum(1)) - W, (A, B, C)

# Offset ("kagome") arrangement: every pair of families crosses at its own
# site, so all three conductance matrices are independent and dense.
GAB = rng.uniform(1e-6, 1e-4, (N, N))
GBC = rng.uniform(1e-6, 1e-4, (N, N))
GAC = rng.uniform(1e-6, 1e-4, (N, N))
L, (A, B, C) = laplacian(GAB, GBC, GAC)
VA = rng.uniform(-0.2, 0.2, N)

# ---------- 2. A driven, C at virtual ground, B floating ------------------
VC = np.zeros(N)
# full nodal solve for the floating B nodes
VB = np.linalg.solve(L[B, B], -(L[B, A] @ VA + L[B, C] @ VC))
I_C = L[C, A] @ VA + L[C, B] @ VB + L[C, C] @ VC     # current leaving C nodes into network
DB = np.diag(GAB.sum(0) + GBC.sum(1))
M_eff = GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T
print("2. I_C = -(G_CA + G_CB D_B^-1 G_BA) V_A :", np.allclose(I_C, -M_eff @ VA))
print("   effective matrix entrywise non-negative:", bool((M_eff >= 0).all()))
# rank of the indirect path when only r of the B wires are connected
r = 2
GABr = GAB.copy(); GABr[:, r:] = 0
GBCr = GBC.copy(); GBCr[r:, :] = 0
DBr = np.diag(GABr.sum(0) + GBCr.sum(1) + 1e-30)
ind = GBCr.T @ np.linalg.inv(DBr) @ GABr.T
print("   rank of indirect (via-B) term using", r, "B wires:", np.linalg.matrix_rank(ind, tol=1e-12))

# ---------- 3. A driven, B and C floating ---------------------------------
F = np.r_[np.arange(N, 2 * N), np.arange(2 * N, 3 * N)]
VF = np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, np.arange(N))] @ VA)
P_full = np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, np.arange(N))])
P_C = P_full[N:, :]
print("3. V_C = P V_A; rows of P sum to 1:", np.allclose(P_C.sum(1), 1),
      "; P >= 0:", bool((P_C >= -1e-15).all()))
DC = np.diag(GAC.sum(0) + GBC.sum(0))
PCB = np.linalg.inv(DC) @ GBC.T          # C -> B hop probabilities
PBC = np.linalg.inv(DB) @ GBC            # B -> C
PCA = np.linalg.inv(DC) @ GAC.T
PBA = np.linalg.inv(DB) @ GAB.T
P_formula = np.linalg.solve(np.eye(N) - PCB @ PBC, PCA + PCB @ PBA)
print("   P = (I - P_CB P_BC)^-1 (P_CA + P_CB P_BA):", np.allclose(P_C, P_formula))
# Monte-Carlo: absorbing random walk started on C wire 0
T = np.block([[np.zeros((N, N)), PBC], [PCB, np.zeros((N, N))]])   # among floating (B,C)
R = np.vstack([PBA, PCA])                                         # floating -> A (absorbing)
hits = np.zeros(N); trials = 40000
for _ in range(trials):
    s = N  # index of C_0 in the (B,C) ordering
    while True:
        probs = np.r_[T[s], R[s]]
        nxt = rng.choice(3 * N, p=probs / probs.sum())
        if nxt >= 2 * N:
            hits[nxt - 2 * N] += 1; break
        s = nxt
print("   random-walk absorption freq vs P[0]: max abs diff =",
      float(np.abs(hits / trials - P_C[0]).max()))

# ---------- 4. bilinear elements at triple points -------------------------
x = rng.uniform(0, 1, N); y = rng.uniform(0, 1, N)
g = np.ones((N, N))
out = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out[i + j] += g[i, j] * x[i] * y[j]   # element at site (i,j) feeds C wire i+j
print("4. uniform g: C currents == convolve(x, y):", np.allclose(out, np.convolve(x, y)))
g = rng.uniform(0, 1, (N, N))
out = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out[i + j] += g[i, j] * x[i] * y[j]
ref = np.array([sum(g[i, k - i] * x[i] * y[k - i] for i in range(N) if 0 <= k - i < N)
                for k in range(2 * N - 1)])
print("   general g: C_k = sum_{i+j=k} g_ij x_i y_j (anti-diagonal sums):", np.allclose(out, ref))
