"""Sanity checks for the tri-grid (three wire families, triangular lattice) idea.

Wire families a, b, c with N wires each. In a triangular lattice the three
families are concurrent at a vertex exactly when i + j + k = s.
For Rachel's drawing: N = 5, s = 6  ->  hexagon of 19 triple points.
"""
import numpy as np

rng = np.random.default_rng(0)
N, s = 5, 6
verts = [(i, j, s - i - j) for i in range(N) for j in range(N) if 0 <= s - i - j < N]

print("=== 1. Geometry ===")
print("triple points:", len(verts))
print("points per b-wire (rows of the drawing):", [sum(1 for v in verts if v[1] == j) for j in range(N)])

# ---------------------------------------------------------------------------
print("\n=== 2. Multiplying vertex (3-terminal device): I_c[k] = sum_{i+j+k=s} a_i b_j ===")
a, b, c = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in verts:
    Ic[k] += a[i] * b[j]
print("tri-grid c currents      :", np.round(Ic[::-1], 4))
print("np.convolve(a,b,'same')  :", np.round(np.convolve(a, b, "same"), 4))
print("match:", np.allclose(Ic[::-1], np.convolve(a, b, "same")))

# same hardware, different wire family as the output
Ia = np.zeros(N)
for i, j, k in verts:
    Ia[i] += b[j] * c[k]
cp = c[::-1]                       # relabel c' = (s-2) - k so that c' index = i + j - 2
corr = np.correlate(np.pad(cp, 2), b, "valid")
print("read on a instead -> cross-correlation of c with b:", np.allclose(Ia, corr))
print("adjoint identity <conv(a,b), c> == <a, corr(c,b)>:", np.isclose(Ic @ c, Ia @ a))

# ---------------------------------------------------------------------------
print("\n=== 3. Passive 2-terminal memristors: a 'delta' of 3 conductances per vertex ===")
Gab, Gbc, Gca = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, size=3)

# full 15x15 nodal conductance (Laplacian) matrix, node order [a | b | c]
W = np.block([[np.zeros((N, N)), Gab, Gca.T],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gca, Gbc.T, np.zeros((N, N))]])
Y = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# (i) drive a and b, hold c at virtual ground, read c
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
I_into_c = -(Y @ V)[C]
print("fused multiply-add  I_c = Gca Va + Gbc^T Vb :", np.allclose(I_into_c, Gca @ Va + Gbc.T @ Vb))

# (ii) drive a, ground c, let b FLOAT (no net current) -> b wires become hidden nodes
Db = np.diag(Y[B, B].diagonal())
Vb_float = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
I_into_c = -(Y @ V)[C]
G_eff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating b: I_c = (Gca + Gbc^T Db^-1 Gab^T) Va   :", np.allclose(I_into_c, G_eff @ Va))
P = np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])
print("  floating b voltages are weighted averages (rows of P sum to 1):", np.allclose(P.sum(1), 1))

# ---------------------------------------------------------------------------
print("\n=== 4. ONE state variable per vertex (single blob touching all 3 wires) ===")
g = np.zeros((N, N))
for i, j, k in verts:
    g[i, j] = rng.uniform(0.1, 1.0)
proj_a = g.sum(1)
proj_b = g.sum(0)
proj_c = np.array([sum(g[i, j] for i, j, k in verts if k == kk) for kk in range(N)])
print("three projections of the same stored pattern (0, 60, 120 degrees):")
print("  along a wires:", np.round(proj_a, 3))
print("  along b wires:", np.round(proj_b, 3))
print("  along c wires:", np.round(proj_c, 3))
print("  each sums to total stored conductance:", np.allclose([proj_a.sum(), proj_b.sum()], proj_c.sum()))

# ---------------------------------------------------------------------------
print("\n=== 5. Gated vertex: b voltage sets the a-c channel conductance ===")
kernel = np.array([1.0, 2.0, 3.0, 4.0, 5.0])     # five gate voltages on the b wires
H = np.zeros((N, N))
for i, j, k in verts:
    H[k, i] = kernel[j]
print("effective a->c weight matrix (5 knobs set all 19 weights, constant on anti-diagonals):")
print(H)
