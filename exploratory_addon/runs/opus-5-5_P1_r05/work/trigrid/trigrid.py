import numpy as np
rng = np.random.default_rng(0)
N = 5                      # lines per family (a, b, c), as in the sketch
# Nodes = triple crossings. From the sketch: c-line index k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("number of triple-crossing nodes:", len(nodes))   # 19 -> the shaded hexagon

# ---------- Model A: passive, 3 memristors per node (a-b, b-c, c-a "delta") ----------
gab, gbc, gca = (rng.uniform(0.1, 1, len(nodes)) for _ in range(3))
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    Gab[i, j] = gab[n]; Gbc[j, k] = gbc[n]; Gac[i, k] = gca[n]
print("\nsparsity of G_ab (1 = device present):\n", (Gab > 0).astype(int))

# Full 15x15 terminal conductance (Laplacian) matrix: I = L V
G = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(G.sum(1)) - G
# Read b at virtual ground, drive a and c: I_b = -(Gab^T Va + Gbc Vc)  -> plain linear MVM
Va, Vc = rng.normal(size=N), rng.normal(size=N)
I = L @ np.concatenate([Va, np.zeros(N), Vc])
print("\nModel A, b grounded: I_b == -(Gab^T Va + Gbc Vc)?",
      np.allclose(I[N:2*N], -(Gab.T @ Va + Gbc @ Vc)))

# ---------- Model A with c-lines FLOATING (no connection, just wires) ----------
# Solve KCL with c as internal nodes -> Kron reduction / Schur complement
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Lred = L[:2*N, :2*N] - L[:2*N, c] @ np.linalg.solve(L[c, c], L[c, :2*N])
Ib = Lred @ np.concatenate([Va, np.zeros(N)])
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
pred = -(Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T) @ Va
print("c floating: effective a->b map == Gab + Gac Dc^-1 Gcb ?", np.allclose(Ib[N:], pred))
Vc_float = np.linalg.solve(Dc, Gac.T @ Va)       # b grounded
print("floating c voltages = conductance-weighted AVERAGES of a voltages (ratiometric)")

# ---------- Model B: gated 3-terminal device (memtransistor in triode) ----------
# a = drain, b = source (virtual ground), c = gate:  I ~ w * (Vc - VT) * Va  (bilinear)
w = np.ones(len(nodes))
def gated(Va, Vc, w, VT=0.0):
    Ib = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ib[j] += w[n] * (Vc[k] - VT) * Va[i]
    return Ib
x, y = rng.normal(size=N), rng.normal(size=N)
Ib = gated(x, y, w)
corr = np.correlate(x, y, mode='full')[N - 1 - 2 + 2: N - 1 - 2 + 2 + N]  # 'same'-mode lags
# I_b[j] = sum_i x_i y_{i-j+2}  -> lag (j-2)
ref = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
same = np.correlate(x, y, mode='same')[::-1]
print("\nModel B, all w=1: I_b == cross-correlation of (Va, Vc), 'same' mode?",
      np.allclose(Ib, ref), np.allclose(Ib, same))
print("bilinear? doubling Va and Vc quadruples I_b:", np.allclose(gated(2*x, 2*y, w), 4*Ib))

# Device count: tri-grid vs square crossbar with the same number of wires
for M in [5, 33, 129]:
    nodes_M = (3*M*M + 1)//4
    print(f"M={M} lines/family: {nodes_M} nodes, {3*nodes_M} pairwise devices; "
          f"square crossbar with {3*M} wires: {(3*M//2)*(3*M - 3*M//2)} devices")
