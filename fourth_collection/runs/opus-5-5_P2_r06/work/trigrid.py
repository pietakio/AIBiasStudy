"""Tri-grid (three line families on a triangular lattice) analysis.
Index convention read from the sketch: a_i (red), b_j (yellow, horizontal), c_k (green),
triple points satisfy k = i - j + 2 (checked against R00->c2, R02->c0, R20->c4)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; OFF = (N - 1) // 2

# ---------- 1. Geometry ----------
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple nodes: {len(nodes)} (formula (3N^2+1)/4 = {(3*N*N+1)//4}); a-b crossings outside hexagon: {N*N-len(nodes)}")
for fam in [(0, 1), (1, 2), (0, 2)]:
    pairs = [(n[fam[0]], n[fam[1]]) for n in nodes]
    assert len(pairs) == len(set(pairs))
print("any two lines from different families share at most one node: OK")

# ---------- 2. Linear passive case: Y (star) node, floating centre ----------
# Terminals: a0..a4, b0..b4, c0..c4 (15).  Internal: one centre per node.
T = 3 * N; M = len(nodes)
g = rng.uniform(1e-6, 1e-4, size=(M, 3))           # arm conductances (S)
L = np.zeros((T + M, T + M))
for m, (i, j, k) in enumerate(nodes):
    for arm, t in enumerate([i, N + j, 2 * N + k]):
        c = T + m; G = g[m, arm]
        L[t, t] += G; L[c, c] += G; L[t, c] -= G; L[c, t] -= G
# Kron-reduce internal centres -> terminal Laplacian
Ltt, Ltc, Lcc = L[:T, :T], L[:T, T:], L[T:, T:]
Lred = Ltt - Ltc @ np.linalg.solve(Lcc, Ltc.T)
# Equivalent delta: G_xy = g_x g_y / (g_a+g_b+g_c)
Ld = np.zeros((T, T))
for m, (i, j, k) in enumerate(nodes):
    ts = [i, N + j, 2 * N + k]; s = g[m].sum()
    for p in range(3):
        for q in range(p + 1, 3):
            G = g[m, p] * g[m, q] / s
            Ld[ts[p], ts[p]] += G; Ld[ts[q], ts[q]] += G
            Ld[ts[p], ts[q]] -= G; Ld[ts[q], ts[p]] -= G
print("Y-network terminal Laplacian == sum of 3 bipartite crossbars (Delta):",
      np.allclose(Lred, Ld, rtol=1e-10, atol=1e-18))
# Rank of the tied-weight structure: drive a, read b and c with all lines at virtual ground
G_AB = -Lred[:N, N:2*N]; G_AC = -Lred[:N, 2*N:]
print("G_AB band pattern:\n", (G_AB > 0).astype(int))
print("G_AC band pattern:\n", (G_AC > 0).astype(int))

# ---------- 3. Three-terminal (gated) node: channel a<->b, gate on c ----------
# Triode MOSFET-like channel: I = beta*w*[(Vg-Vt)Vds - Vds^2/2], output line at virtual ground.
beta, Vt = 1e-4, 0.3
def gated_array(x_drain, y_gate, w, out="a"):
    """x_drain: voltages on the non-output channel family; y_gate: c-line voltages."""
    I = np.zeros(N)
    for m, (i, j, k) in enumerate(nodes):
        if out == "a":   # a at 0 V (TIA), drain voltage on b_j
            vds = x_drain[j]; I[i] += beta * w[m] * ((y_gate[k] - Vt) * vds - vds**2 / 2)
        else:            # b at 0 V, drain voltage on a_i
            vds = x_drain[i]; I[j] += beta * w[m] * ((y_gate[k] - Vt) * vds - vds**2 / 2)
    return I
x = rng.uniform(0, 1, N); y = rng.uniform(0, 1, N)
dv, gscale = 0.02, 1.0                                  # small Vds; gate overdrive in [0,1] V
w = np.ones(M)
Ia = gated_array(dv * x, Vt + gscale * y, w, "a") / (beta * dv * gscale)
Ib = gated_array(dv * x, Vt + gscale * y, w, "b") / (beta * dv * gscale)
conv_same = np.convolve(x, y)[OFF:OFF + N]               # i = j + k - 2
corr = np.array([sum(x[i] * y[i - j + OFF] for i in range(N) if 0 <= i - j + OFF < N) for j in range(N)])
print("\nread a-lines  :", np.round(Ia, 4)); print("conv(x,y) same:", np.round(conv_same, 4))
print("read b-lines  :", np.round(Ib, 4)); print("xcorr(x,y)    :", np.round(corr, 4))
print("rel. error from Vds^2 term: conv %.2e, corr %.2e" % (
      np.abs(Ia - conv_same).max() / conv_same.max(), np.abs(Ib - corr).max() / corr.max()))
# Full (non-truncated) convolution needs a rhombic (a x c complete) region, not a hexagon:
print("full conv length for N=5 inputs:", 2 * N - 1, "outputs; hexagon gives the central", N)
