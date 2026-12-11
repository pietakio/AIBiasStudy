import numpy as np
rng = np.random.default_rng(42)
N = 5

# Random positive conductance matrices for the three crossings
Gab = rng.uniform(0.1, 1.0, (N, N))   # a-lines x b-lines
Gbc = rng.uniform(0.1, 1.0, (N, N))   # b-lines x c-lines
Gac = rng.uniform(0.1, 1.0, (N, N))   # a-lines x c-lines

Va = rng.uniform(-1, 1, N)            # driven inputs
# c-lines held at virtual ground (0 V), b-lines FLOATING

# ---- Brute force: full 3N-node Laplacian solve ----
# Node order: a(0..N-1), b(N..2N-1), c(2N..3N-1)
L = np.zeros((3*N, 3*N))
def stamp(L, G, off1, off2):
    for i in range(N):
        for j in range(N):
            g = G[i, j]
            L[off1+i, off1+i] += g; L[off2+j, off2+j] += g
            L[off1+i, off2+j] -= g; L[off2+j, off1+i] -= g
stamp(L, Gab, 0, N); stamp(L, Gbc, N, 2*N); stamp(L, Gac, 0, 2*N)

V = np.zeros(3*N)
V[:N] = Va                                  # known: a driven
# Unknown: V_b (floating => net nodal current = 0). Known: V_c = 0.
Lbb = L[N:2*N, N:2*N]
rhs = -L[N:2*N, :N] @ Va                    # (V_c = 0 contributes nothing)
Vb = np.linalg.solve(Lbb, rhs)
V[N:2*N] = Vb

# Current flowing INTO each grounded c-line (what the TIAs read)
I_c_brute = -(L @ V)[2*N:]  # net current delivered to c nodes
# sign: current into node from network = -(L V) at grounded nodes... check both signs
I_c_direct = Gac.T @ Va + Gbc.T @ Vb        # physical sum of branch currents into c

# ---- Closed form: skip connection + normalized product ----
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))   # total conductance hanging on each b-line
M_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
I_c_formula = M_eff @ Va

print("brute-force vs branch-sum  :", np.max(np.abs(I_c_brute - I_c_direct)))
print("brute-force vs closed form :", np.max(np.abs(I_c_brute - I_c_formula)))
print()
print("I_c (brute) :", np.round(I_c_brute, 6))
print("I_c (form)  :", np.round(I_c_formula, 6))
print()
# Mode A sanity check too: drive Vb = -Va, c grounded, b NOT floating
I_modeA = Gac.T @ Va + Gbc.T @ (-Va)
print("Mode A signed weights, (Gac-Gbc)^T Va check:",
      np.max(np.abs(I_modeA - (Gac - Gbc).T @ Va)))
