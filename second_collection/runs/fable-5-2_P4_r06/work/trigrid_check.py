"""Tri-grid sanity checks.

Three families of wires A, B, C at 0/60/120 degrees.
1. Geometry: which wires meet where (the a+b+c index rule).
2. Passive two-terminal devices: floating one layer gives a Schur complement.
3. Three-terminal multiplying devices at triple points: convolution.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)

# ---------- 1. geometry ----------
# Wire k of family F is the line  x . n_F = k + offset_F, with unit normals 120 deg apart.
ang = np.deg2rad([90, 210, 330])
normals = np.stack([np.cos(ang), np.sin(ang)], axis=1)
print("sum of the three normals:", np.round(normals.sum(axis=0), 12))

N = 3  # wires indexed -N..N in each family
idx = range(-N, N + 1)


def crossing(a, b):
    """Point where A-wire a meets B-wire b."""
    return np.linalg.solve(normals[:2], np.array([a, b], float))


worst = 0.0
for a, b in itertools.product(idx, idx):
    c_coord = crossing(a, b) @ normals[2]
    worst = max(worst, abs(c_coord - (-(a + b))))
print("max |c - (-(a+b))| over all A-B crossings:", worst)

n = 2 * N + 1
inside = sum(1 for a, b in itertools.product(idx, idx) if abs(a + b) <= N)
print(f"{n} wires per family: {inside} triple points on the chip "
      f"out of {n*n} A-B pairs ({inside/n**2:.2f}); a full 3-index tensor would need {n**3}")

# ---------- 2. passive tri-grid, layer B floating ----------
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
V_A = rng.normal(size=nA)

# Full nodal analysis: A driven, C at virtual ground, B floating (KCL at each B wire).
D_B = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
V_B = np.linalg.solve(D_B, G_AB.T @ V_A)
I_C = G_AC.T @ V_A + G_BC.T @ V_B  # current collected by each C wire

G_eff = G_AC + G_AB @ np.linalg.inv(D_B) @ G_BC
print("\nfloating-B: max |I_C - G_eff^T V_A| =", np.abs(I_C - G_eff.T @ V_A).max())
weights = G_AB / np.diag(D_B)
print("each floating wire is a leaky weighted average of the inputs; weight sums:",
      np.round(weights.sum(axis=0), 3))

# ---------- 3. multiplying device at each triple point ----------
# Device at (a, b) sits on C-wire -(a+b) and injects g_ab * V_a * U_b into it.
M = 6
V = rng.normal(size=M)
U = rng.normal(size=M)
I = np.zeros(2 * M - 1)
for a in range(M):
    for b in range(M):
        I[a + b] += V[a] * U[b]  # uniform g = 1
print("\nuniform devices: max |I_C - conv(V, U)| =", np.abs(I - np.convolve(V, U)).max())

p, q = [1, 2, 3], [4, 5]  # (1 + 2x + 3x^2)(4 + 5x)
out = np.zeros(len(p) + len(q) - 1)
for a, pa in enumerate(p):
    for b, qb in enumerate(q):
        out[a + b] += pa * qb
print("polynomial product read off the C wires:", out)
