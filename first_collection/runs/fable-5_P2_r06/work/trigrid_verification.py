"""
Tri-grid ("triangular crossbar") verification.

Geometry: three coplanar wire families a_i, b_j, c_k (i,j,k = 0..n-1).
Triangular region: lines a_i, b_j, c_k are concurrent iff i + j + k = n - 1.
At each triple point we place a 3-terminal "star": an internal node m connected
to the three lines through conductances (g_a, g_b, g_c)  [three memristors].

Checks performed:
  1. Linearity / Y-Delta reduction: the full circuit is exactly equivalent to
     three coupled "effective crossbars" with per-node delta conductances
        G_ab = g_a g_b / S,  G_bc = g_b g_c / S,  G_ca = g_c g_a / S,  S = g_a+g_b+g_c.
  2. Programmability: for ANY positive targets (p, q, r) = (G_ab, G_bc, G_ca)
     at a node, the star values are uniquely recoverable in closed form:
        alpha = sqrt(p r / q), beta = sqrt(p q / r), gamma = sqrt(q r / p)
        g_a = alpha (alpha+beta+gamma), etc.
     => the tri-grid realizes three arbitrary positive matrices A, B, C
        simultaneously, using only 3n wires (vs 6n for three crossbars).
  3. Read mode (virtual ground on b): I_b = A^T V_a + B V_c  (fused MVM-add).
  4. Floating-b mode: the circuit physically solves a linear system
        V_b = D^{-1} (A^T V_a + B V_c),  D = diag of total conductance per b line,
     and this solution is exactly the minimizer of total dissipated power
     (minimum-dissipation / co-content principle) => analog quadratic solver.
"""
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(7)
n = 6
nodes = [(i, j, k) for i in range(n) for j in range(n)
         for k in [n - 1 - i - j] if 0 <= k < n]
print(f"n = {n} lines per family, {len(nodes)} triple points, "
      f"{3*len(nodes)} memristors, {3*n} wire ports")

# ---------- 1) random stars; exact circuit solve vs Y-Delta prediction ----------
g = {nd: rng.uniform(0.1, 1.0, 3) for nd in nodes}   # (g_a, g_b, g_c) per node

Va = rng.uniform(-1, 1, n)
Vc = rng.uniform(-1, 1, n)
Vb = np.zeros(n)                                      # virtual ground readout

# exact: each star's internal node settles at the g-weighted mean of its 3 lines
I_b_exact = np.zeros(n)
for (i, j, k), (ga, gb, gc) in g.items():
    Vm = (ga * Va[i] + gb * Vb[j] + gc * Vc[k]) / (ga + gb + gc)
    I_b_exact[j] += gb * (Vm - Vb[j])                 # current delivered into b_j

# Y-Delta effective matrices
A = np.zeros((n, n))   # a-b coupling: A[i, j]
B = np.zeros((n, n))   # b-c coupling: B[j, k]
C = np.zeros((n, n))   # c-a coupling: C[k, i]
for (i, j, k), (ga, gb, gc) in g.items():
    S = ga + gb + gc
    A[i, j] = ga * gb / S
    B[j, k] = gb * gc / S
    C[k, i] = gc * ga / S

I_b_delta = A.T @ Va + B @ Vc
print("1) circuit vs Y-Delta max |err|:", np.max(np.abs(I_b_exact - I_b_delta)))

# ---------- 2) inverse programming: arbitrary positive (p,q,r) per node ----------
targets = {nd: rng.uniform(0.05, 1.0, 3) for nd in nodes}   # (p, q, r)
worst = 0.0
for nd, (p, q, r) in targets.items():
    al, be, ga_ = np.sqrt(p*r/q), np.sqrt(p*q/r), np.sqrt(q*r/p)
    s = al + be + ga_
    gA, gB, gC = al*s, be*s, ga_*s
    S = gA + gB + gC
    worst = max(worst, abs(gA*gB/S - p), abs(gB*gC/S - q), abs(gC*gA/S - r))
print("2) closed-form programming of targets, max |err|:", worst)

# ---------- 3) fused multiply-add is just (1) restated: I_b = A^T Va + B Vc -----
print("3) fused MVM-add  I_b = A^T Va + B Vc  verified above.")

# ---------- 4) floating b-lines: physical solve of a linear system --------------
# Reduce stars to deltas; unknown V_b couples to a and c lines (fixed sources).
# KCL on b_j: sum over nodes on b_j of [A[i,j](Va[i]-Vb[j]) + B[j,k](Vc[k]-Vb[j])] = 0
# Note b_j couples only to fixed lines (b-b coupling absent in tripartite slice
# geometry => D is diagonal here).
D = A.sum(axis=0) + B.sum(axis=1)
Vb_float = (A.T @ Va + B @ Vc) / D

# minimum-dissipation check: V_b must minimize total power over the delta network
def power(vb):
    P = 0.0
    for (i, j, k), (ga, gb, gc) in g.items():
        S = ga + gb + gc
        P += (ga*gb/S)*(Va[i]-vb[j])**2 + (gb*gc/S)*(vb[j]-Vc[k])**2 \
           + (gc*ga/S)*(Vc[k]-Va[i])**2
    return P
res = minimize(power, np.zeros(n), method="BFGS", tol=1e-14)
print("4) floating-b: |circuit - argmin dissipation|:",
      np.max(np.abs(Vb_float - res.x)))
print("   V_b(float) =", np.round(Vb_float, 4))
