"""
Tri-grid memristor array: nodal-analysis sanity checks.

Geometry: three wire families A, B, C on a triangular lattice. Lattice vertex (i, j)
lies on wire A_i, wire B_j, and wire C_{i+j}. (On a triangular lattice the third
wire through a point is fixed by the other two.)
At each vertex we put three 2-terminal memristors (a "delta"): A-B, B-C, A-C.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
nA, nB, nC = N, N, 2 * N - 1
verts = [(i, j, i + j) for i in range(N) for j in range(N)]
gAB = {v: rng.uniform(0.1, 1) for v in verts}
gBC = {v: rng.uniform(0.1, 1) for v in verts}
gAC = {v: rng.uniform(0.1, 1) for v in verts}

# Full conductance (Laplacian) matrix over all wires
idx = lambda fam, n: {"A": 0, "B": nA, "C": nA + nB}[fam] + n
M = nA + nB + nC
L = np.zeros((M, M))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for (i, j, k) in verts:
    add(idx("A", i), idx("B", j), gAB[(i, j, k)])
    add(idx("B", j), idx("C", k), gBC[(i, j, k)])
    add(idx("A", i), idx("C", k), gAC[(i, j, k)])

A = [idx("A", i) for i in range(nA)]
B = [idx("B", j) for j in range(nB)]
C = [idx("C", k) for k in range(nC)]

def solve(VA, VC=None):
    """Drive A; hold B at virtual ground; C either driven (VC) or floating."""
    V = np.zeros(M)
    V[A] = VA
    if VC is None:  # floating C: KCL at C nodes, sum of currents = 0
        V[C] = np.linalg.solve(L[np.ix_(C, C)], -L[np.ix_(C, A)] @ VA - L[np.ix_(C, B)] @ V[B])
    else:
        V[C] = VC
    I = L @ V
    return -I[B]  # current flowing into the virtual-ground B wires

# --- Check 1: linear in the input voltages either way
x, y = rng.normal(size=nA), rng.normal(size=nA)
print("linear (C floating):", np.allclose(solve(x + 2 * y), solve(x) + 2 * solve(y)))

# --- Check 2: floating C = Kron reduction (Schur complement). L_CC is DIAGONAL
# here, because C wires only touch A and B wires and never each other.
LCC = L[np.ix_(C, C)]
print("L_CC diagonal:", np.allclose(LCC, np.diag(np.diag(LCC))))
GBA = -L[np.ix_(B, A)]; GBC = -L[np.ix_(B, C)]; GCA = -L[np.ix_(C, A)]
Meff = GBA + GBC @ np.linalg.inv(LCC) @ GCA
print("I_B = (G_BA + G_BC D_C^-1 G_CA) V_A:", np.allclose(solve(x), Meff @ x))

# --- Check 3: driven C = simple superposition of two ordinary crossbars
z = rng.normal(size=nC)
print("driven C = G_BA x + G_BC z:", np.allclose(solve(x, z), GBA @ x + GBC @ z))

# --- Check 4: parameter count. Vertices = N^2, not N^3
print(f"vertices = {len(verts)} (N^2 = {N*N}); full 3-tensor would need N^3 = {N**3}")

# --- Check 5: 3-terminal (gated) device idealisation: the A-B channel conductance
# at vertex (i,j) is scaled by the gate voltage on C_{i+j}:  I_B[j] = sum_i W[i,j] x[i] y[i+j]
W = np.ones((N, N))
yC = rng.normal(size=nC)
IB = np.array([sum(W[i, j] * x[i] * yC[i + j] for i in range(N)) for j in range(N)])
corr = np.correlate(yC, x, mode="valid")  # sum_i x[i] * y[i+j]
print("uniform-weight gated tri-grid = cross-correlation of x and y:", np.allclose(IB, corr))
