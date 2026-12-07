"""
Simulation of Rachel's tri-grid: a three-family (triangular) memristor array.

Geometry
--------
Three wire families:
  A-lines  i = 0..N-1   (pink in the sketch,  inputs V_a)
  B-lines  j = 0..N-1   (yellow in the sketch, V_b / I_b)
  C-lines  k = 0..2N-2  (green in the sketch,  V_c / I_c)

A triple junction exists wherever an A, B and C line are concurrent.
In a triangular lattice this happens exactly when  k = i + j.
At each junction (i, j, k=i+j) we place a floating conductive island
connected to the three wires through three memristive conductances
gA, gB, gC  (a "star" / Y junction).

We assemble the full nodal Laplacian and solve Kirchhoff exactly,
then test three operating modes against closed-form predictions.
"""

import numpy as np

rng = np.random.default_rng(42)
N = 5                      # lines per A and B family (matches the sketch, 0..4)
NC = 2 * N - 1             # C-lines needed to cover all k = i+j

# ---- node indexing -------------------------------------------------------
# 0..N-1          : A lines
# N..2N-1         : B lines
# 2N..2N+NC-1     : C lines
# 2N+NC ...       : one floating island per triple junction
junctions = [(i, j, i + j) for i in range(N) for j in range(N)]
M = len(junctions)
nA, nB, nC = N, N, NC
n_lines = nA + nB + nC
n_nodes = n_lines + M

def A_(i): return i
def B_(j): return nA + j
def C_(k): return nA + nB + k
def ISL(m): return n_lines + m

def build_laplacian(gA, gB, gC):
    """gA, gB, gC: arrays of length M (per-junction star conductances)."""
    L = np.zeros((n_nodes, n_nodes))
    def add_edge(p, q, g):
        if g <= 0:
            return
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for m, (i, j, k) in enumerate(junctions):
        add_edge(ISL(m), A_(i), gA[m])
        add_edge(ISL(m), B_(j), gB[m])
        add_edge(ISL(m), C_(k), gC[m])
    return L

def solve(L, driven):
    """driven: dict {node: voltage}. Returns (V, I_inj) full vectors.
    Free nodes carry zero injected current."""
    D = np.array(sorted(driven))
    F = np.array([n for n in range(n_nodes)
                  if n not in driven and L[n, n] > 0])  # drop isolated nodes
    VD = np.array([driven[n] for n in D])
    V = np.zeros(n_nodes)
    V[D] = VD
    if len(F):
        V[F] = np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, D)] @ VD)
    return V, L @ V   # I_inj = L V  (current injected externally at each node)

ok = lambda a, b: np.allclose(a, b, rtol=1e-9, atol=1e-12)

# =========================================================================
# MODE 1: drive A with x, hold B and C at virtual ground.
# Claim: one input vector x yields TWO matrix-vector products at once:
#   I_b = G_ab^T x   and   I_c = G_ac^T x
# where the effective pairwise conductances come from the star-delta
# transform:  G_ab = gA*gB/(gA+gB+gC)  etc. at each junction.
# =========================================================================
gA = rng.uniform(0.1, 1.0, M)
gB = rng.uniform(0.1, 1.0, M)
gC = rng.uniform(0.1, 1.0, M)
x = rng.uniform(-1, 1, N)

L = build_laplacian(gA, gB, gC)
driven = {A_(i): x[i] for i in range(N)}
driven.update({B_(j): 0.0 for j in range(N)})
driven.update({C_(k): 0.0 for k in range(NC)})
V, Iinj = solve(L, driven)
# current sensed by a virtual-ground TIA on an output line = -(I_inj) there
Ib = np.array([-Iinj[B_(j)] for j in range(N)])
Ic = np.array([-Iinj[C_(k)] for k in range(NC)])

Gab = np.zeros((N, N)); Gac = np.zeros((N, NC))
for m, (i, j, k) in enumerate(junctions):
    s = gA[m] + gB[m] + gC[m]
    Gab[i, j] += gA[m] * gB[m] / s
    Gac[i, k] += gA[m] * gC[m] / s
