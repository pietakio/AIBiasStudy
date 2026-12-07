"""Numerical checks for two readings of a three-family ("tri-grid") memristor array.

Check 1: wires cross pairwise (complete tripartite resistor network K_{n,n,n}).
         Drive A, hold C at virtual ground, let B float.
         Claim: I_C = (G_CA + G_CB D_B^-1 G_BA) V_A
Check 2: wires at 0/60/120 degrees meeting at triple points.
         Claim: the third wire index is locked to k = i + j, so a bilinear
         device at each triple point gives a (weighted) convolution.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 6

# ---------- Check 1: full nodal analysis vs closed form ----------
G_AB = rng.uniform(1e-6, 1e-4, (n, n))   # siemens, A_i -- B_j
G_BC = rng.uniform(1e-6, 1e-4, (n, n))   # B_j -- C_k
G_AC = rng.uniform(1e-6, 1e-4, (n, n))   # A_i -- C_k

N = 3 * n
W = np.zeros((N, N))                      # weighted adjacency, node order A, B, C
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
W[A, B], W[B, A] = G_AB, G_AB.T
W[B, C], W[C, B] = G_BC, G_BC.T
W[A, C], W[C, A] = G_AC, G_AC.T
L = np.diag(W.sum(1)) - W                 # graph Laplacian: I_injected = L V

V_A = rng.uniform(-0.2, 0.2, n)
V_C = np.zeros(n)
# Floating B: zero net injected current -> solve L_BB V_B = -(L_BA V_A + L_BC V_C)
V_B = np.linalg.solve(L[B, B], -(L[B, A] @ V_A + L[B, C] @ V_C))
V = np.concatenate([V_A, V_B, V_C])
I_C_nodal = -(L @ V)[C]                   # current flowing out of the array into the C amplifiers

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("Check 1  max |nodal - closed form| / max|I| =",
      np.abs(I_C_nodal - M_eff @ V_A).max() / np.abs(I_C_nodal).max())
print("         share of output current carried by the two-hop (A->B->C) term: "
      f"{np.linalg.norm((M_eff - G_AC.T) @ V_A) / np.linalg.norm(M_eff @ V_A):.2f}")

# ---------- Check 2: geometry of triple points ----------
# Three line families in the plane: normal directions at 0, 60, 120 degrees.
# Family A: u.x = i, family B: v.x = j, family C: w.x = k, with w = u + v (unit-ish lattice normals)
u = np.array([1.0, 0.0])
v = np.array([np.cos(2 * np.pi / 3), np.sin(2 * np.pi / 3)])   # 120 deg from u
w = -(u + v)                                                    # third normal, 240 deg
ok = True
for i in range(n):
    for j in range(n):
        p = np.linalg.solve(np.array([u, v]), np.array([i, j]))  # crossing of A_i and B_j
        k = -(w @ p)                                             # offset of the C line through p
        ok &= abs(k - (i + j)) < 1e-9
print("Check 2  every A_i/B_j crossing lies on C line k = i + j:", bool(ok),
      f"({n*n} triple points, {2*n-1} C wires)")

a, b = rng.normal(size=n), rng.normal(size=n)
c = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        c[i + j] += a[i] * b[j]            # unit bilinear device at each triple point
print("         C-wire currents == np.convolve(a, b):", np.allclose(c, np.convolve(a, b)))
