"""Tri-grid memristor network: nodal analysis sanity checks.

Geometry: lines A_i, B_j (i,j = 0..N-1) at 60 deg; through each A/B crossing
passes exactly one C-line, with index k = i + j (k = 0..2N-2).
At each triple junction: a small internal node connected to A_i, B_j, C_k
through three programmable conductances (a 'star' of memristors).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 4
nA, nB, nC = N, N, 2 * N - 1
junctions = [(i, j, i + j) for i in range(N) for j in range(N)]
print(f"{N}x{N} A/B lines -> {len(junctions)} triple points, {nC} C-lines")
for k in range(nC):
    print(f"  C_{k} touches (i,j):", [(i, j) for i, j, kk in junctions if kk == k])

g = rng.uniform(0.1, 1.0, size=(len(junctions), 3))  # conductances to A,B,C


def solve(VA, VB):
    """A and B are driven, C lines held at virtual ground. Return C currents."""
    IC = np.zeros(nC)
    for (i, j, k), (ga, gb, gc) in zip(junctions, g):
        v_node = (ga * VA[i] + gb * VB[j] + gc * 0.0) / (ga + gb + gc)  # KCL
        IC[k] += gc * (v_node - 0.0)
    return IC


x, y = rng.normal(size=N), rng.normal(size=N)
zero = np.zeros(N)
lhs = solve(x, y)
rhs = solve(x, zero) + solve(zero, y)
print("\nSuperposition holds (output is LINEAR in inputs):", np.allclose(lhs, rhs))
print("  -> no x_i*y_j products from passive memristors alone")

# Contrast: gate-modulated (3-terminal) device at each node, triode regime:
# I ~ w_ij * V_gate(B_j) * V_ds(A_i) -> summed on C_{i+j}
w = np.ones((N, N))
IC_bilinear = np.zeros(nC)
for i, j, k in junctions:
    IC_bilinear[k] += w[i, j] * x[i] * y[j]
print("\n3-terminal nodes, w=1: C-line currents == np.convolve(x, y)?",
      np.allclose(IC_bilinear, np.convolve(x, y)))
