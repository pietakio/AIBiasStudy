"""Sanity checks for the tri-grid (three wire families a, b, c on a triangular lattice).
Labelling follows the sketch: node R_ij sits on wire a_i and wire b_j."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: which c wire passes through R_ij? -------------------------
# b_j horizontal at height j; a_i slants down-right; c slants up-right.
pos = {(i, j): (i - j / 2, j * np.sqrt(3) / 2) for i in range(N) for j in range(N)}
c_const = {ij: round(x - y / np.sqrt(3), 9) for ij, (x, y) in pos.items()}  # constant along a c line
assert all(np.isclose(c_const[(i, j)], i - j) for i, j in pos)
inside = [(i, j) for i, j in pos if abs(i - j) <= (N - 1) // 2]
print("1. c-line through R_ij is labelled by i-j.  Triple points with 5 c wires:", len(inside),
      "| a-b crossings with no c wire:", sorted(set(pos) - set(inside)))

# --- 2. Pairwise two-terminal memristors: tripartite linear network ---------
Gab, Gbc, Gca = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))  # Gab[i,j]: a_i--b_j, Gbc[j,k], Gca[k,i]
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W                      # I = L V  (currents into the network)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

def solve(Vfixed, floating):
    """Vfixed: dict slice->voltages for driven/grounded families; floating: slice with zero net current."""
    V = np.zeros(3 * N)
    for s, v in Vfixed.items():
        V[s] = v
    if floating is not None:
        rhs = -sum(L[floating, s] @ V[s] for s in Vfixed)
        V[floating] = np.linalg.solve(L[floating, floating], rhs)
    return V, L @ V

Va, Vb = rng.normal(size=N), rng.normal(size=N)
# mode A: drive a, sense b and c at virtual ground -> two MVMs at once
V, I = solve({A: Va, B: 0, C: 0}, None)
print("2A. one input, two outputs :", np.allclose(-I[B], Gab.T @ Va), np.allclose(-I[C], Gca @ Va))
# mode B: drive a and b, sense c
V, I = solve({A: Va, B: Vb, C: 0}, None)
print("2B. two inputs, one output :", np.allclose(-I[C], Gca @ Va + Gbc.T @ Vb))
# mode C: drive a, float b, sense c -> direct path + normalised product through hidden layer
V, I = solve({A: Va, C: 0}, B)
D = np.diag(1 / (Gab.sum(0) + Gbc.sum(1)))
print("2C. floating middle family :", np.allclose(-I[C], (Gca + Gbc.T @ D @ Gab.T) @ Va),
      "| hidden V_b = normalised weighted mean:", np.allclose(V[B], D @ Gab.T @ Va))
# superposition holds in every mode -> only ever a linear map of the voltages
V1, I1 = solve({A: Va, C: 0}, B); V2, I2 = solve({A: 2 * Va, C: 0}, B)
print("    doubling inputs doubles outputs:", np.allclose(I2, 2 * I1))

# --- 3. Gated (multiplicative) three-terminal junction at each triple point --
w = rng.uniform(0.1, 1, (N, N))                # stored state of junction R_ij
x, y = rng.normal(size=N), rng.normal(size=N)  # signals on a and b
lags = range(-(N - 1), N)                      # needs 2N-1 c wires for all lags
Ic = np.array([sum(w[i, j] * x[i] * y[j] for i in range(N) for j in range(N) if i - j == k) for k in lags])
ones = np.array([sum(x[i] * y[j] for i in range(N) for j in range(N) if i - j == k) for k in lags])
print("3. unit weights -> cross-correlation of x and y:", np.allclose(ones, np.correlate(x, y, "full")))
print("   sum over all c wires = bilinear form x^T w y:", np.isclose(Ic.sum(), x @ w @ y))
print("   lags reachable with only N=5 c wires:", [k for k in lags if abs(k) <= (N - 1) // 2])
