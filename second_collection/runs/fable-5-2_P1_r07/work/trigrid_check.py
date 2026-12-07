"""Numerical checks for the tri-grid memristor ideas.

1. Floating middle layer: effective A<->C map equals the Kron reduction
   R + P D_B^-1 Q  (checked against a brute-force nodal solve).
2. Two floating layers: the network passively solves a non-diagonal linear system.
3. Any tripartite network can be embedded in an ordinary 2-layer crossbar
   with row i tied to column i.
4. Triple-point layout with 3-terminal multiplying devices: currents on the
   third wire family are the convolution of the two input vectors.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5


def laplacian(P, Q, R):
    """Full Laplacian of the tripartite network. Blocks ordered A, B, C."""
    nA, nB = P.shape
    nC = Q.shape[1]
    W = np.zeros((nA + nB + nC,) * 2)
    W[:nA, nA:nA + nB] = P
    W[nA:nA + nB, nA + nB:] = Q
    W[:nA, nA + nB:] = R
    W = W + W.T
    return np.diag(W.sum(1)) - W


P = rng.uniform(0.1, 1, (n, n))   # A-B conductances
Q = rng.uniform(0.1, 1, (n, n))   # B-C conductances
R = rng.uniform(0.1, 1, (n, n))   # A-C conductances
L = laplacian(P, Q, R)
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)

# --- 1. drive A, ground C, float B ------------------------------------
vA = rng.normal(size=n)
# brute force: solve for floating B voltages from KCL, then C currents
vB = np.linalg.solve(L[B, B], -L[B, A] @ vA)
iC_brute = -(L[C, A] @ vA + L[C, B] @ vB)          # current flowing INTO C wires
DB = P.sum(0) + Q.sum(1)                            # total conductance on each B wire
G_eff = R + P @ np.diag(1 / DB) @ Q                 # predicted effective A->C matrix
print("1. Kron-reduction formula error:", np.abs(iC_brute - G_eff.T @ vA).max())
print("   B voltages are weighted averages of A voltages (C grounded):",
      np.allclose(vB, (P.T @ vA) / DB))

# rank of the through-B part when B is a bottleneck
k = 2
Pk, Qk = P[:, :k], Q[:k, :]
print("   rank of through-B term with", k, "floating B wires:",
      np.linalg.matrix_rank(Pk @ np.diag(1 / (Pk.sum(0) + Qk.sum(1))) @ Qk))

# --- 2. drive A, float B and C: passive solve of a coupled system -----
F = slice(n, 3 * n)
vF = np.linalg.solve(L[F, F], -L[F, A] @ vA)
print("2. L_FF is non-diagonal -> genuine linear solve; cond(L_FF) =",
      round(np.linalg.cond(L[F, F]), 2),
      "| all floating voltages inside [min vA, max vA]:",
      bool((vF.min() >= vA.min()) and (vF.max() <= vA.max())))

# --- 3. embed in a 2-layer crossbar with row i shorted to column i ----
N = 3 * n
X = np.zeros((N, N))               # crossbar conductances, rows x columns
X[:n, n:2 * n] = P
X[n:2 * n, 2 * n:] = Q
X[:n, 2 * n:] = R
Wx = X + X.T                       # node i = row i tied to column i
Lx = np.diag(Wx.sum(1)) - Wx
print("3. tied 2-layer crossbar reproduces the tripartite Laplacian:",
      np.allclose(Lx, L))

# --- 4. triple-point layout, 3-terminal bilinear devices --------------
x = rng.normal(size=n)             # voltages on A wires (source/drain bias)
y = rng.normal(size=n)             # signals on B wires (gates)
kdev, y0 = 1.0, 3.0                # transconductance factor, gate overdrive bias


def triode(vds, vov):
    """Square-law MOSFET, triode region: I = k (Vov*Vds - Vds^2/2)."""
    return kdev * (vov * vds - vds ** 2 / 2)


iC = np.zeros(2 * n - 1)
for a in range(n):
    for b in range(n):
        # device at lattice point (a, b) drains into C wire c = a + b
        iC[a + b] += triode(x[a], y0 + y[b]) - triode(x[a], y0 - y[b])
print("4. C-wire currents vs 2k*conv(x, y), max error:",
      np.abs(iC - 2 * kdev * np.convolve(x, y)).max())
