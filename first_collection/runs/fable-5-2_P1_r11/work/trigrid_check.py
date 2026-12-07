"""Sanity checks for the tri-grid (three wire families on a triangular lattice).

Labelling follows the sketch: node R_ij sits where wire a_i crosses wire b_j,
and wire c_k passes through that same point iff k = i - j + (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2

# ---- geometry ---------------------------------------------------------------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N)
          if 0 <= i - j + off < N]
print(f"a-b crossings: {N*N}, of which triple points (a c-wire also passes): {len(triple)}")

# ---- 1. two-terminal memristors on every pairwise crossing ------------------
# Electrically this is just the complete tripartite graph K_{N,N,N}.
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))  # Gbc[j,k], Gac[i,k]


def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A


L = laplacian(Gab, Gbc, Gac)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)

# b floating, c at virtual ground, a driven: solve KCL on b directly
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic_direct = -(L[c, a] @ Va + L[c, b] @ Vb)          # current flowing INTO the c amplifiers
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T    # skip path + normalised two-hop path
print("floating-b Schur formula matches nodal solve:", np.allclose(Ic_direct, M_eff @ Va))

# ---- 2. a linear 3-terminal 'star' node is just a constrained delta ---------
ga, gb, gc = rng.uniform(0.1, 1.0, 3)
v = rng.normal(size=3)
vm = (ga * v[0] + gb * v[1] + gc * v[2]) / (ga + gb + gc)      # floating centre
I_star = np.array([ga, gb, gc]) * (v - vm)
s = ga + gb + gc
gab, gbc, gac = ga * gb / s, gb * gc / s, ga * gc / s
I_delta = np.array([gab * (v[0] - v[1]) + gac * (v[0] - v[2]),
                    gab * (v[1] - v[0]) + gbc * (v[1] - v[2]),
                    gac * (v[2] - v[0]) + gbc * (v[2] - v[1])])
print("star node == delta of pairwise conductances:", np.allclose(I_star, I_delta))

# ---- 3. gated 3-terminal node: a->b channel conductance set by the c wire ---
# I_b[j] = sum_i W_ij * Va[i] * Vc[i - j + off]   (b at virtual ground)
Vc = rng.normal(size=N)


def gated_readout(W, Va, Vc):
    Ib = np.zeros(N)
    for i, j, k in triple:
        Ib[j] += W[i, j] * Va[i] * Vc[k]
    return Ib


Ib = gated_readout(np.ones((N, N)), Va, Vc)
# np.correlate(a, v, 'same')[n] = sum_i a[i] * v[i - n + off]  for odd N
print("uniform gated tri-grid == cross-correlation of Va with Vc:",
      np.allclose(Ib, np.correlate(Va, Vc, mode="same")))

Ib_auto = gated_readout(np.ones((N, N)), Va, Va)
print("same signal on a and c -> autocorrelation:",
      np.allclose(Ib_auto, np.correlate(Va, Va, mode="same")))

# bilinearity: doubling Vc doubles the output, which no passive linear network does
print("bilinear in (Va, Vc):",
      np.allclose(gated_readout(np.ones((N, N)), 3 * Va, 2 * Vc), 6 * Ib))

# ---- 4. how much of a general 3-tensor T_ijk can it hold? -------------------
print(f"free 3-way weights: {len(triple)} of {N**3} entries of a general T_ijk "
      f"(support is the plane k = i - j + {off})")
