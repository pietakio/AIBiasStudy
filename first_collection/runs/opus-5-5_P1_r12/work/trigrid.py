import numpy as np
rng = np.random.default_rng(0)
N = 5; c0 = (N-1)//2
# triple junctions: a_i, b_j, c_k meet where k = i - j + c0 (read off the drawing: R02-R13-R24 share one green line)
J = [(i, j, i-j+c0) for i in range(N) for j in range(N) if 0 <= i-j+c0 < N]
print("lines per family:", N, " a-b crossings:", N*N, " triple junctions:", len(J))
print("missing (a,b) pairs:", [(i,j) for i in range(N) for j in range(N) if not 0<=i-j+c0<N])

# ---- 1) passive star junction: node connected to a_i,b_j,c_k by conductances ga,gb,gc
T = 3*N  # terminals: a0..a4, b0..b4, c0..c4
idx = lambda fam, n: {'a':0,'b':N,'c':2*N}[fam] + n
L = np.zeros((T, T))
for (i,j,k) in J:
    g = rng.uniform(0.1, 1.0, 3); t = [idx('a',i), idx('b',j), idx('c',k)]
    # Kron reduction of the internal star node -> delta g_p g_q / sum(g)
    for p in range(3):
        for q in range(3):
            if p != q:
                L[t[p], t[q]] -= g[p]*g[q]/g.sum(); L[t[p], t[p]] += g[p]*g[q]/g.sum()
print("\nPassive network: I = L V with L symmetric?", np.allclose(L, L.T),
      " row sums zero?", np.allclose(L.sum(1), 0))
print("=> still just a linear map on the 15 terminals (a weighted graph Laplacian).")

# ---- 2) multiplicative junction (c-line gates the a->b conductance, e.g. memtransistor)
W = rng.uniform(0.1, 1.0, (N, N))
x = rng.normal(size=N); z = rng.normal(size=N)
y = np.zeros(N)
for (i,j,k) in J: y[j] += W[i,j]*x[i]*z[k]       # current collected on b_j (held at virtual ground)
print("\nGated junction, b-line currents y_j = sum_i W_ij x_i z_(i-j+2):", np.round(y,3))
y1 = np.zeros(N)
for (i,j,k) in J: y1[j] += x[i]*z[k]
ref = [sum(x[i]*z[i-j+c0] for i in range(N) if 0<=i-j+c0<N) for j in range(N)]
print("With W = 1 this is a cross-correlation of x and z:", np.allclose(y1, ref), np.round(y1,3))
full = np.correlate(x, z, mode='full')   # length 2N-1; tri-grid keeps the central N lags
print("np.correlate central lags match:", np.allclose(sorted(np.round(y1,8)), sorted(np.round(full[c0:c0+N],8))))
