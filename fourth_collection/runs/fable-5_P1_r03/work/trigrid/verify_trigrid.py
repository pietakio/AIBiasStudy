import numpy as np
rng = np.random.default_rng(7)

na, nb, nc = 6, 5, 3
Gab = rng.uniform(0.1, 1.0, (na, nb))   # mS, say
Gac = rng.uniform(0.1, 1.0, (na, nc))
Gbc = rng.uniform(0.1, 1.0, (nb, nc))
x = rng.uniform(-1, 1, na)              # input voltages on a-lines

# --- Brute-force: full nodal analysis of the tripartite network ---
N = na + nb + nc
A = np.zeros((N, N))                    # adjacency (conductances)
ia, ib, ic = slice(0,na), slice(na,na+nb), slice(na+nb,N)
A[ia, ib] = Gab; A[ib, ia] = Gab.T
A[ia, ic] = Gac; A[ic, ia] = Gac.T
A[ib, ic] = Gbc; A[ic, ib] = Gbc.T
L = np.diag(A.sum(1)) - A               # graph Laplacian

# a driven at x, b at virtual ground (0), c floating: solve KCL at c
v = np.zeros(N); v[ia] = x
v[ic] = np.linalg.solve(L[ic, ic], -(L[ic, ia] @ x))   # L_cc v_c + L_ca x = 0
I_b_circuit = -(L @ v)[ib]              # current flowing from array into TIAs at b

# --- Closed form: W_eff = Gab^T + Gbc^T D^-1 Gac^T  (Schur complement) ---
d = Gac.sum(0) + Gbc.sum(0)
P = Gbc @ np.diag(1/d) @ Gac.T          # product/low-rank term
W_eff = Gab.T + P
I_b_formula = W_eff @ x

print("max |circuit - formula| =", np.abs(I_b_circuit - I_b_formula).max())
print("rank of direct term Gab^T :", np.linalg.matrix_rank(Gab.T))
print("rank of product term      :", np.linalg.matrix_rank(P), f"(= nc = {nc})")

# --- Mode switch: ground the c-lines instead -> product term vanishes ---
v[ic] = 0.0
I_b_grounded = -(L @ v)[ib]
print("c grounded, max |I_b - Gab^T x| =", np.abs(I_b_grounded - Gab.T @ x).max())

# row sums of the normalized mixing matrix D^-1 Gac^T (attention-like averaging)
print("row sums of D^-1 Gac^T (<=1):", np.round((np.diag(1/d) @ Gac.T).sum(1), 3))
