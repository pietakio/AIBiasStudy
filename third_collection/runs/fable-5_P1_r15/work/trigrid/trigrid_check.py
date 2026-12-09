import numpy as np
rng = np.random.default_rng(7)
n = 5
# random positive conductances for the three interleaved crossbars
Gab = rng.uniform(0.1, 1.0, (n, n))   # a_i -- b_j
Gbc = rng.uniform(0.1, 1.0, (n, n))   # b_j -- c_k
Gac = rng.uniform(0.1, 1.0, (n, n))   # a_i -- c_k

Va = rng.normal(size=n)               # driven inputs
# Unknowns: Vc (floating), b-lines held at virtual ground (Vb = 0)
# KCL on c_k: sum_i Gac[i,k](Va_i - Vc_k) + sum_j Gbc[j,k](0 - Vc_k) = 0
D  = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(D, Gac.T @ Va)

# exact current into each grounded b-line
I_b_exact = Gab.T @ Va + Gbc @ Vc     # (Gbc rows=b here) contributions from a and c

# closed-form claim: I_b = (Gab^T + Gbc_bxc * D^-1 * Gac^T) Va
M_eff = Gab.T + Gbc @ np.linalg.inv(D) @ Gac.T
I_b_formula = M_eff @ Va

print("max |exact - formula| =", np.max(np.abs(I_b_exact - I_b_formula)))
print("I_b =", np.round(I_b_exact, 4))

# sanity: full-network solve treating every line as a node, to be extra sure
# node order: [a(0..n-1), b(n..2n-1), c(2n..3n-1)]; a driven, b grounded, c floating
N = 3*n
L = np.zeros((N, N))
def add(i, j, g):
    L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for i in range(n):
    for j in range(n): add(i, n+j, Gab[i,j])
for j in range(n):
    for k in range(n): add(n+j, 2*n+k, Gbc[j,k])
for i in range(n):
    for k in range(n): add(i, 2*n+k, Gac[i,k])
V = np.zeros(N); V[:n] = Va           # b at 0 already
free = list(range(2*n, 3*n))          # only c floats
V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, list(range(0, 2*n)))] @ V[:2*n])
I_b_full = -(L @ V)[n:2*n]            # current delivered into grounded b terminals
print("max |full solve - formula| =", np.max(np.abs(I_b_full - I_b_formula)))
