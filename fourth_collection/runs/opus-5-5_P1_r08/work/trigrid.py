import numpy as np
rng = np.random.default_rng(0)
N = 5
# Geometry read from the sketch: a_i (red, down-right), b_j (yellow, horizontal), c_k (green, up-right)
# Three lines are concurrent iff k = i - j + 2  -> 19 triple points (the shaded hexagon)
triple = [(i,j,i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
print("triple points:", len(triple))

# ---------- 1. Passive model: star junction (floating centre node) at each triple point ----------
# terminals: a0..a4, b0..b4, c0..c4 (indices 0..14); centres 15..33
A = lambda i: i; B = lambda j: N+j; C = lambda k: 2*N+k
nT, nC = 3*N, len(triple)
L = np.zeros((nT+nC, nT+nC))
def edge(p,q,g):
    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
star = {}
for n,(i,j,k) in enumerate(triple):
    g = rng.uniform(0.1,1.0,3); star[(i,j,k)] = g
    for t,gg in zip((A(i),B(j),C(k)), g): edge(t, nT+n, gg)
# eliminate floating centres (Schur complement) -> terminal response I = K V
K = L[:nT,:nT] - L[:nT,nT:] @ np.linalg.solve(L[nT:,nT:], L[nT:,:nT])
print("K symmetric:", np.allclose(K,K.T), "| rows sum to 0:", np.allclose(K.sum(1),0))
# Y-Delta check: effective a_i-b_j conductance = ga*gb/(ga+gb+gc)
i,j,k = triple[7]; ga,gb,gc = star[(i,j,k)]
print("Y-Delta: -K[a,b] =", -K[A(i),B(j)], " predicted =", ga*gb/(ga+gb+gc))
# Linearity: response to (Va + Vc) equals sum of responses -> no product term possible
Va = np.r_[rng.uniform(0,1,N), np.zeros(2*N)]; Vc = np.r_[np.zeros(2*N), rng.uniform(0,1,N)]
print("superposition holds:", np.allclose(K@(Va+Vc), K@Va + K@Vc))

# ---------- 2. Float the b-layer: passive 'matrix product' via Schur complement ----------
a, b, c = slice(0,N), slice(N,2*N), slice(2*N,3*N)
ac = np.r_[0:N, 2*N:3*N]
Keff = K[np.ix_(ac,ac)] - K[np.ix_(ac,range(N,2*N))] @ np.linalg.solve(K[b,b], K[np.ix_(range(N,2*N),ac)])
Gab, Gbc, Gac = -K[a,b], -K[b,c], -K[a,c]
pred = Gac + Gab @ np.linalg.solve(K[b,b], Gbc)
print("floating b: a->c coupling = G_ac + G_ab D_b^-1 G_bc :", np.allclose(-Keff[:N,N:], pred))

# ---------- 3. Gated (3-terminal) junction: c_k gates the a_i -> b_j channel ----------
# I_bj = sum_i w_ij * x_i * y_k,  k = i-j+2, b held at virtual ground
x, y = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N)
for (i,j,k) in triple: Ib[j] += 1.0 * x[i] * y[k]
full = np.correlate(y, x, mode='full')          # lags -4..4
print("gated tri-grid output :", np.round(Ib[::-1],4))
print("cross-corr lags -2..+2:", np.round(full[2:7],4))
