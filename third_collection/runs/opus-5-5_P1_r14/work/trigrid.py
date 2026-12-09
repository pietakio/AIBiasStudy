import numpy as np
rng = np.random.default_rng(0)
N = 5
# From the drawing: vertex R_ij sits on a-line i, b-line j, and c-line k = i - j + 2
verts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(verts), "of", N*N, "a-b crossings")

# --- Case 1: passive Y-junction at each triple point (3 memristors to a floating node)
gY = {v: rng.uniform(0.1, 1.0, 3) for v in verts}           # (g_a, g_b, g_c)
def line_currents(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in gY.items():
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)  # floating node voltage
        Ia[i] += ga*(Va[i]-Vn); Ib[j] += gb*(Vb[j]-Vn); Ic[k] += gc*(Vc[k]-Vn)
    return np.concatenate([Ia, Ib, Ic])

# Extract the 15x15 transfer matrix and test linearity
L = np.column_stack([line_currents(*np.split(e, 3)) for e in np.eye(3*N)])
x, y = rng.normal(size=15), rng.normal(size=15)
print("linear (superposition holds):", np.allclose(line_currents(*np.split(x+2*y,3)), L@(x+2*y)))
print("symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0),
      "| rank:", np.linalg.matrix_rank(L))

# Y-Delta: equivalent to three ordinary pairwise crossbars
Gab, Gbc, Gac = np.zeros((N,N)), np.zeros((N,N)), np.zeros((N,N))
for (i,j,k),(ga,gb,gc) in gY.items():
    S = ga+gb+gc; Gab[i,j] = ga*gb/S; Gbc[j,k] = gb*gc/S; Gac[i,k] = ga*gc/S
print("a-b coupling sparsity pattern (banded, |i-j|<=2):\n", (Gab>0).astype(int))
# Read c-lines at virtual ground, drive a and b: pure MVM with banded matrices
Va, Vb = rng.normal(size=N), rng.normal(size=N)
Ic = line_currents(Va, Vb, np.zeros(N))[2*N:]
print("I_c == -(Gac^T Va + Gbc^T Vb):", np.allclose(Ic, -(Gac.T@Va + Gbc.T@Vb)))

# --- Case 2: 3-terminal multiplicative device (e.g. memtransistor, triode regime)
# c-line acts as gate:  I_ab = w * Vc * (Va - Vb).  Sense on b at virtual ground, Va = const.
w = {v: rng.uniform(0.1, 1.0) for v in verts}
x = rng.normal(size=N)        # on c (gates)
Va = rng.normal(size=N)       # on a
Ib = np.zeros(N)
for (i,j,k), wv in w.items(): Ib[j] += wv * x[k] * Va[i]
# Because k = i - j + 2, i.e. i = j + k - 2: Ib_j = sum_k w * x_k * Va_{j+k-2}  -> a correlation/convolution
Ib_conv = np.array([sum(w[(j+k-2, j, k)] * x[k] * Va[j+k-2]
                        for k in range(N) if 0 <= j+k-2 < N) for j in range(N)])
print("multiplicative case == weighted sliding-window correlation:", np.allclose(Ib, Ib_conv))
