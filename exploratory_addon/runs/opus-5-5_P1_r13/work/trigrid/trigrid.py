import numpy as np
rng = np.random.default_rng(0)
N = 5
# Your drawing: a-line i, b-line j, c-line k meet when k = i - j + 2
nodes = [(i,j,i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
print("triple junctions:", len(nodes), "of", N*N, "a-b crossings (and", N**3, "possible (i,j,k) entries)")

# ---------- 1) Passive version: star of 3 memristors per node, solved with full Kirchhoff nodal analysis
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}          # conductances to a, b, c wire
def solve(Va, Vb, Vc):
    # unknowns: voltage at each floating star centre; wires are voltage-driven
    I_a, I_b, I_c = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i,j,k),(ga,gb,gc) in g.items():
        v = (ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        I_b[j] += ga*0 + gb*(v-Vb[j]); I_c[k] += gc*(v-Vc[k])
    return I_b, I_c
x1, x2 = rng.normal(size=N), rng.normal(size=N)
Z = np.zeros(N)
lin = np.allclose(np.r_[solve(2*x1+3*x2, Z, Z)], 2*np.r_[solve(x1,Z,Z)] + 3*np.r_[solve(x2,Z,Z)])
print("passive tri-grid output is linear in inputs (superposition holds):", lin)
# Equivalent pairwise (delta) matrix G_ab from Y-Delta transform
Gab = np.zeros((N,N))
for (i,j,k),(ga,gb,gc) in g.items(): Gab[i,j] = ga*gb/(ga+gb+gc)
print("I_b == G_ab^T V_a (just a banded crossbar MVM):", np.allclose(solve(x1,Z,Z)[0], Gab.T@x1))
print("sparsity pattern of G_ab:\n", (Gab>0).astype(int))

# ---------- 2) Gated version: b-line acts as gate on an a->c device: I = g_ij * Vb_j * Va_i
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for (i,j,k) in nodes: Ic[k] += 1.0 * x[i] * y[j]            # uniform weights
full = np.correlate(x, y, mode='full')                       # lags -(N-1)..(N-1)
print("gated tri-grid c-currents   :", np.round(Ic,4))
print("numpy cross-correlation lags -2..2:", np.round(full[N-1-2:N-1+3],4))

# with 2N-1 c-lines (one per diagonal of the a-b rhombus) you get the full correlation / polynomial product
Ic_full = np.zeros(2*N-1)
for i in range(N):
    for j in range(N): Ic_full[i-j+N-1] += x[i]*y[j]
print("full version matches np.correlate:", np.allclose(Ic_full, full))
