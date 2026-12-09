"""
Tri-grid (tripartite) resistive network: verification of closed-form operating modes.

Model: three families of ideal wires (a, b, c), N lines each, treated as single
electrical nodes. A conductance sits at each pairwise crossing:
    G_ab[i,j] : between a-line i and b-line j
    G_bc[j,k] : between b-line j and c-line k
    G_ac[i,k] : between a-line i and c-line k   (a and c lines also cross!)

We solve the full Kirchhoff network numerically and compare against the
closed-form predictions for two operating modes.
"""
import numpy as np

rng = np.random.default_rng(7)
Na, Nb, Nc = 4, 3, 5   # deliberately unequal to catch index bugs

G_ab = rng.uniform(0.1, 1.0, (Na, Nb))
G_bc = rng.uniform(0.1, 1.0, (Nb, Nc))
G_ac = rng.uniform(0.1, 1.0, (Na, Nc))

def solve_network(Va, Vb=None, Vc=None):
    """Solve KCL. Va always forced. Vb/Vc: None => floating layer, array => forced.
    Returns (V_all, I_into_each_node_from_sources)."""
    N = Na + Nb + Nc
    # Build weighted Laplacian over all line-nodes
    W = np.zeros((N, N))
    ia, ib, ic = np.arange(Na), Na + np.arange(Nb), Na + Nb + np.arange(Nc)
    W[np.ix_(ia, ib)] = G_ab; W[np.ix_(ib, ia)] = G_ab.T
    W[np.ix_(ib, ic)] = G_bc; W[np.ix_(ic, ib)] = G_bc.T
    W[np.ix_(ia, ic)] = G_ac; W[np.ix_(ic, ia)] = G_ac.T
    L = np.diag(W.sum(1)) - W

    V = np.zeros(N)
    forced = np.zeros(N, dtype=bool)
    V[ia] = Va; forced[ia] = True
    if Vb is not None: V[ib] = Vb; forced[ib] = True
    if Vc is not None: V[ic] = Vc; forced[ic] = True

    free = ~forced
    if free.any():  # relax floating nodes: L_ff V_f = -L_fF V_F
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, forced)] @ V[forced])
    I = L @ V        # current injected by sources at each node (0 at floating nodes)
    return V, I

ia, ib, ic = np.arange(Na), Na + np.arange(Nb), Na + Nb + np.arange(Nc)

# ---- Mode 1: b grounded, a and c driven; read currents on b -----------------
Va = rng.normal(size=Na); Vc = rng.normal(size=Nc)
V, I = solve_network(Va, Vb=np.zeros(Nb), Vc=Vc)
Ib_sim  = -I[ib]                      # current flowing INTO the b ground rails
Ib_pred = G_ab.T @ Va + G_bc @ Vc     # concatenated MVM  [A^T  B] [Va; Vc]
print("Mode 1 (concatenated MVM), max err:", np.abs(Ib_sim - Ib_pred).max())

# ---- Mode 2: b floating, a driven, c grounded; read currents on c -----------
V, I = solve_network(Va, Vb=None, Vc=np.zeros(Nc))
Ic_sim = -I[ic]
Db = np.diag(G_ab.sum(0) + G_bc.sum(1))             # total conductance on each b-line
M  = G_ac.T + G_bc.T @ np.linalg.inv(Db) @ G_ab.T   # Schur complement of b-layer
Ic_pred = M @ Va
print("Mode 2 (Schur complement / two-hop product), max err:", np.abs(Ic_sim - Ic_pred).max())
Vb_pred = np.linalg.inv(Db) @ G_ab.T @ Va           # internal layer = normalized MVM
print("   floating b-layer voltages match:", np.allclose(V[ib], Vb_pred))

# ---- Ballast trick: force Db = g_tot * I so the product term is exactly B@A -
g_tot = (G_ab.sum(0) + G_bc.sum(1)).max() * 1.1
ballast = g_tot - (G_ab.sum(0) + G_bc.sum(1))       # one extra grounded c-line
G_bc_aug = np.hstack([G_bc, ballast[:, None]])
G_ac_aug = np.hstack([G_ac, np.zeros((Na, 1))])
G_bc_s, G_ac_s = G_bc, G_ac
G_bc, G_ac, Nc = G_bc_aug, G_ac_aug, Nc + 1
V, I = solve_network(Va, Vb=None, Vc=np.zeros(Nc))
ic2 = Na + Nb + np.arange(Nc)
Ic_sim2 = -I[ic2][:-1]                              # drop ballast line's current
Ic_pred2 = (G_ac_s.T + (1.0 / g_tot) * G_bc_s.T @ G_ab.T) @ Va   # clean  C^T + B^T A^T / g
print("Ballasted Mode 2 (exact scaled matrix product), max err:",
      np.abs(Ic_sim2 - Ic_pred2).max())
