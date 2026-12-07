"""Numerical checks for the tri-grid memristor ideas.

Check 1: three wire layers A, B, C with two-terminal memristors at every
         pairwise crossing. Drive A, virtually ground C, leave B floating.
         Claim: I_C = (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A   (Schur complement)

Check 2: three line families on a triangular lattice meet at common points,
         and the third family's index is i + j.

Check 3: with a multiplying three-terminal device at each triple point,
         collecting current on the third family gives a convolution.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------- Check 1: floating middle layer ----------
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
V_A = rng.uniform(-1, 1, nA)

# Full nodal analysis: build the Laplacian of the whole network, then solve
# with A fixed at V_A, C fixed at 0, and B floating (zero net current).
n = nA + nB + nC
W = np.zeros((n, n))
W[:nA, nA:nA + nB] = G_AB
W[:nA, nA + nB:] = G_AC
W[nA:nA + nB, nA + nB:] = G_BC
W = W + W.T
L = np.diag(W.sum(axis=1)) - W

a = slice(0, nA)
b = slice(nA, nA + nB)
c = slice(nA + nB, n)
V = np.zeros(n)
V[a] = V_A
V[b] = np.linalg.solve(L[b, b], -L[b, a] @ V_A)   # KCL on floating B wires
I_C_full = -(L[c, :] @ V)                         # current flowing into C grounds

D_B = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = M_eff @ V_A

print("Check 1  max |full - formula| =", np.abs(I_C_full - I_C_formula).max())

# Same network, B grounded instead of floating: plain fan-out, two MVMs.
V[b] = 0
print("Check 1b grounded-B: I_C == G_AC^T V_A ?",
      np.allclose(-(L[c, :] @ V), G_AC.T @ V_A),
      "| I_B == G_AB^T V_A ?", np.allclose(-(L[b, :] @ V), G_AB.T @ V_A))

# ---------- Check 2: geometry of the triangular lattice ----------
a1 = np.array([1.0, 0.0])
a2 = np.array([0.5, np.sqrt(3) / 2])
d3 = a1 - a2                                   # direction of the third family
normal3 = np.array([-d3[1], d3[0]])            # perpendicular to third family
N = 6
ok = True
for i in range(N):
    for j in range(N):
        r = i * a1 + j * a2
        offset = r @ normal3 / (a1 @ normal3)  # which third-family line r is on
        ok &= np.isclose(offset, i + j)
print("Check 2  third-family index == i + j at every lattice point:", ok)
print("         angles between families (deg):",
      round(np.degrees(np.arccos(a1 @ a2)), 1),
      round(np.degrees(np.arccos(a2 @ d3 / np.linalg.norm(d3))), 1))
print("         wires: %d + %d + %d, triple points: %d" % (N, N, 2 * N - 1, N * N))

# ---------- Check 3: multiplying devices -> convolution ----------
x = rng.uniform(-1, 1, N)
w = rng.uniform(-1, 1, N)
I3 = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I3[i + j] += x[i] * w[j]               # ideal multiplier at point (i, j)
print("Check 3  third-family currents == np.convolve(x, w):",
      np.allclose(I3, np.convolve(x, w)))

# Gate-on-diagonal variant: gate = third family, current collected on family 2.
z = rng.uniform(-1, 1, 2 * N - 1)
G = rng.uniform(0.1, 1.0, (N, N))
y = np.array([sum(G[i, j] * x[i] * z[i + j] for i in range(N)) for j in range(N)])
y_uniform = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
print("Check 3b uniform-weight gated array == cross-correlation:",
      np.allclose(y_uniform, np.correlate(z, x, mode="valid")))
print("         weighted version y_j = sum_i G_ij x_i z_(i+j):", np.round(y, 3))