print("MODE 1 — simultaneous dual MVM from one input")
print("  I_b == Gab^T x :", ok(Ib, Gab.T @ x))
print("  I_c == Gac^T x :", ok(Ic, Gac.T @ x))
print("  Gab is a FULL arbitrary N x N matrix (all i,j pairs present):",
      np.all(Gab > 0))

# =========================================================================
# MODE 2: convolution hardwired by geometry.
# Program the junction on B-line j so the effective A->C conductance is w_j
# (set gB=0 i.e. B-branch off; gA=gC=2*w_j gives series conductance w_j).
# Then with A driven by x and C at virtual ground:
#   I_c(k) = sum_{i+j=k} w_j x_i = (w * x)[k]   -- full linear convolution!
# Every junction on B-line j holds the SAME weight w_j, and B-line j is a
# physical bus touching exactly those junctions -> one write refreshes a
# whole Toeplitz diagonal.
# =========================================================================
w = rng.uniform(0.05, 0.5, N)          # a conductance kernel (positive)
gA2 = np.array([2 * w[j] for (_, j, _) in junctions])
gC2 = gA2.copy()
gB2 = np.zeros(M)
L2 = build_laplacian(gA2, gB2, gC2)
driven2 = {A_(i): x[i] for i in range(N)}
driven2.update({C_(k): 0.0 for k in range(NC)})
# B lines float (disconnected anyway since gB=0); exclude them from driving
V2, Iinj2 = solve(L2, driven2)
Ic2 = np.array([-Iinj2[C_(k)] for k in range(NC)])
conv = np.convolve(w, x)               # length 2N-1
print("\nMODE 2 — geometric convolution")
print("  I_c == np.convolve(w, x) :", ok(Ic2, conv))
print("  analog currents :", np.round(Ic2, 6))
print("  numpy convolve  :", np.round(conv, 6))

# =========================================================================
# MODE 3: divisive normalization for free.
# Same programming as Mode 2, but now the C-lines FLOAT and we read their
# voltages with a high-impedance sense amp. A floating line settles to the
# conductance-weighted mean of what it sees:
#   V_c(k) = sum_{i+j=k} w_j x_i / sum_{i+j=k} w_j
# i.e. a NORMALIZED convolution (division done by physics, not circuitry).
# =========================================================================
driven3 = {A_(i): x[i] for i in range(N)}
V3, _ = solve(L2, driven3)             # B and C lines + islands all float
Vc3 = np.array([V3[C_(k)] for k in range(NC)])
num = np.convolve(w, x)
den = np.convolve(w, np.ones(N))
print("\nMODE 3 — normalized convolution on floating C-lines")
print("  V_c == (w*x)/(w*1) :", ok(Vc3, num / den))

# =========================================================================
# MODE 4: the third wire as a built-in write-select terminal.
# Write voltage Vw on B-line j*, all A and C lines clamped to 0.
# Voltage reaching each junction's devices:
#   on B-line j*: island sits at Vw*gB/(gA+gB+gC) -> full programming stress
#   elsewhere:    island at 0                     -> zero disturb
# (with A/C clamped, junctions are electrically independent: no sneak paths)
# =========================================================================
gA4 = rng.uniform(0.1, 1.0, M); gB4 = rng.uniform(0.1, 1.0, M)
gC4 = rng.uniform(0.1, 1.0, M)
L4 = build_laplacian(gA4, gB4, gC4)
jstar, Vw = 2, 1.0
driven4 = {A_(i): 0.0 for i in range(N)}
driven4.update({B_(j): (Vw if j == jstar else 0.0) for j in range(N)})
driven4.update({C_(k): 0.0 for k in range(NC)})
V4, _ = solve(L4, driven4)
stress_sel = [V4[ISL(m)] for m, (_, j, _) in enumerate(junctions) if j == jstar]
stress_un  = [abs(V4[ISL(m)]) for m, (_, j, _) in enumerate(junctions) if j != jstar]
print("\nMODE 4 — write select via the third family")
print("  island voltage on selected B-line  :",
      np.round(stress_sel, 4))
print("  max |island voltage| off-line (disturb):", max(stress_un))
