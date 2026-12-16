import numpy as np
rng = np.random.default_rng(0)

# Lattice coordinates: vertex (i,j) = i*e1 + j*e2, e1=(1,0), e2=(1/2,sqrt3/2)
#   b-lines (horizontal): j const
#   a-lines (along e2):    i const
#   c-lines (along e2-e1): k = i + j const   <-- the triangular-lattice constraint
N, M = 5, 5                    # a-lines, b-lines; c-lines needed: N+M-1
K = N + M - 1

# ---------- 1. Passive resistors: still only linear, but floating c-lines -> Schur complement
# Delta element at each triple point: memristors a-b, b-c, a-c
Gab = rng.uniform(.1, 1, (N, M)); Gbc = np.zeros((M, K)); Gac = np.zeros((N, K))
for i in range(N):
    for j in range(M):
        Gbc[j, i+j] = rng.uniform(.1, 1); Gac[i, i+j] = rng.uniform(.1, 1)
# full nodal analysis: drive a, ground b (virtual ground), c floating
n = N + M + K; L = np.zeros((n, n))
def add(p, q, g):
    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
A = lambda i: i; B = lambda j: N+j; C = lambda k: N+M+k
for i in range(N):
    for j in range(M): add(A(i), B(j), Gab[i,j])
for j in range(M):
    for k in range(K):
        if Gbc[j,k]: add(B(j), C(k), Gbc[j,k])
for i in range(N):
    for k in range(K):
        if Gac[i,k]: add(A(i), C(k), Gac[i,k])
Va = rng.uniform(-1, 1, N)
cidx = [C(k) for k in range(K)]; aidx = list(range(N)); bidx = [B(j) for j in range(M)]
Vc = np.linalg.solve(L[np.ix_(cidx,cidx)], -L[np.ix_(cidx,aidx)] @ Va)   # KCL at floating c
V = np.zeros(n); V[aidx] = Va; V[cidx] = Vc
Ib = -(L @ V)[bidx]            # current flowing out into the virtual-ground b terminals
D = Gac.sum(0) + Gbc.sum(0)
Ib_formula = Gab.T @ Va + Gbc @ (Gac.T @ Va / D)
print("passive, floating c: I_b = Gab^T Va + Gbc D^-1 Gac^T Va ?", np.allclose(Ib, Ib_formula))

# ---------- 2. Active: transistor at each triple point. Channel a<->c, gate on b.
# Triode: I = beta*[(Vg-Vt)*Vds - Vds^2/2]. Differential drive (+x, -x) cancels the square term.
beta = rng.uniform(.8, 1.2, (N, M)) * 0 + 1.0   # set uniform first
x = rng.uniform(-.2, .2, N)    # on a-lines (small Vds)
y = rng.uniform(0, 1, M)       # gate overdrive on b-lines
def read_c(x, y, beta):
    I = np.zeros(K)
    for i in range(N):
        for j in range(M):
            I[i+j] += beta[i,j]*((y[j])*x[i] - x[i]**2/2)   # c at virtual ground
    return I
Ic = (read_c(x, y, beta) - read_c(-x, y, beta)) / 2
print("read c-lines = convolution x*y ?", np.allclose(Ic, np.convolve(x, y)))

# Rotate the roles: gate b=w, drive c with delta, read a  -> correlation (dL/dx of a conv layer)
w = y; delta = rng.uniform(-.2, .2, K)
Ia = np.zeros(N)
for i in range(N):
    for j in range(M):
        Ia[i] += w[j]*delta[i+j]      # linearised triode, a at virtual ground
print("read a-lines = correlation (conv backward pass dL/dx) ?",
      np.allclose(Ia, np.correlate(delta, w, 'valid')))

# Programmable weights (e.g. FeFET / memtransistor threshold per site): weighted bilinear form
beta = rng.uniform(.5, 1.5, (N, M))
Ic = (read_c(x, y, beta) - read_c(-x, y, beta)) / 2
T = np.zeros((N, M, K))
for i in range(N):
    for j in range(M): T[i,j,i+j] = beta[i,j]
print("weighted: I_c = sum_ij T_ijk x_i y_j with T supported on k=i+j ?",
      np.allclose(Ic, np.einsum('ijk,i,j->k', T, x, y)))
print(f"tensor entries N*M*K = {N*M*K}, programmable (nonzero) = {N*M}")
