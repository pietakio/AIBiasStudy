"""
Tri-grid (tripartite) memristor network analysis.

Three line families a, b, c (n lines each), pairwise coupled by
conductance matrices G_ab, G_ac, G_bc  (all entries >= 0, passive).

Experiment:
  - drive a-lines with voltages V_a
  - hold b-lines at virtual ground (read currents I_b, as in a crossbar)
  - leave c-lines FLOATING (no source, no ground: KCL => I_c = 0)

Claim to verify (Schur complement / Kron reduction):
  I_b = ( G_ab^T  +  G_bc  D_c^{-1}  G_ac^T ) V_a
  where D_c = diag of total conductance hanging on each c line.

i.e. direct paths a->b  PLUS  two-hop paths a->c->b  = a matrix product,
computed passively in one step.

Second experiment: add shunt-to-ground trim conductances on the c lines so
that D_c = d*I (uniform). Then the computation becomes an EXACT scaled
matrix product:  I_b = G_ab^T V_a + (1/d) G_bc G_ac^T V_a.
"""
import numpy as np

rng = np.random.default_rng(7)
n = 5  # lines per family, like the 5x5 sketch

# random nonnegative conductance matrices (in mS, say)
G_ab = rng.uniform(0.1, 1.0, (n, n))   # entry [i,j]: device between a_i, b_j
G_ac = rng.uniform(0.1, 1.0, (n, n))   # entry [i,k]: device between a_i, c_k
G_bc = rng.uniform(0.1, 1.0, (n, n))   # entry [j,k]: device between b_j, c_k

V_a = rng.uniform(-1, 1, n)            # input vector (differential encoding ok)

def solve_trigrid(G_ab, G_ac, G_bc, V_a, c_shunt=None):
    """Full Kirchhoff solve of the tripartite network.
    a driven, b grounded, c floating (optionally with shunts to ground).
    Returns currents flowing out of the b terminals (into virtual ground).
    """
    n_a, n_b = G_ab.shape
    n_c = G_ac.shape[1]
    N = n_a + n_b + n_c
    ia = slice(0, n_a); ib = slice(n_a, n_a + n_b); ic = slice(n_a + n_b, N)

    # build full graph Laplacian
    L = np.zeros((N, N))
    L[ia, ib] = -G_ab; L[ib, ia] = -G_ab.T
    L[ia, ic] = -G_ac; L[ic, ia] = -G_ac.T
    L[ib, ic] = -G_bc; L[ic, ib] = -G_bc.T
    d = -L.sum(axis=1)
    L[np.diag_indices(N)] = d
    if c_shunt is not None:            # shunt conductances c_k -> ground
        L[ic, ic] += np.diag(c_shunt)

    # unknowns: V_c (floating).  Known: V_a (driven), V_b = 0.
    V = np.zeros(N); V[ia] = V_a
    L_cc = L[ic, ic]
    rhs  = -(L[ic, ia] @ V_a)          # - L_ca V_a - L_cb*0
    V_c  = np.linalg.solve(L_cc, rhs)
    V[ic] = V_c

    I_into_nodes = L @ V               # nodal current injections
    I_b = -I_into_nodes[ib]            # current delivered INTO virtual grounds
    return I_b, V_c

# ---- experiment 1: floating c-layer => Schur complement -------------------
I_b_sim, V_c = solve_trigrid(G_ab, G_ac, G_bc, V_a)

D_c = np.diag(G_ac.sum(axis=0) + G_bc.sum(axis=0))
G_eff = G_ab.T + G_bc @ np.linalg.inv(D_c) @ G_ac.T
I_b_formula = G_eff @ V_a

print("=== Experiment 1: floating middle layer ===")
print("I_b from full Kirchhoff solve :", np.round(I_b_sim, 6))
print("I_b from Schur-complement law :", np.round(I_b_formula, 6))
print("max |error|                   :", np.abs(I_b_sim - I_b_formula).max())

# ---- experiment 2: shunt-trimmed c lines => exact matrix product ----------
deg_c = G_ac.sum(axis=0) + G_bc.sum(axis=0)
d_tot = deg_c.max() * 1.2              # target uniform degree
shunt = d_tot - deg_c                  # trim each c line up to d_tot

I_b_sim2, _ = solve_trigrid(G_ab, G_ac, G_bc, V_a, c_shunt=shunt)
I_b_product = (G_ab.T + (G_bc @ G_ac.T) / d_tot) @ V_a

print("\n=== Experiment 2: shunt-trimmed c layer (exact scaled product) ===")
print("I_b from full Kirchhoff solve :", np.round(I_b_sim2, 6))
print("G_ab^T V + (1/d) G_bc G_ac^T V:", np.round(I_b_product, 6))
print("max |error|                   :", np.abs(I_b_sim2 - I_b_product).max())

# ---- experiment 3: kill the direct a-b devices => pure two-layer network --
I_b_sim3, _ = solve_trigrid(np.zeros((n, n)), G_ac, G_bc, V_a, c_shunt=d_tot - deg_c)
I_b_pure = (G_bc @ G_ac.T / d_tot) @ V_a
print("\n=== Experiment 3: no direct a-b devices -> pure matrix product ===")
print("I_b simulated                 :", np.round(I_b_sim3, 6))
print("(1/d) * G_bc G_ac^T V_a       :", np.round(I_b_pure, 6))
print("max |error|                   :", np.abs(I_b_sim3 - I_b_pure).max())

# ---- bonus: Y junction stores products -------------------------------------
# a star (Y) of 3 memristors g1,g2,g3 at a triple point is, by Y-Delta,
# equivalent to pairwise couplings  G_12 = g1*g2/(g1+g2+g3), etc.
g = np.array([0.7, 0.4, 0.9])
G_delta = np.array([g[0]*g[1], g[1]*g[2], g[0]*g[2]]) / g.sum()
# numeric check via 3-node Laplacian, eliminating the center node:
L_star = np.diag(g)                    # leaves to center
Lfull = np.zeros((4, 4))
Lfull[:3, 3] = -g; Lfull[3, :3] = -g
Lfull[np.diag_indices(4)] = [g[0], g[1], g[2], g.sum()]
L_red = Lfull[:3, :3] - np.outer(Lfull[:3, 3], Lfull[3, :3]) / Lfull[3, 3]
print("\n=== Y-Delta: triple-point star stores normalized PRODUCTS ===")
print("predicted G_12,G_23,G_13      :", np.round(G_delta, 6))
print("Kron-reduced off-diagonals    :", np.round([-L_red[0,1], -L_red[1,2], -L_red[0,2]], 6))
