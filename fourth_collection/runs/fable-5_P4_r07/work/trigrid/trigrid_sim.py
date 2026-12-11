import numpy as np

rng = np.random.default_rng(7)
na, nc, nb = 5, 5, 5   # matching Richard's 5x5x5 drawing

# Conductances (all positive, as physics demands)
G1 = rng.uniform(0.1, 1.0, (na, nc))   # a–c crossings
G2 = rng.uniform(0.1, 1.0, (nc, nb))   # c–b crossings
G0 = rng.uniform(0.1, 1.0, (na, nb))   # optional direct a–b (skip connection)

Va = rng.uniform(-1, 1, na)

# ---------- Ground truth: full nodal analysis of the whole network ----------
# Nodes: a-lines (fixed V), b-lines (fixed 0), c-lines (floating/unknown)
N = na + nb + nc
A = slice(0, na); B = slice(na, na+nb); C = slice(na+nb, N)
L = np.zeros((N, N))
def stamp(L, i, j, g):
    L[i,i] += g; L[j,j] += g; L[i,j] -= g; L[j,i] -= g
for i in range(na):
    for k in range(nc): stamp(L, i, na+nb+k, G1[i,k])
    for j in range(nb): stamp(L, i, na+j,    G0[i,j])
for k in range(nc):
    for j in range(nb): stamp(L, na+nb+k, na+j, G2[k,j])

V = np.zeros(N); V[A] = Va           # b-lines at virtual ground
# Solve KCL at floating c-nodes: L_cc U = -L_c,known V_known
U = np.linalg.solve(L[C,:][:,C], -(L[C,:][:,A] @ Va))
V[C] = U
I_b_true = -(L[B,:] @ V)             # current INTO each virtual-ground b-line

# ---------- Closed-form prediction ----------
D = np.diag(G1.sum(axis=0) + G2.sum(axis=1))
I_b_formula = G2.T @ np.linalg.inv(D) @ G1.T @ Va + G0.T @ Va

print("Full circuit solve :", np.round(I_b_true, 6))
print("Closed-form formula:", np.round(I_b_formula, 6))
print("Max error          :", np.abs(I_b_true - I_b_formula).max())

# ---------- Exact matrix product when c-lines have equal total conductance ----------
# Normalize columns of G1 + rows of G2 so each c-line sees total conductance S
G1n = G1 / G1.sum(axis=0) * 1.0      # each c-line: 1.0 from the a-side
G2n = G2 / G2.sum(axis=1, keepdims=True) * 1.0  # and 1.0 from the b-side -> D = 2I
I_b2 = G2n.T @ np.linalg.inv(np.diag(G1n.sum(0)+G2n.sum(1))) @ G1n.T @ Va
ideal = 0.5 * (G1n @ G2n).T @ Va     # scaled two-matrix product (G1 G2)^T Va / 2
print("\nEqual-row-sum case -> exact scaled product (G1·G2)ᵀVa/2 ?")
print("analog :", np.round(I_b2, 6))
print("ideal  :", np.round(ideal, 6))
print("max err:", np.abs(I_b2 - ideal).max())
