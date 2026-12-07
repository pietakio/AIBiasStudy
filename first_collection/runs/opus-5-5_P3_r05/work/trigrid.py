"""Tri-grid sanity checks: a-lines (index i), b-lines (index j), c-lines (index k=i+j).
Each lattice node (i,j) sits where a_i, b_j and c_{i+j} all meet."""
import numpy as np
rng = np.random.default_rng(1)
N = 5; K = 2*N - 1
gab, gbc, gac = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))   # Δ-node conductances

def passive_currents(Va, Vb, Vc):
    """Ideal wires, each node = three 2-terminal memristors between the 3 wires.
    Returns current flowing OUT of each line into the array."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            iab = gab[i,j]*(Va[i]-Vb[j]); ibc = gbc[i,j]*(Vb[j]-Vc[k]); iac = gac[i,j]*(Va[i]-Vc[k])
            Ia[i] += iab + iac; Ib[j] += -iab + ibc; Ic[k] += -ibc - iac
    return Ia, Ib, Ic

# 1) Superposition: c-currents with a and b both driven = sum of separate drives -> no x*y products
x, y = rng.normal(size=N), rng.normal(size=N)
z0 = np.zeros(K)
both = passive_currents(x, y, z0)[2]
sep = passive_currents(x, 0*y, z0)[2] + passive_currents(0*x, y, z0)[2]
print("1) passive superposition error:", np.abs(both - sep).max())

# 2) Float the c-lines: a->b transfer becomes G_ab + G_bc^T D^-1 G_ac  (a Schur complement)
Gab = gab                                   # (i,j)
Gac = np.zeros((N, K)); Gbc = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        Gac[i, i+j] += gac[i,j]; Gbc[j, i+j] += gbc[i,j]
D = Gac.sum(0) + Gbc.sum(0)
Vc_float = (Gac.T @ x) / D                   # zero net current on each floating c-line
Ib_meas = -passive_currents(x, np.zeros(N), Vc_float)[1]   # current arriving at grounded b
Ib_pred = Gab.T @ x + Gbc @ np.diag(1/D) @ Gac.T @ x
print("2) floating-c Schur-complement error:", np.abs(Ib_meas - Ib_pred).max())

# 3) Gated node (memtransistor in triode): I_bc = W*(Vg - Vt)*Vds  with gate on a-line
W = np.ones((N, N)); Vt = 0.0
def gated_c_currents(xg, yd):
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            Ic[i+j] += W[i,j]*(xg[i]-Vt)*yd[j]
    return Ic
print("3) gated tri-grid c-currents :", np.round(gated_c_currents(x, y), 4))
print("   np.convolve(x, y)         :", np.round(np.convolve(x, y), 4))
