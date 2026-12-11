"""
Tri-grid crossbar sanity checks (ideal wires, DC).
Labelling follows the sketch: wire families a_i, b_j, c_k (i,j,k = 0..4);
a triple point exists where k = i - j + 2 lies in 0..4.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
S = (N - 1) // 2
nodes = [(i, j, i - j + S) for i in range(N) for j in range(N) if 0 <= i - j + S < N]
print(f"triple points: {len(nodes)}  (a-b crossings without a c wire: {N*N - len(nodes)})")

# ---------- Case 1: passive two-terminal elements, delta at every triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

def Y_delta(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # adjacency, order (a,b,c)
    return np.diag(A.sum(1)) - A                                         # Laplacian: I = Y V

Y = Y_delta(Gab, Gbc, Gac)
print("\nCase 1 (passive delta)")
print("  Y symmetric:", np.allclose(Y, Y.T), "| rows sum to zero:", np.allclose(Y.sum(1), 0))
print("  free conductances:", 3 * len(nodes), "on", 3 * N, "wires")

# mode A: drive a and b, hold c at virtual ground, read c
Va, Vb = rng.normal(size=N), rng.normal(size=N)
I = Y @ np.concatenate([Va, Vb, np.zeros(N)])
print("  mode A  I_c = -(Gac^T Va + Gbc^T Vb):", np.allclose(I[2*N:], -(Gac.T @ Va + Gbc.T @ Vb)))

# mode B: drive a, float b (zero net current), read c at virtual ground
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb_float = np.linalg.solve(Y[b, b], -Y[b, a] @ Va)
I = Y @ np.concatenate([Va, Vb_float, np.zeros(N)])
Db = np.diag(Y[b, b])
M_eff = Gac.T + Gbc.T @ np.diag(1 / Db) @ Gab.T
print("  mode B  I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(I[c], -M_eff @ Va))
print("          floating-b current residual:", np.abs(I[b]).max())

# star at each node is the same 3-port as a delta (3 parameters either way)
ga, gb, gc = rng.uniform(0.1, 1, 3)
s = ga + gb + gc
Ystar = np.diag([ga, gb, gc]) - np.outer([ga, gb, gc], [ga, gb, gc]) / s
Ydel = np.array([[0, ga*gb/s, ga*gc/s], [ga*gb/s, 0, gb*gc/s], [ga*gc/s, gb*gc/s, 0]])
Ydel = np.diag(Ydel.sum(1)) - Ydel
print("  star == delta (terminal behaviour):", np.allclose(Ystar, Ydel))

# ---------- Case 2: gated three-terminal element, square-law triode model ----------
# channel between a_i (drain) and b_j (source, virtual ground), gate on c_k
print("\nCase 2 (gated element: a=drain, b=source at virtual ground, c=gate)")
beta = np.zeros((N, N))
for i, j, k in nodes:
    beta[i, j] = rng.uniform(0.5, 1.5)          # stored weight (e.g. programmable transconductance)
Vt, VG0 = 0.5, 2.0

def I_b(xa, xc, beta):
    out = np.zeros(N)
    for i, j, k in nodes:
        vg, vd = VG0 + xc[k], xa[i]
        assert vg - Vt > max(vd, 0.0), "device left triode region"
        out[j] += beta[i, j] * ((vg - Vt) * vd - 0.5 * vd**2)
    return out

xa, xc = rng.uniform(-0.3, 0.3, N), rng.uniform(-0.3, 0.3, N)
single = I_b(xa, xc, beta)
diff = I_b(xa, xc, beta) - I_b(xa, -xc, beta)          # two-phase / differential gate drive
target = np.array([sum(2 * beta[i, j] * xa[i] * xc[i - j + S] for i in range(N) if 0 <= i - j + S < N)
                   for j in range(N)])
print("  differential read = sum_i 2 beta_ij a_i c_(i-j+2):", np.allclose(diff, target))
print("  single-ended read equals that bilinear form?      :", np.allclose(single, target / 2))

# uniform weights -> plain cross-correlation of the two input vectors
diff_u = I_b(xa, xc, np.where(beta > 0, 1.0, 0.0)) - I_b(xa, -xc, np.where(beta > 0, 1.0, 0.0))
corr = np.correlate(xc, xa, mode="full")               # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
pick = np.array([corr[np.where(lags == S - j)[0][0]] for j in range(N)])
print("  uniform weights: I_b[j] = 2 * xcorr(c,a)[lag = 2-j]:", np.allclose(diff_u, 2 * pick))
print("  I_b (uniform, differential):", np.round(diff_u, 5))
print("  2*xcorr(c,a), lags 2..-2   :", np.round(2 * pick, 5))

# bilinearity test: doubling either input doubles output; passive case cannot do this
print("  scales as a*c (x2 on each -> x4):",
      np.allclose(I_b(2*xa, 2*xc, beta) - I_b(2*xa, -2*xc, beta), 4 * diff))
