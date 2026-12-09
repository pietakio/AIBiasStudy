"""
Tri-grid (tripartite) resistive crossbar simulation.

Three wire families: a (N_a lines), b (N_b lines), c (N_c lines).
Conductance matrices:
    P (N_a x N_b): a-b devices
    Q (N_b x N_c): b-c devices
    R (N_a x N_c): a-c devices

Mode 2: drive a with V_a, hold b at virtual ground (sense currents),
leave c floating. Claim: I_b = (P^T + Q D^{-1} R^T) V_a,
with D = diag(column sums of R + column sums of Q).

We verify by brute-force nodal analysis on the full network graph,
then explore the nonlinear-device case (memristive I-V: i = (g/beta)*sinh(beta*v)).
"""
import numpy as np
from scipy.optimize import fsolve

rng = np.random.default_rng(42)
Na, Nb, Nc = 5, 4, 3

# random positive conductances (mS scale)
P = rng.uniform(0.1, 1.0, (Na, Nb))
Q = rng.uniform(0.1, 1.0, (Nb, Nc))
R = rng.uniform(0.1, 1.0, (Na, Nc))

V_a = rng.uniform(-1, 1, Na)

# ---------- brute-force ground truth: full Laplacian nodal analysis ----------
N = Na + Nb + Nc
G = np.zeros((N, N))
ia, ib, ic = np.arange(Na), Na + np.arange(Nb), Na + Nb + np.arange(Nc)

def add_edges(G, rows, cols, W):
    for p, i in enumerate(rows):
        for q, j in enumerate(cols):
            w = W[p, q]
            G[i, j] -= w; G[j, i] -= w
            G[i, i] += w; G[j, j] += w

add_edges(G, ia, ib, P)          # a-b
add_edges(G, ib, ic, Q)          # b-c
add_edges(G, ia, ic, R)          # a-c

# Known voltages: V_a on a-lines, 0 on b-lines. Unknown: V_c (floating, zero injected current).
V = np.zeros(N)
V[ia] = V_a
# Solve KCL at floating c nodes: G[c, :] @ V = 0
Gcc = G[np.ix_(ic, ic)]
rhs = -(G[np.ix_(ic, ia)] @ V_a)   # b-lines at 0 contribute nothing
V_c_solved = np.linalg.solve(Gcc, rhs)
V[ic] = V_c_solved

# Current flowing OUT of the network INTO each virtual-ground TIA on b:
# injected current at b nodes needed to hold them at 0 is G[b,:] @ V; TIA sees -that
I_b_true = -(G[np.ix_(ib, ia)] @ V_a + G[np.ix_(ib, ic)] @ V_c_solved)

# ---------- closed-form claim ----------
D = np.diag(R.sum(axis=0) + Q.sum(axis=0))
M_eff = P.T + Q @ np.linalg.inv(D) @ R.T
I_b_formula = M_eff @ V_a
V_c_formula = np.linalg.inv(D) @ R.T @ V_a

print("=== LINEAR VERIFICATION ===")
print("V_c  (nodal solve):", np.round(V_c_solved, 6))
print("V_c  (formula)    :", np.round(V_c_formula, 6))
print("I_b  (nodal solve):", np.round(I_b_true, 6))
print("I_b  (formula)    :", np.round(I_b_formula, 6))
print("max |error|:", np.max(np.abs(I_b_true - I_b_formula)))

# rank of the correction term
corr = Q @ np.linalg.inv(D) @ R.T
print("\nrank of correction term Q D^-1 R^T:", np.linalg.matrix_rank(corr),
      f"(Nc = {Nc})  -> low-rank update of P^T, rank capped by # of c-lines")

# ---------- NONLINEAR devices: i = (g/beta) * sinh(beta * v) ----------
# Small-signal conductance at v=0 is exactly g, so beta->0 recovers linear case.
beta = 3.0
def dev_I(g, v):            # device current, elementwise
    return (g / beta) * np.sinh(beta * v)

def solve_nonlinear(V_a, amp=1.0):
    Va = amp * V_a
    def kcl_c(Vc):
        # net current into each c_k must be zero
        out = np.zeros(Nc)
        for k in range(Nc):
            out[k] = (dev_I(R[:, k], Va - Vc[k]).sum()        # from a-lines
                      + dev_I(Q[:, k], 0.0 - Vc[k]).sum())    # from b-lines (at 0)
        return out
    Vc = fsolve(kcl_c, np.zeros(Nc), full_output=False, xtol=1e-12)
    I_b = np.array([dev_I(P[:, j], Va).sum() + dev_I(Q[j, :], Vc).sum()
                    for j in range(Nb)])
    return I_b, Vc

print("\n=== NONLINEAR (memristive sinh I-V), beta =", beta, "===")
x1 = rng.uniform(-1, 1, Na); x2 = rng.uniform(-1, 1, Na)
I1, _ = solve_nonlinear(x1); I2, _ = solve_nonlinear(x2)
I12, _ = solve_nonlinear(x1 + x2)
print("superposition failure ||f(x1+x2) - f(x1) - f(x2)|| / ||f(x1+x2)|| =",
      np.linalg.norm(I12 - I1 - I2) / np.linalg.norm(I12))

# small amplitude -> matches linear formula; large amplitude -> hidden-layer nonlinearity
print("\namp   ||I_b_nonlin - M_eff@(amp*V_a)|| / ||I_b_nonlin||")
for amp in [0.01, 0.1, 0.3, 1.0]:
    Ib_nl, Vc_nl = solve_nonlinear(V_a, amp)
    Ib_lin = M_eff @ (amp * V_a)
    print(f"{amp:5.2f}  {np.linalg.norm(Ib_nl - Ib_lin)/np.linalg.norm(Ib_nl):.4e}")
