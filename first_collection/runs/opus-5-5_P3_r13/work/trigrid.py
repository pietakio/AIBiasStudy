import numpy as np
rng = np.random.default_rng(1)
N = 5
# Geometry from the sketch: a-lines (red, down-right), b-lines (yellow, horizontal), c-lines (green, up-right)
# Reading off the drawing: R00->c2, R10->c3, R20->c4, R01->c1, R02->c0  => k = i - j + 2
trip = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(trip))

# ---- 1. Passive model: Y (star) of 3 memristors at each triple point ----
lines = {('a', i): i for i in range(N)} | {('b', j): N + j for j in range(N)} | {('c', k): 2*N + k for k in range(N)}
nT = 3*N; nodes = nT + len(trip)
G = np.zeros((nodes, nodes))
def add(p, q, g):
    G[p,p]+=g; G[q,q]+=g; G[p,q]-=g; G[q,p]-=g
for s,(i,j,k) in enumerate(trip):
    ctr = nT + s
    for fam, idx in (('a',i),('b',j),('c',k)):
        add(lines[(fam,idx)], ctr, rng.uniform(0.1, 1))
# Kron-reduce the hidden centre nodes -> 15x15 terminal matrix
T, H = slice(0,nT), slice(nT,nodes)
K = G[T,T] - G[T,H] @ np.linalg.solve(G[H,H], G[H,T])
print("terminal matrix symmetric:", np.allclose(K, K.T), "| row sums zero:", np.allclose(K.sum(1), 0))
Kca = K[2*N:, :N]
print("a->c transfer sparsity (|i-k|<=2 band):\n", (np.abs(Kca) > 1e-12).astype(int))

# ---- 2. Floating middle layer: drive a, float b, ground c ----
Va = rng.uniform(-1, 1, N)
A = slice(0,N); B = slice(N,2*N); C = slice(2*N,3*N)
Vb = np.linalg.solve(K[B,B], -K[B,A] @ Va)            # b lines settle (KCL: no net current)
Ic = K[C,A] @ Va + K[C,B] @ Vb
pred = (K[C,A] - K[C,B] @ np.linalg.solve(K[B,B], K[B,A])) @ Va
print("floating-b output = Schur complement formula:", np.allclose(Ic, pred))

# ---- 3. Multiplicative 3-terminal device (memtransistor-style: I = w * x_gate * y_drain) ----
x = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)
W = np.ones((N, N))
Ic_mult = np.zeros(N)
for i, j, k in trip:
    Ic_mult[k] += W[i,j] * x[i] * y[j]
full = np.correlate(x, y, mode='full')       # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
print("c-line currents  :", np.round(Ic_mult, 4))
print("xcorr lags -2..2 :", np.round(full[(lags>=-2)&(lags<=2)], 4))
