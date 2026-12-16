import numpy as np
rng = np.random.default_rng(1)
N = 5                                   # 5 lines per family, like the sketch
# Triple points: (a,b) with c = a - b + 2 inside 0..4  -> the hexagon
nodes = [(a,b,a-b+2) for a in range(N) for b in range(N) if 0 <= a-b+2 < N]
print("triple points in hexagon:", len(nodes))

# --- Each triple point holds a 'delta' of 3 memristors: a-b, b-c, c-a
G = {n: rng.uniform(0.1,1.0,3) for n in nodes}       # (g_ab, g_bc, g_ca)
GAB = np.zeros((N,N)); GBC = np.zeros((N,N)); GCA = np.zeros((N,N))
for (a,b,c),(gab,gbc,gca) in G.items():
    GAB[a,b]+=gab; GBC[b,c]+=gbc; GCA[c,a]+=gca
print("support of G_AB (banded!):\n", (GAB>0).astype(int))

# Full nodal analysis: 15 line-nodes, A clamped to x, B at virtual ground, C FLOATING
idx = lambda fam,i: {'a':0,'b':N,'c':2*N}[fam]+i
L = np.zeros((3*N,3*N))
def add(i,j,g):
    L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for (a,b,c),(gab,gbc,gca) in G.items():
    add(idx('a',a),idx('b',b),gab); add(idx('b',b),idx('c',c),gbc); add(idx('c',c),idx('a',a),gca)
x = rng.uniform(-1,1,N)
V = np.zeros(3*N); V[:N]=x                             # A=x, B=0
C = slice(2*N,3*N)
V[C] = np.linalg.solve(L[C,C], -L[C,:2*N]@V[:2*N])     # KCL at floating C lines
I_B = -(L[N:2*N,:]@V)                                  # current flowing out into B's virtual grounds
D = GBC.sum(0)+GCA.sum(1)                              # total conductance on each c-line
pred = GAB.T@x + GBC@np.diag(1/D)@GCA@x
print("\nfloating-C readout  :", I_B.round(5))
print("G_AB^T x + G_BC D^-1 G_CA x:", pred.round(5))
print("match:", np.allclose(I_B,pred))

# --- Multiplicative (memtransistor-style) node: I = W * V_gate(c) * V_drain(a) -> line b
xa = rng.uniform(0,1,N); zc = rng.uniform(0,1,N)
y = np.zeros(N)
for (a,b,c) in nodes: y[b] += 1.0*zc[c]*xa[a]           # all weights W=1
lags = [sum(xa[a]*zc[a-b+2] for a in range(N) if 0<=a-b+2<N) for b in range(N)]
print("\nmultiplicative tri-grid output:", y.round(4))
print("cross-correlation x*z (lags -2..2):", np.array(lags).round(4))
print("np.correlate check:", np.correlate(zc,xa,'full')[2:7][::-1].round(4))
