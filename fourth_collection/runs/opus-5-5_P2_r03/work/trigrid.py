import numpy as np
rng = np.random.default_rng(0)
N = 5
# Indexing read from the sketch: R_ij at a-line i, b-line j; c-line k passes through (i,j) iff k = i - j + 2
verts = [(i, j, i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
print("triple vertices:", len(verts), "| a-b crossings outside hexagon:", N*N-len(verts))

# --- 1) Gated (3-terminal) cell: I_ij = W_ij * z_k * x_i, b-lines at virtual ground
x, z = rng.random(N), rng.random(N)
W = np.ones((N, N))
y = np.zeros(N)
for i, j, k in verts: y[j] += W[i, j] * x[i] * z[k]
ref = np.correlate(np.pad(x, 2), z, mode='valid')   # y_j = sum_d z_d x_{j+d-2}
print("gated, uniform W -> correlation of x with z:", np.allclose(y, ref))

# --- 2) Passive delta cell (g_ab, g_bc, g_ac per vertex), c-lines floating: effective a->b map
gab, gbc, gac = (rng.uniform(1, 10, len(verts)) for _ in range(3))
Gab, Gac, Gcb = np.zeros((N,N)), np.zeros((N,N)), np.zeros((N,N))
for n, (i, j, k) in enumerate(verts):
    Gab[i,j] += gab[n]; Gac[i,k] += gac[n]; Gcb[k,j] += gbc[n]
Dc = Gac.sum(0) + Gcb.sum(1)                         # total conductance on each c-line
Va = rng.standard_normal(N)                           # b at virtual ground
Vc = (Gac.T @ Va) / Dc                               # KCL at floating c-lines
Ib_direct = Gab.T @ Va + Gcb.T @ Vc
Ib_schur  = (Gab + Gac @ np.diag(1/Dc) @ Gcb).T @ Va
print("floating c-lines = Schur complement G_ab + G_ac D^-1 G_cb:", np.allclose(Ib_direct, Ib_schur))
