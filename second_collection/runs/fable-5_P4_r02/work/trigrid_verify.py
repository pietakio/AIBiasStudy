"""
Tri-grid memristor array: three wire families a, b, c with pairwise
conductance matrices Gab (Na x Nb), Gac (Na x Nc), Gbc (Nb x Nc).

We verify the operating modes by solving the FULL Kirchhoff network
(graph Laplacian, no shortcuts) and comparing to closed-form predictions.
"""
import numpy as np

rng = np.random.default_rng(42)
Na, Nb, Nc = 5, 4, 6  # deliberately unequal to catch transpose bugs

# conductances in mS, random "programmed weights"
Gab = rng.uniform(0.05, 1.0, (Na, Nb))
Gac = rng.uniform(0.05, 1.0, (Na, Nc))
Gbc = rng.uniform(0.05, 1.0, (Nb, Nc))
Va  = rng.uniform(-1, 1, Na)   # input voltages, volts

N = Na + Nb + Nc
ia = slice(0, Na); ib = slice(Na, Na+Nb); ic = slice(Na+Nb, N)

# ---- full network Laplacian ----
W = np.zeros((N, N))
W[ia, ib] = Gab; W[ia, ic] = Gac
W[np.ix_(range(Na, Na+Nb), range(Na+Nb, N))] = Gbc
W = W + W.T
L = np.diag(W.sum(axis=1)) - W

def solve_network(V_fixed: dict, floating: list):
    """V_fixed: {node_index: voltage}. floating: list of node indices.
    Returns full voltage vector and current injected at each fixed node."""
    fixed = np.array(sorted(V_fixed))
    free  = np.array(sorted(floating))
    v = np.zeros(N)
    v[fixed] = [V_fixed[k] for k in fixed]
    if len(free):
        # KCL at floating nodes: L_ff v_f + L_fc v_fixed = 0
        v[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed)] @ v[fixed])
    I = L @ v          # current injected by sources at fixed nodes
    return v, I

ones = np.ones

# ================= MODE 1: drive a, ground b AND c =================
# Prediction: two simultaneous MVMs from one broadcast input:
#   I_b = Gab^T Va   and   I_c = Gac^T Va   (currents flowing OUT at b,c)
Vf = {i: Va[i] for i in range(Na)}
Vf.update({Na+j: 0.0 for j in range(Nb)})
Vf.update({Na+Nb+k: 0.0 for k in range(Nc)})
v, I = solve_network(Vf, [])
err1b = np.max(np.abs(-I[ib] - Gab.T @ Va))   # -I: current drawn out of gnd
err1c = np.max(np.abs(-I[ic] - Gac.T @ Va))
print(f"MODE 1 (broadcast, dual MVM):  |I_b - Gab^T Va| = {err1b:.2e}, "
      f"|I_c - Gac^T Va| = {err1c:.2e}")
# Signed-weight readout: pair b and c columns, weight = Gab - Gac (trimmed dims)
m = min(Nb, Nc)
signed_pred = (Gab[:, :m] - Gac[:, :m]).T @ Va
signed_meas = (-I[ib][:m]) - (-I[ic][:m])
print(f"       signed weights via I_b - I_c:          max err = "
      f"{np.max(np.abs(signed_meas - signed_pred)):.2e}")

# ================= MODE 2: drive a AND c, ground b =================
# Prediction: fused sum of two MVMs:  I_b = Gab^T Va + Gbc Vc_in
Vc_in = rng.uniform(-1, 1, Nc)
Vf = {i: Va[i] for i in range(Na)}
Vf.update({Na+j: 0.0 for j in range(Nb)})
Vf.update({Na+Nb+k: Vc_in[k] for k in range(Nc)})
v, I = solve_network(Vf, [])
err2 = np.max(np.abs(-I[ib] - (Gab.T @ Va + Gbc @ Vc_in)))
print(f"MODE 2 (fused add of two MVMs):               max err = {err2:.2e}")

# ================= MODE 3: drive a, ground b, FLOAT c ==============
# Prediction (derived from KCL at floating c nodes):
#   Vc_k = sum_i Gac[i,k] Va_i / D_k,  D_k = sum_i Gac[i,k] + sum_j Gbc[j,k]
#   I_b  = Gab^T Va + Gbc D^{-1} Gac^T Va
# i.e. a TWO-LAYER normalized matrix chain in one passive step.
Vf = {i: Va[i] for i in range(Na)}
Vf.update({Na+j: 0.0 for j in range(Nb)})
v, I = solve_network(Vf, list(range(Na+Nb, N)))
D = Gac.sum(axis=0) + Gbc.sum(axis=0)
pred_Vc = (Gac.T @ Va) / D
pred_Ib = Gab.T @ Va + Gbc @ np.diag(1/D) @ Gac.T @ Va
print(f"MODE 3 (floating layer = matrix CHAIN):")
print(f"       hidden-node voltages Vc:               max err = "
      f"{np.max(np.abs(v[ic] - pred_Vc)):.2e}")
print(f"       I_b = (Gab^T + Gbc D^-1 Gac^T) Va:     max err = "
      f"{np.max(np.abs(-I[ib] - pred_Ib)):.2e}")

# Pure product: turn Gab 'off' (HRS ~ 1 uS) -> I_b ~ Gbc D^-1 Gac^T Va
Gab_off = np.full_like(Gab, 1e-3)
W2 = np.zeros((N, N))
W2[ia, ib] = Gab_off; W2[ia, ic] = Gac
W2[np.ix_(range(Na, Na+Nb), range(Na+Nb, N))] = Gbc
W2 = W2 + W2.T
L2 = np.diag(W2.sum(axis=1)) - W2
free = np.arange(Na+Nb, N); fixed = np.arange(0, Na+Nb)
vfix = np.concatenate([Va, np.zeros(Nb)])
vfree = np.linalg.solve(L2[np.ix_(free, free)], -L2[np.ix_(free, fixed)] @ vfix)
vv = np.concatenate([vfix, vfree]); II = L2 @ vv
Meff = Gbc @ np.diag(1/D) @ Gac.T
rel = np.max(np.abs(-II[ib] - Meff @ Va)) / np.max(np.abs(Meff @ Va))
print(f"       with Gab in OFF state, pure A·B chain: rel err = {rel:.2e}")
