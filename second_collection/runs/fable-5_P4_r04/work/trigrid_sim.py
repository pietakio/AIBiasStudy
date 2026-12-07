"""
Tri-grid analog computing simulation
------------------------------------
Rachel's idea: three wire families (A pink, B yellow, C green) at 60 degrees,
forming a triangular lattice. Each lattice node = a Y (star) of three
memristors, equivalent by Y-Delta to three pairwise conductances
Gab, Gbc, Gca -- all independently programmable.

Geometry (matching the sketch's rhombus patch):
  nodes (i,j), i,j in 0..N-1
  a-line index: i            (N lines)
  b-line index: j            (N lines)
  c-line index: k = i + j    (2N-1 lines)   <-- convolution indexing!

We solve the exact linear circuit (Kirchhoff) treating each wire as one
ideal equipotential node, and test the predicted operating modes.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
Nc = 2 * N - 1
nA, nB, nC = N, N, Nc
nW = nA + nB + nC          # total wire count = 19

# wire global indices
A = np.arange(0, nA)
B = np.arange(nA, nA + nB)
C = np.arange(nA + nB, nW)

# --- programmable junction conductances (positive, like memristors) ---
Gab = rng.uniform(0.1, 1.0, (N, N))   # couples a_i -- b_j at node (i,j)
Gbc = rng.uniform(0.1, 1.0, (N, N))   # couples b_j -- c_{i+j}
Gca = rng.uniform(0.1, 1.0, (N, N))   # couples c_{i+j} -- a_i

# --- build wire-level Laplacian ---
L = np.zeros((nW, nW))
def add(g, p, q):
    L[p, p] += g; L[q, q] += g
    L[p, q] -= g; L[q, p] -= g

for i in range(N):
    for j in range(N):
        k = i + j
        add(Gab[i, j], A[i], B[j])
        add(Gbc[i, j], B[j], C[k])
        add(Gca[i, j], C[k], A[i])

def solve(V_fixed: dict, floating: list):
    """V_fixed: {wire: voltage}; floating wires carry zero external current.
    Returns wire voltages and external currents I_ext = L V.
    Measured readout current at a virtually-grounded wire = -I_ext (into TIA)."""
    V = np.zeros(nW)
    fixed = np.array(sorted(V_fixed))
    V[fixed] = [V_fixed[w] for w in fixed]
    flt = np.array(floating, dtype=int)
    if len(flt):
        V[flt] = np.linalg.solve(L[np.ix_(flt, flt)], -L[np.ix_(flt, fixed)] @ V[fixed])
    return V, L @ V

x = rng.uniform(-1, 1, N)   # input vector on A
y = rng.uniform(-1, 1, N)   # second input vector on B

print("=" * 70)
print("MODE 1: fan-out -- drive A with x, read B and C at virtual ground")
print("=" * 70)
Vf = {A[i]: x[i] for i in range(N)} | {w: 0.0 for w in B} | {w: 0.0 for w in C}
V, Iext = solve(Vf, [])
I_B, I_C = -Iext[B], -Iext[C]
# predictions
pred_B = Gab.T @ x
pred_C = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        pred_C[i + j] += Gca[i, j] * x[i]
print("I_B measured :", np.round(I_B, 6))
print("I_B = Gab^T x:", np.round(pred_B, 6))
print("I_C measured :", np.round(I_C, 6))
print("I_C predicted:", np.round(pred_C, 6))
print("max errors   :", np.abs(I_B - pred_B).max(), np.abs(I_C - pred_C).max())
print("--> ONE drive produces TWO independent MVMs simultaneously.")

print()
print("=" * 70)
print("MODE 2: fusion -- drive A with x AND B with y, read C at virtual gnd")
print("=" * 70)
Vf = {A[i]: x[i] for i in range(N)} | {B[j]: y[j] for j in range(N)} | {w: 0.0 for w in C}
V, Iext = solve(Vf, [])
I_C = -Iext[C]
pred = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        pred[i + j] += Gca[i, j] * x[i] + Gbc[i, j] * y[j]
print("I_C measured :", np.round(I_C, 6))
print("I_C predicted:", np.round(pred, 6))
print("max error    :", np.abs(I_C - pred).max())
print("--> W1 x + W2 y fused in ONE analog step (the RNN primitive).")
print("    Note the Toeplitz/convolution support: I_c[k] only sees i+j=k.")

print()
print("=" * 70)
print("MODE 3: floating layer -- drive A with x, read B, let C FLOAT")
print("=" * 70)
Vf = {A[i]: x[i] for i in range(N)} | {w: 0.0 for w in B}
V, Iext = solve(Vf, list(C))
I_B = -Iext[B]
# predicted effective matrix: Gab^T + Gbc^T D^-1 Gca  (A -> C -> B relay)
M_CA = np.zeros((Nc, N)); M_BC = np.zeros((N, Nc)); d = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        k = i + j
        M_CA[k, i] += Gca[i, j]
        M_BC[j, k] += Gbc[i, j]
        d[k] += Gca[i, j] + Gbc[i, j]
W_eff = Gab.T + M_BC @ np.diag(1.0 / d) @ M_CA
print("I_B measured        :", np.round(I_B, 6))
print("(Gab^T + Gbc^T D^-1 Gca) x :", np.round(W_eff @ x, 6))
print("max error           :", np.abs(I_B - W_eff @ x).max())
print("--> Passive physics computes a MATRIX PRODUCT correction:")
print("    W_eff = W_skip + W2 . D^-1 . W1   (two-layer linear net + skip,")
print("    with built-in diagonal normalization, in one array, no buffers).")

print()
print("=" * 70)
print("MODE 4 (active junctions): gated / bilinear, conceptual check")
print("=" * 70)
# If each junction is a 3-terminal device where wire C gates the A-B path,
# junction current ~ T_ij * x_i * z_(i+j); the c-indexed readout becomes a
# weighted convolution. With T = all-ones it's exact polynomial multiplication.
z = rng.uniform(-1, 1, N)
T = np.ones((N, N))
I_conv = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        I_conv[i + j] += T[i, j] * x[i] * z[j]
print("tri-grid bilinear readout:", np.round(I_conv, 6))
print("np.convolve(x, z)        :", np.round(np.convolve(x, z), 6))
print("max error                :", np.abs(I_conv - np.convolve(x, z)).max())
print("--> the lattice geometry's i+j=k constraint IS the convolution index")
print("    constraint; active tri-grid = one-shot analog convolution engine.")
