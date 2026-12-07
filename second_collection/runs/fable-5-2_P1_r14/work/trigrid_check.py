"""Sanity checks for the tri-grid (three wire families A, B, C) resistive network.

1. Floating-layer formula: drive A, hold B at virtual ground, leave C floating.
   Claim: I_B = (G_AB^T + G_BC D_C^-1 G_AC^T) V_A,  D_C = diag(total conductance on each C wire)
2. Geometry: how many A-B crossings are also on a C line (triple points),
   for aligned vs half-pitch-offset third family.
3. Frustration: all-positive (antiferromagnetic) couplings on bipartite vs tripartite wire graphs.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)

# ---------- 1. floating-layer formula ----------
N = 6
G_AB = rng.uniform(1e-6, 1e-4, (N, N))   # A_i -- B_j
G_BC = rng.uniform(1e-6, 1e-4, (N, N))   # B_j -- C_k
G_AC = rng.uniform(1e-6, 1e-4, (N, N))   # A_i -- C_k

# full Laplacian on 3N wire-nodes, ordered [A, B, C]
W = np.zeros((3 * N, 3 * N))
W[:N, N:2 * N] = G_AB
W[N:2 * N, 2 * N:] = G_BC
W[:N, 2 * N:] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W

V_A = rng.uniform(-0.2, 0.2, N)
V_B = np.zeros(N)
# solve Kirchhoff for floating C
L_CC = L[2 * N:, 2 * N:]
L_C_fixed = L[2 * N:, :2 * N]
V_C = np.linalg.solve(L_CC, -L_C_fixed @ np.concatenate([V_A, V_B]))
V = np.concatenate([V_A, V_B, V_C])
I_B_circuit = -(L @ V)[N:2 * N]          # current flowing into the B virtual grounds

D_C = np.diag(G_AC.sum(0) + G_BC.sum(0))
M_eff = G_AB.T + G_BC @ np.linalg.inv(D_C) @ G_AC.T
I_B_formula = M_eff @ V_A
print("1. floating-layer formula   max |circuit - formula| / max|I| =",
      np.abs(I_B_circuit - I_B_formula).max() / np.abs(I_B_circuit).max())
print("   share of read current carried by the two-hop (via C) path: %.2f"
      % (np.abs(G_BC @ np.linalg.inv(D_C) @ G_AC.T @ V_A).sum() / np.abs(I_B_formula).sum()))

# ---------- 2. geometry ----------
# Normals at 0, 60, 120 deg satisfy n_B = n_A + n_C, so at the crossing of
# A-line (offset a) and B-line (offset b) the C-coordinate is c = b - a.
for N in (8, 32, 128):
    a_offs = np.arange(N, dtype=float)            # A lines at integer offsets (units of pitch)
    b_offs = np.arange(N, dtype=float)            # B lines likewise
    a, b = np.meshgrid(a_offs, b_offs, indexing="ij")
    c = b - a                                     # C-coordinate of each A-B crossing (an integer)
    for shift, name in ((0.0, "C on the crossings"), (0.5, "C shifted half a pitch")):
        c_lines = np.arange(N) - N // 2 + shift   # N C-lines centred on the patch
        triple = np.isclose(c[..., None], c_lines).any(-1).sum()
        print(f"2. N={N:4d} {name:22s}: {triple:6d} of {N*N} A-B crossings are triple points "
              f"({triple/N**2:.2f})")

# ---------- 3. frustration with positive-only couplings ----------
def min_frustrated_weight(Wm):
    n = len(Wm)
    best = np.inf
    for bits in itertools.product((-1, 1), repeat=n - 1):
        s = np.array((1,) + bits)
        same = (np.outer(s, s) > 0)
        best = min(best, (Wm * same).sum() / 2)   # weight on unsatisfied (same-sign) edges
    return best

n = 3
Wb = np.zeros((2 * n, 2 * n)); Wb[:n, n:] = rng.uniform(1, 2, (n, n)); Wb += Wb.T
Wt = np.zeros((3 * n, 3 * n))
Wt[:n, n:2*n] = rng.uniform(1, 2, (n, n)); Wt[n:2*n, 2*n:] = rng.uniform(1, 2, (n, n)); Wt[:n, 2*n:] = rng.uniform(1, 2, (n, n))
Wt += Wt.T
print("3. unsatisfied coupling weight in ground state, bipartite K_3,3   : %.3f of %.3f" % (min_frustrated_weight(Wb), Wb.sum()/2))
print("   unsatisfied coupling weight in ground state, tripartite K_3,3,3: %.3f of %.3f" % (min_frustrated_weight(Wt), Wt.sum()/2))
