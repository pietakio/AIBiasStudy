"""
Numerical checks for a three-family ("tri-grid") resistive crossbar.

Part 1: two-terminal (memristive) devices between every pair of line families.
        The network is a weighted complete tripartite graph; all behaviour follows
        from its Laplacian.  Closed-form transfer matrices for each boundary
        condition are compared with a brute-force nodal solve.

Part 2: three-terminal (gated) devices at the triple points of the aligned
        triangular layout, using the index geometry of the sketch:
        line c_k passes through the a_i / b_j crossing when k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5

# ---------------------------------------------------------------- Part 1
GAB = rng.uniform(0.1, 1.0, (N, N))   # device between a_i and b_j
GBC = rng.uniform(0.1, 1.0, (N, N))   # device between b_j and c_k
GAC = rng.uniform(0.1, 1.0, (N, N))   # device between a_i and c_k

Z = np.zeros((N, N))
W = np.block([[Z, GAB, GAC],
              [GAB.T, Z, GBC],
              [GAC.T, GBC.T, Z]])
L = np.diag(W.sum(1)) - W              # I = L V  (current injected into each line)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)


def solve(fixed, free):
    """fixed: dict slice->voltage vector; free: list of floating slices.
    Returns full voltage vector V and injected currents I = L V."""
    V = np.zeros(3 * N)
    idx_fixed = np.concatenate([np.arange(3 * N)[s] for s in fixed])
    for s, v in fixed.items():
        V[s] = v
    if free:
        idx_free = np.concatenate([np.arange(3 * N)[s] for s in free])
        V[idx_free] = np.linalg.solve(L[np.ix_(idx_free, idx_free)],
                                      -L[np.ix_(idx_free, idx_fixed)] @ V[idx_fixed])
    return V, L @ V


class H(dict):  # dict keyed by slices (slices are unhashable before 3.12)
    pass


def fx(*pairs):
    return {k: v for k, v in pairs}


va = rng.normal(size=N)
vb = rng.normal(size=N)

# slices are hashable in Python >= 3.12; fall back to tuple-keyed handling otherwise
try:
    hash(A)
except TypeError:
    raise SystemExit("Python >= 3.12 required for slice keys")

# Mode 1: drive A, B and C at virtual ground -> two simultaneous MVMs
V, I = solve({A: va, B: np.zeros(N), C: np.zeros(N)}, [])
print("Mode 1  fan-out MVM          :",
      np.allclose(-I[B], GAB.T @ va), np.allclose(-I[C], GAC.T @ va))

# Mode 2: drive A and B, read C at virtual ground -> sum of two MVMs
V, I = solve({A: va, B: vb, C: np.zeros(N)}, [])
print("Mode 2  fan-in  MVM          :",
      np.allclose(-I[C], GAC.T @ va + GBC.T @ vb))

# Mode 3: drive A, float B, read C at ground -> Schur complement (skip + 2-hop)
DB = np.diag(GAB.sum(0) + GBC.sum(1))
Geff = GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T
V, I = solve({A: va, C: np.zeros(N)}, [B])
print("Mode 3  skip + normalised product:",
      np.allclose(-I[C], Geff @ va),
      "| V_B is a sub-convex average:", np.allclose(V[B], np.linalg.inv(DB) @ GAB.T @ va))

# Mode 4: drive A, float B and C -> coupled 2N x 2N solve done by the physics
DC = np.diag(GAC.sum(0) + GBC.sum(0))
M = DB - GBC @ np.linalg.inv(DC) @ GBC.T
rhs = (GAB.T + GBC @ np.linalg.inv(DC) @ GAC.T) @ va
V, I = solve({A: va}, [B, C])
print("Mode 4  passive linear solve :", np.allclose(V[B], np.linalg.solve(M, rhs)))

# Without the direct A-C devices the stack is just a bipartite (A u C) x B crossbar
print("Stack w/o A-C devices = 2N x N bipartite crossbar: structural identity (see text)")

# ---------------------------------------------------------------- Part 2
# Gated device at each triple point: conductance a_i--b_j proportional to gate
# voltage on c_k, with k = i - j + 2  (geometry read off the sketch).
shift = 2
w = np.ones((N, N))                     # programmable weights; uniform here
a = rng.normal(size=N)                  # voltages on A lines (B lines at ground)
c = rng.uniform(0.2, 1.0, size=N)       # gate overdrives on C lines

Ib = np.zeros(N)
triple_points = 0
for i in range(N):
    for j in range(N):
        k = i - j + shift
        if 0 <= k < N:
            triple_points += 1
            Ib[j] += w[i, j] * c[k] * a[i]

# cross-correlation of a and c over the lags that the 5 b-lines capture
full = np.correlate(a, c, mode="full")           # lags -(N-1) .. (N-1)
lags = np.arange(-(N - 1), N)
expected = np.array([full[lags == (j - shift)][0] for j in range(N)])
print(f"\nTriple points in the {N}-{N}-{N} hexagon:", triple_points)
print("Gated tri-grid B-currents == cross-correlation(a, c):", np.allclose(Ib, expected))
print("I_b      =", np.round(Ib, 4))
print("corr(a,c)=", np.round(expected, 4))
