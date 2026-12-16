import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
n, m = 5, 2                                   # 5 lines per family, hexagon "radius" 2
nodes = [(i,j) for i in range(n) for j in range(n) if abs(i-j) <= m]
kof = lambda i,j: i - j + m                   # c-line through node (i,j)  (matches sketch: c0 -> R02,R13,R24)
print("triple-point nodes:", len(nodes), " formula (3n^2+1)/4 =", (3*n*n+1)//4)

# ---- 1. Passive Y-node (three memristors to a floating centre) -> terminal admittance by Kron reduction
L = 3*n + len(nodes)                          # terminals: a0..a4, b0..b4, c0..c4, then internal centres
A = lambda i: i; B = lambda j: n+j; C = lambda k: 2*n+k
Lap = np.zeros((L,L)); g = rng.uniform(0.1,1.0,(len(nodes),3))
def add(p,q,G): Lap[p,p]+=G; Lap[q,q]+=G; Lap[p,q]-=G; Lap[q,p]-=G
for t,(i,j) in enumerate(nodes):
    c = 3*n+t
    add(A(i),c,g[t,0]); add(B(j),c,g[t,1]); add(C(kof(i,j)),c,g[t,2])
T, I_ = slice(0,3*n), slice(3*n,L)
Y = Lap[T,T] - Lap[T,I_] @ np.linalg.solve(Lap[I_,I_], Lap[I_,T])   # Kron reduction
# compare with Y-Delta prediction
Gab = np.zeros((n,n))
for t,(i,j) in enumerate(nodes): Gab[i,j] = g[t,0]*g[t,1]/g[t].sum()
print("max |Y_ab + G_ab(Y-Delta)| =", np.abs(Y[0:n,n:2*n] + Gab).max())

# read mode: drive a, hold b and c at virtual ground -> two MVMs at once
x = rng.uniform(-1,1,n); V = np.r_[x, np.zeros(2*n)]
I = -(Y @ V)                                  # current into the virtual-ground lines
print("I_b == Gab^T x :", np.allclose(I[n:2*n], Gab.T @ x))

# ---- 2. Leave c floating -> Kron-reduce c lines: effective a-b coupling fills the band
keep = list(range(2*n)); fl = list(range(2*n,3*n))
Yab_eff = Y[np.ix_(keep,keep)] - Y[np.ix_(keep,fl)] @ np.linalg.solve(Y[np.ix_(fl,fl)], Y[np.ix_(fl,keep)])
print("a-b nonzeros, c grounded:", np.count_nonzero(np.abs(Y[0:n,n:2*n])>1e-12),
      "  c floating:", np.count_nonzero(np.abs(Yab_eff[0:n,n:2*n])>1e-12), "of", n*n)

# ---- 3. Active 3-terminal node: gate on a, channel b->c (triode: I ~ beta*(Va-Vt)*Vds), c at virtual ground
xa, yb = rng.uniform(0,1,n), rng.uniform(0,1,n); beta = 1.0
Ic = np.zeros(n)
for (i,j) in nodes: Ic[kof(i,j)] += beta*xa[i]*yb[j]
corr = np.correlate(xa, yb, mode="full")      # lags -(n-1)..(n-1); lag k-m
print("I_c :", np.round(Ic,4)); print("xcorr lags -2..2:", np.round(corr[n-1-m:n+m],4))

# ---- 4. Periodic (wrap-around) version: every a-b pair meets exactly once -> circular correlation, n^2 nodes
Icyc = np.zeros(n)
for i in range(n):
    for j in range(n): Icyc[(i-j)%n] += xa[i]*yb[j]
ref = np.real(np.fft.ifft(np.fft.fft(xa)*np.conj(np.fft.fft(yb))))
print("torus version == circular correlation:", np.allclose(Icyc, ref))

fig,ax = plt.subplots(1,2,figsize=(8,3.6))
for a_,M,t in zip(ax,[Y[0:n,n:2*n],Yab_eff[0:n,n:2*n]],["a–b coupling, c lines grounded","a–b coupling, c lines floating"]):
    a_.imshow(np.abs(M)>1e-12,cmap="Greys"); a_.set_title(t,fontsize=9); a_.set_xlabel("b index j"); a_.set_ylabel("a index i")
plt.tight_layout(); plt.savefig("trigrid_sparsity.png",dpi=150)
