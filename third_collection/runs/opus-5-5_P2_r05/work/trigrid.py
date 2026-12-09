"""Tri-grid analysis for the sketch: 5 a-lines, 5 b-lines, 5 c-lines.
Index relation read from the sketch: node (i,j) lies on c-line k = i - j + 2;
nodes exist only where 0<=k<=4, i.e. |i-j|<=2 -> 19-node hexagon."""
import numpy as np
rng = np.random.default_rng(0)
n = 5
nodes = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("number of triple nodes:", len(nodes))

# ---------- 1. Passive case: star (Y) of three memristors per node ----------
# Exact nodal analysis with internal star centers, vs. Y->Delta pairwise model.
ga, gb, gc = (rng.uniform(1e-6, 1e-4, len(nodes)) for _ in range(3))
Va, Vb, Vc = (rng.uniform(-0.2, 0.2, n) for _ in range(3))
I_exact = {f: np.zeros(n) for f in "abc"}   # current from each driven line into the array
for m, (i, j, k) in enumerate(nodes):
    Vn = (ga[m]*Va[i] + gb[m]*Vb[j] + gc[m]*Vc[k]) / (ga[m] + gb[m] + gc[m])
    I_exact["a"][i] += ga[m]*(Va[i]-Vn); I_exact["b"][j] += gb[m]*(Vb[j]-Vn); I_exact["c"][k] += gc[m]*(Vc[k]-Vn)
S = ga + gb + gc
Gab, Gbc, Gca = ga*gb/S, gb*gc/S, gc*ga/S        # Y->Delta
I_delta = {f: np.zeros(n) for f in "abc"}
for m, (i, j, k) in enumerate(nodes):
    I_delta["a"][i] += Gab[m]*(Va[i]-Vb[j]) + Gca[m]*(Va[i]-Vc[k])
    I_delta["b"][j] += Gab[m]*(Vb[j]-Va[i]) + Gbc[m]*(Vb[j]-Vc[k])
    I_delta["c"][k] += Gbc[m]*(Vc[k]-Vb[j]) + Gca[m]*(Vc[k]-Va[i])
print("star vs pairwise-delta max error:", max(np.abs(I_exact[f]-I_delta[f]).max() for f in "abc"))

# Pairwise matrices: a-b is a 5x5 matrix with 6 structural zeros (band |i-j|<=2)
Mab = np.zeros((n, n)); Mac = np.zeros((n, n))
for m, (i, j, k) in enumerate(nodes):
    Mab[i, j] = Gab[m]; Mac[i, k] = Gca[m]
print("a-b support:\n", (Mab > 0).astype(int)); print("a-c support:\n", (Mac > 0).astype(int))

# ---------- 2. Floating c-layer: effective a->b map is a Schur complement ----------
# Drive a, hold b at virtual ground, leave c floating.
N = 3*n; G = np.zeros((N, N))
def add(p, q, g):
    G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
A, B, C = range(0, n), range(n, 2*n), range(2*n, 3*n)
for m, (i, j, k) in enumerate(nodes):
    add(A[i], B[j], Gab[m]); add(B[j], C[k], Gbc[m]); add(C[k], A[i], Gca[m])
Cidx = list(C); D = list(A)+list(B)
Gs = G[np.ix_(D, D)] - G[np.ix_(D, Cidx)] @ np.linalg.solve(G[np.ix_(Cidx, Cidx)], G[np.ix_(Cidx, D)])
Geff_ab = -Gs[:n, n:]
print("effective a-b support with floating c (fills the band corners):\n", (np.abs(Geff_ab) > 1e-15).astype(int))

# ---------- 3. Active case: gated multiplicative node (triode-region memtransistor) ----------
# Channel between b_j and a_i, gate on c_k:  I = w_ij * (Vc_k - VT) * (Vb_j - Va_i)
# a-lines held at virtual ground -> output on a-lines.
w = rng.uniform(0.5, 1.5, len(nodes))
x = rng.uniform(-0.1, 0.1, n)      # small-signal drain input on b
u = rng.uniform(0.0, 0.5, n)       # gate overdrive (Vc - VT) on c
y = np.zeros(n)
for m, (i, j, k) in enumerate(nodes):
    y[i] += w[m] * u[k] * x[j]     # k = i - j + 2  ->  sum over j of x_j * u_{i-j+2}
# Compare with discrete convolution when all weights are equal
y_eq = np.zeros(n)
for (i, j, k) in nodes:
    y_eq[i] += u[k]*x[j]
conv = np.convolve(x, u)[2:2+n]    # (x*u)[i+2] = sum_j x_j u_{i+2-j}
print("uniform-weight output vs np.convolve (central 5 taps) max error:", np.abs(y_eq-conv).max())
