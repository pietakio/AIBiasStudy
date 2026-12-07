"""
Tri-grid (triangular-lattice) memristive array: nodal-analysis checks.

Geometry (matches sketch): a-lines (red, 60 deg), b-lines (yellow, horizontal),
c-lines (green, 120 deg). Site (i,j) = a_i ∩ b_j. Moving along a c-line steps
(i,j) -> (i+1,j+1), so the c-line through site (i,j) has index k = i - j + (N-1).

Case A: passive, linear devices. Each site has an internal node joined to a_i, b_j, c_k
        by three programmable conductances (a "star" / 3-terminal cell; Y-Delta
        equivalent to three pairwise devices). Lines a, b are driven; c lines held at
        virtual ground (TIA). We solve full MNA and test superposition / bilinearity.
Case B: idealised multiplicative cell (e.g. 1T1R in triode: gate <- a_i, drain <- b_j,
        source -> c_k): I = G_ij * x_i * w_j. Check output equals weighted
        cross-correlation of x and w.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
K = 2 * N - 1                     # number of c-lines needed to cover the full a-b rhombus
cidx = lambda i, j: i - j + (N - 1)

# ---------------- Case A: passive star cells ----------------
ga, gb, gc = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))   # siemens

def passive_readout(Va, Vb):
    """Internal node voltage of each star = conductance-weighted mean of its 3 lines.
    c-lines at 0 V (virtual ground). Returns current into each c-line TIA."""
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            g = ga[i, j] + gb[i, j] + gc[i, j]
            Vn = (ga[i, j] * Va[i] + gb[i, j] * Vb[j]) / g      # Vc = 0
            Ic[cidx(i, j)] += gc[i, j] * Vn
    return Ic

Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
I_both = passive_readout(Va, Vb)
I_a = passive_readout(Va, np.zeros(N))
I_b = passive_readout(np.zeros(N), Vb)
print("Case A (passive): max |I(Va,Vb) - I(Va,0) - I(0,Vb)| =",
      np.max(np.abs(I_both - I_a - I_b)), "A   (zero -> no cross/product term)")

# Equivalent ordinary crossbar: I_c = M_ac^T Va + M_bc^T Vb with Delta-equivalent conductances
Mac, Mbc = np.zeros((N, K)), np.zeros((N, K))
for i in range(N):
    for j in range(N):
        g = ga[i, j] + gb[i, j] + gc[i, j]
        Mac[i, cidx(i, j)] += ga[i, j] * gc[i, j] / g
        Mbc[j, cidx(i, j)] += gb[i, j] * gc[i, j] / g
I_xbar = np.concatenate([Mac, Mbc]).T @ np.concatenate([Va, Vb])
print("Case A: max |tri-grid - equivalent 2N x (2N-1) crossbar| =",
      np.max(np.abs(I_both - I_xbar)), "A")

# ---------------- Case B: multiplicative cells ----------------
G = rng.uniform(0.2, 1.0, (N, N))
x, w = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic[cidx(i, j)] += G[i, j] * x[i] * w[j]

# Uniform G -> plain cross-correlation of two *dynamic* vectors
Ic_u = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_u[cidx(i, j)] += x[i] * w[j]
ref = np.correlate(x, w, mode="full")          # index k = i - j + N-1
print("Case B (G=1): max |tri-grid - np.correlate(x,w)| =", np.max(np.abs(Ic_u - ref)))
print("Case B (G programmed): y_k = sum_{i-j=k} G_ij x_i w_j =", np.round(Ic, 4))
print("Storage: tri-grid sites =", N * N, " vs general 3-tensor entries =", N * K * N,
      " (each site fixes k = i - j, so T_ijk = G_ij * delta[k, i-j+N-1])")
