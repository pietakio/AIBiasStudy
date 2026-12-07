"""Numerical checks for the tri-grid (three wire families, triangular lattice).

Indexing: a-line i, b-line j, c-line k meet at one node iff k = (i - j) mod N
(wrapped/toroidal version, so every pair of lines meets exactly once).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# ---- geometry of the drawn (unwrapped) hexagon: 5 lines per family ----
nodes = [(i, j) for i in range(5) for j in range(5) if abs(i - j) <= 2]
print("hexagon: triple points =", len(nodes), "of", 25, "a-b crossings")

# ---- Case 1: passive linear node (delta of 3 memristors per node) ----
Gab = rng.uniform(0.1, 1, (N, N))          # device between a_i and b_j at node (i,j)
Gac_node = rng.uniform(0.1, 1, (N, N))     # device a_i -- c_k at node (i,j)
Gbc_node = rng.uniform(0.1, 1, (N, N))     # device b_j -- c_k at node (i,j)
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = (i - j) % N
        Gac[i, k] = Gac_node[i, j]          # each (i,k) pair hit exactly once
        Gbc[j, k] = Gbc_node[i, j]          # each (j,k) pair hit exactly once
print("Gac, Gbc fully populated:", (Gac > 0).all(), (Gbc > 0).all())

# full 3N x 3N nodal admittance (Laplacian) matrix, I = Y V
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
Y = np.diag(A.sum(1)) - A

# float the c-lines (I_c = 0): effective a-b network is the Schur complement
Yaa = Y[:2*N, :2*N]; Yac = Y[:2*N, 2*N:]; Ycc = Y[2*N:, 2*N:]
Yeff = Yaa - Yac @ np.linalg.solve(Ycc, Yac.T)
Dc = np.diag(Ycc)
Gab_eff_formula = Gab + Gac @ np.diag(1/Dc) @ Gbc.T
print("floating-c transfer conductance == Gab + Gac Dc^-1 Gbc^T :",
      np.allclose(-Yeff[:N, N:], Gab_eff_formula))
# and the floating lines sit at conductance-weighted averages
Va, Vb = rng.normal(size=N), rng.normal(size=N)
Vc = np.linalg.solve(Ycc, -(Yac.T @ np.r_[Va, Vb]))
print("V_c == weighted mean of neighbours:",
      np.allclose(Vc, (Gac.T @ Va + Gbc.T @ Vb) / Dc))

# ---- Case 2: multiplying node (gate on c, channel between a and b) ----
# ideal: I_node = w_ij * Vc_k * (Va_i - 0), b-lines at virtual ground
a = rng.normal(size=N); c = rng.normal(size=N); w = np.ones((N, N))
Ib = np.array([sum(w[i, j] * a[i] * c[(i - j) % N] for i in range(N)) for j in range(N)])
ref = np.real(np.fft.ifft(np.fft.fft(a) * np.conj(np.fft.fft(c))))  # circular correlation
print("uniform weights -> circular cross-correlation:", np.allclose(Ib, ref))
# the matrix seen from a to b is circulant, set by only N gate voltages
M = np.array([[c[(i - j) % N] for i in range(N)] for j in range(N)])
print("a->b matrix is circulant:", all(np.allclose(np.roll(M[0], r), M[r]) for r in range(N)))

# non-ideal: square-law triode FET, I = beta*((Vg-Vt)*Vds - Vds^2/2)
def triode(vg, vds, beta=1.0, vt=0.0): return beta * ((vg - vt) * vds - vds**2 / 2)
for scale in (0.5, 0.1, 0.02):
    aa = scale * a; cc = 1.0 + 0.3 * c / np.abs(c).max()   # gate biased around 1 V overdrive
    I = np.array([sum(triode(cc[(i - j) % N], aa[i]) for i in range(N)) for j in range(N)])
    ideal = np.array([sum(cc[(i - j) % N] * aa[i] for i in range(N)) for j in range(N)])
    print(f"triode FET, |Vds|~{scale:4.2f} V: rel. error vs ideal product = "
          f"{np.linalg.norm(I - ideal) / np.linalg.norm(ideal):.3f}")

# the Vds^2/2 error is the same on every output line (sum_i a_i^2/2) and odd-symmetric drive removes it
aa = 0.5 * a; cc = 1.0 + 0.3 * c / np.abs(c).max()
col = lambda v: np.array([sum(triode(cc[(i - j) % N], v[i]) for i in range(N)) for j in range(N)])
ideal = np.array([sum(cc[(i - j) % N] * aa[i] for i in range(N)) for j in range(N)])
err = col(aa) - ideal
print("single-ended error identical on all outputs:", np.allclose(err, err[0]))
print("differential drive (+a / -a) recovers exact product:", np.allclose((col(aa) - col(-aa)) / 2, ideal))

# ---- direct reading of the sketch: drive a, sense b and c at virtual ground,
# one symmetric star (Y) of conductance g per node ----
g = rng.uniform(0.1, 1, (N, N)); V = rng.normal(size=N)
Ib = np.zeros(N); Ic = np.zeros(N)
for i in range(N):
    for j in range(N):
        vstar = V[i] / 3                      # star node: g to a_i, g to b_j (0 V), g to c_k (0 V)
        Ib[j] += g[i, j] * vstar; Ic[(i - j) % N] += g[i, j] * vstar
print("I_b = column sums  :", np.allclose(Ib, (g * V[:, None]).sum(0) / 3))
print("I_c = diagonal sums:", np.allclose(Ic, [sum(g[i, (i - k) % N] * V[i] for i in range(N)) / 3 for k in range(N)]))
