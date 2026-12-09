"""Tri-grid crossbar: three wire families a, b, c on a triangular lattice.
Checks (1) incidence structure, (2) linear (ohmic) behaviour, (3) gated (3-terminal) behaviour."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2          # from the drawing: c_k passes through (a_i, b_j) when k = i - j + 2

# ---------- 1. incidence structure ----------
sites = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"a-b crossings: {N*N},  triple points: {len(sites)},  formula (3N^2+1)/4 = {(3*N*N+1)//4}")
M = np.full((N, N), '.', dtype=object)
for i, j, k in sites: M[i, j] = str(k)
print("c-index at site (a_i, b_j)  ('.' = no c wire there):")
for i in range(N): print("   ", " ".join(M[i]))

# ---------- 2. ohmic Y-node: hidden node tied to a_i, b_j, c_k by three memristors ----------
S = len(sites)
g = rng.uniform(0.1, 1.0, (S, 3))                 # g_a, g_b, g_c per site
nT = 3 * N                                        # terminals: a0..a4, b0..b4, c0..c4
L = np.zeros((nT + S, nT + S))                    # full Laplacian incl. hidden nodes
for s, (i, j, k) in enumerate(sites):
    for t, gg in zip((i, N + j, 2 * N + k), g[s]):
        h = nT + s
        L[t, t] += gg; L[h, h] += gg; L[t, h] -= gg; L[h, t] -= gg
# eliminate hidden nodes -> terminal admittance matrix (Schur complement)
Y = L[:nT, :nT] - L[:nT, nT:] @ np.linalg.solve(L[nT:, nT:], L[nT:, :nT])
print("\nOhmic tri-grid: terminal law is I = Y V with Y 15x15")
print("  symmetric:", np.allclose(Y, Y.T), "| rows sum to 0:", np.allclose(Y.sum(1), 0))
blk = lambda p, q: Y[p*N:(p+1)*N, q*N:(q+1)*N]
print("  within-family coupling (aa off-diag) is zero:", np.allclose(blk(0,0) - np.diag(np.diag(blk(0,0))), 0))
for name, (p, q) in {"a-b": (0, 1), "b-c": (1, 2), "a-c": (0, 2)}.items():
    print(f"  block {name}: {np.count_nonzero(np.abs(blk(p,q)) > 1e-12)} of {N*N} entries nonzero")
# star-delta check on site 0
i, j, k = sites[0]; ga, gb, gc = g[0]
print("  star-delta: Y[a,b] == -ga*gb/(ga+gb+gc):", np.isclose(Y[i, N + j], -ga*gb/(ga+gb+gc)))
# superposition
V1, V2 = rng.normal(size=nT), rng.normal(size=nT)
print("  superposition holds:", np.allclose(Y @ (2*V1 + 3*V2), 2*Y@V1 + 3*Y@V2))

# floating middle family: drive a, ground c, leave b wires floating
Yaa, Yab, Yac = blk(0,0), blk(0,1), blk(0,2)
Ybb, Ybc = blk(1,1), blk(1,2)
W_eff = -(Yac.T - Ybc.T @ np.linalg.solve(Ybb, Yab.T))      # I_c = W_eff V_a  (current flowing into ground at c)
Va = rng.normal(size=N)
# brute force: solve for floating b voltages
Vb = np.linalg.solve(Ybb, -(Yab.T @ Va))
Ic = -(Yac.T @ Va + Ybc.T @ Vb)
print("\nFloating b family: I_c = (direct a-c  +  c-b * D^-1 * b-a) V_a :", np.allclose(Ic, W_eff @ Va))
P = np.linalg.solve(Ybb, -Yab.T)
print("  each floating b wire sits at a weighted average of a voltages; weights >= 0:", (P >= -1e-12).all(),
      "| row sums (<1, rest leaks to grounded c):", np.round(P.sum(1), 2))

# ---------- 3. gated node: a = gate, b = source, c = drain, I = w * Va * Vb ----------
def gated(w, x, y):
    I = np.zeros(N)
    for (i, j, k), ww in zip(sites, w): I[k] += ww * x[i] * y[j]
    return I
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = gated(np.ones(S), x, y)
full = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
print("\nGated tri-grid, uniform weights:")
print("  I_c           =", np.round(Ic, 4))
print("  xcorr lags ±2 =", np.round(full[N-1-off:N+off], 4))
print("  match:", np.allclose(Ic, full[N-1-off:N+off]))
print("  bilinear, not linear: I(2x,2y) = 4 I(x,y):", np.allclose(gated(np.ones(S), 2*x, 2*y), 4*Ic))
