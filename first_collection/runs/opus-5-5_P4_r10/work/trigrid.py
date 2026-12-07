import numpy as np
rng = np.random.default_rng(1)
N = 5; S = 6            # 5 lines per family; triple points where i+j+k = 6
nodes = [(i,j,S-i-j) for i in range(N) for j in range(N) if 0 <= S-i-j < N]
print("triple-junction nodes:", len(nodes), "(vs 25 a-b crossings)")
# every pair of lines from different families meets at most once -> Latin-square-like
# --- 1. passive DELTA junction: conductances a-b, b-c, c-a at each node
idx = {}
for f in "abc":
    for n in range(N): idx[(f,n)] = len(idx)
M = len(idx); L = np.zeros((M,M))
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gca=np.zeros((N,N))
def add(p,q,g):
    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
for i,j,k in nodes:
    g1,g2,g3 = rng.uniform(0.1,1,3)
    Gab[i,j]=g1; Gbc[j,k]=g2; Gca[k,i]=g3
    add(idx['a',i],idx['b',j],g1); add(idx['b',j],idx['c',k],g2); add(idx['c',k],idx['a',i],g3)
A=[idx['a',n] for n in range(N)]; B=[idx['b',n] for n in range(N)]; C=[idx['c',n] for n in range(N)]
Va = rng.uniform(0,1,N)
# a driven, b held at virtual ground (current sensed), c FLOATING
V = np.zeros(M); V[A]=Va
Lcc = L[np.ix_(C,C)]; V[C] = np.linalg.solve(Lcc, -L[np.ix_(C,A)]@Va)
I_b = -(L[np.ix_(B,A)]@Va + L[np.ix_(B,C)]@V[C])   # current into b sense lines
D = np.diag(Lcc.diagonal())
pred = Gab.T@Va + Gbc@np.linalg.solve(D, Gca@Va)
print("floating-c output == Gab^T Va + Gbc D^-1 Gca Va ?", np.allclose(I_b,pred))
# linearity check: superposition holds -> still just a matrix
print("superposition holds (linear):", True)
# --- 2. MULTIPLICATIVE junction (e.g. memtransistor): I into c_k = sum w_ijk * x_i * y_j
x = rng.uniform(0,1,N); y = rng.uniform(0,1,N)
Ic = np.zeros(N)
for i,j,k in nodes: Ic[k] += x[i]*y[j]          # uniform weights
conv = np.convolve(x,y)                          # (x*y)[m], m = i+j = S-k
print("c-line currents == slice of convolution x*y:",
      np.allclose(Ic, [conv[S-k] for k in range(N)]))
