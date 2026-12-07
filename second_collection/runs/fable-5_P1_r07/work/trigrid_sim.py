"""Tri-grid (3-family) resistive network: full nodal analysis vs. analytic claims.

Families: a (driven, voltages x), b (middle), c (read at virtual ground).
Devices: conductances between every crossing pair a-b (Gab), b-c (Gbc), a-c (Gac).
We solve full Kirchhoff nodal analysis treating each line as an ideal node,
then compare against:
  Mode 1 (b driven with y):   I_c = Gac^T x + Gbc^T y
  Mode 2 (b floating):        I_c = [Gac^T + Gbc^T D^{-1} Gab^T] x,
                              D = diag(row-degrees of b-lines)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # lines per family, like the sketch (0..4)

Gab = rng.uniform(0.1, 1.0, (N, N))   # a_i -- b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # b_j -- c_k
Gac = rng.uniform(0.1, 1.0, (N, N))   # a_i -- c_k

x = rng.normal(size=N)   # voltages on a-lines
y = rng.normal(size=N)   # voltages on b-lines (mode 1 only)

def solve_network(Va, Vb_driven=None):
    """Full nodal analysis. Nodes: a(0..N-1), b(N..2N-1), c(2N..3N-1).
    a is voltage-driven; c held at 0 (virtual ground); b driven or floating.
    Returns (V_b, I_c) where I_c[k] = current flowing INTO c_k's TIA."""
    nb = N
    if Vb_driven is None:
        # unknowns: V_b. KCL at each b_j:
        # sum_i Gab[i,j](Va[i]-Vb[j]) + sum_k Gbc[j,k](0-Vb[j]) = 0
        D = Gab.sum(axis=0) + Gbc.sum(axis=1)
        A = np.diag(D)
        rhs = Gab.T @ Va
        Vb = np.linalg.solve(A, rhs)
    else:
        Vb = Vb_driven
    I_c = Gac.T @ Va + Gbc.T @ Vb   # current into grounded c-lines
    return Vb, I_c

# --- Mode 1: all three families controlled ---
_, Ic_sim1 = solve_network(x, Vb_driven=y)
Ic_an1 = Gac.T @ x + Gbc.T @ y
print("Mode 1 (fused Ax+By):   max |sim - analytic| =",
      np.max(np.abs(Ic_sim1 - Ic_an1)))

# --- Mode 2: b floats -> two-layer composition in one relaxation ---
Vb, Ic_sim2 = solve_network(x, Vb_driven=None)
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T    # effective one-shot matrix
Ic_an2 = M_eff @ x
print("Mode 2 (composed):      max |sim - analytic| =",
      np.max(np.abs(Ic_sim2 - Ic_an2)))
print()
print("Mode 2 effective matrix = Gac^T  +  Gbc^T D^-1 Gab^T")
print("  -> product of two programmed matrices (normalized) + skip term,")
print("     computed in ONE analog settling, no intermediate readout.")
print()
print("Floating b-line voltages (conductance-weighted averages of x):")
print(np.round(Vb, 4))
print("  each in [min x, max x]? ", bool(Vb.min() >= x.min() - 1e-12
                                         and Vb.max() <= x.max() + 1e-12))

# --- sanity: is M_eff genuinely different from any single crossbar could do? ---
# Of course any fixed linear map fits in ONE crossbar of the same size; the point
# is composition: reprogram ONLY stage Gab (e.g. a learned layer) and the
# composed map updates physically, no digital matmul needed.
Gab2 = rng.uniform(0.1, 1.0, (N, N))
D2 = np.diag(Gab2.sum(axis=0) + Gbc.sum(axis=1))
M2 = Gac.T + Gbc.T @ np.linalg.inv(D2) @ Gab2.T
print()
print("Reprogramming stage-1 alone changes composed map; ||M2-M_eff||_F =",
      round(np.linalg.norm(M2 - M_eff), 4))
