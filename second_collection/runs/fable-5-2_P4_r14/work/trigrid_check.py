"""Sanity checks for two readings of a three-family ("tri-grid") memristor array.

Reading K (kagome / offset): the three wire families only cross pairwise.
    -> three conductance matrices G_AB, G_BC, G_AC on a tripartite graph.
Reading T (triangular / coincident): all three families meet at shared points,
    wire indices obey a + b = c, with one three-terminal device per point.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
G_AB, G_BC, G_AC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens

# Full weighted Laplacian of the tripartite network, node order [A | B | C]
Z = np.zeros((N, N))
W = np.block([[Z, G_AB, G_AC], [G_AB.T, Z, G_BC], [G_AC.T, G_BC.T, Z]])
L = np.diag(W.sum(1)) - W
A, B, C = (slice(i * N, (i + 1) * N) for i in range(3))

# --- K1: drive A, ground C, float B. Brute-force nodal solve vs closed form ---
vA = rng.uniform(-0.2, 0.2, N)
vB = np.linalg.solve(L[B, B], -L[B, A] @ vA)          # KCL on floating B wires
iC = -(L[C, A] @ vA + L[C, B] @ vB)                   # current collected at grounded C
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
W_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("K1  skip + two-hop formula matches nodal solve:", np.allclose(iC, W_eff @ vA))
P = np.linalg.inv(D_B) @ G_AB.T
print("    floating-B map row sums (<1 = sub-stochastic):", P.sum(1).round(3))

# --- K2: drive A only, float B and C. Is the settled state a real matrix inverse? ---
F = np.r_[np.arange(N, 2 * N), np.arange(2 * N, 3 * N)]
L_FF = L[np.ix_(F, F)]
off = L_FF - np.diag(np.diag(L_FF))
print("K2  floating block is non-diagonal (true linear solve):", np.abs(off).max() > 0,
      "| cond =", round(np.linalg.cond(L_FF), 1))

# --- K3: reciprocity. Driving C and sensing A gives the transpose ---
vC = rng.uniform(-0.2, 0.2, N)
vB2 = np.linalg.solve(L[B, B], -L[B, C] @ vC)
iA = -(L[A, C] @ vC + L[A, B] @ vB2)
print("K3  backward pass = W_eff^T:", np.allclose(iA, W_eff.T @ vC))

# --- T: one triode-region FET per triple point, indices a + b = c ---
k, VT = 2e-4, 0.4
x = rng.uniform(-0.05, 0.05, N)        # small drain-source drive on family A
y = VT + rng.uniform(0.1, 0.5, N)      # gate voltages on family B
def sense_C(x, exact=True):
    i = np.zeros(2 * N - 1)            # family C has 2N-1 wires
    for a in range(N):
        for b in range(N):
            i[a + b] += k * ((y[b] - VT) * x[a] - (0.5 * x[a] ** 2 if exact else 0))
    return i
ideal = k * np.convolve(x, y - VT)
print("T1  ideal bilinear device -> convolution(x, y):", np.allclose(sense_C(x, False), ideal))
err = np.abs(sense_C(x) - ideal).max() / np.abs(ideal).max()
diff = 0.5 * (sense_C(x) - sense_C(-x))
print(f"T2  real triode term: single-ended error {err:.1%}, "
      f"differential (+x/-x) error {np.abs(diff - ideal).max() / np.abs(ideal).max():.1e}")

# gate on C instead, sense B: same hardware gives correlation
z = VT + rng.uniform(0.1, 0.5, 2 * N - 1)
iB = np.array([sum(k * (z[a + b] - VT) * x[a] for a in range(N)) for b in range(N)])
print("T3  gate on C, sense B -> correlation(z, x):",
      np.allclose(iB, k * np.correlate(z - VT, x, mode="valid")))
