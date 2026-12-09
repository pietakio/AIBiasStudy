import numpy as np
rng=np.random.default_rng(0)
N=5; c0=2
# vertex (i,j) on a_i, b_j; c-line k=i-j+c0 (matches sketch: hexagon = |i-j|<=2)
V=[(i,j,i-j+c0) for i in range(N) for j in range(N) if 0<=i-j+c0<N]
print("triple junctions:",len(V))
# Delta junction: three pairwise conductances per vertex
g={v:rng.uniform(0.1,1,3) for v in V}   # (g_ab,g_bc,g_ca)
Gab=np.zeros((N,N));Gbc=np.zeros((N,N));Gca=np.zeros((N,N))
for (i,j,k),(x,y,z) in g.items(): Gab[i,j]+=x;Gbc[j,k]+=y;Gca[k,i]+=z
print("Gca sparsity pattern (band):\n",(Gca>0).astype(int))
# full Laplacian on 3N line-nodes
W=np.zeros((3*N,3*N))
W[:N,N:2*N]=Gab; W[N:2*N,2*N:]=Gbc; W[2*N:,:N]=Gca; W=W+W.T
L=np.diag(W.sum(1))-W
# Mode: drive a, hold b at 0 (virtual ground), float c
Va=rng.normal(size=N)
A=slice(0,N);B=slice(N,2*N);C=slice(2*N,3*N)
Vc=np.linalg.solve(L[C,C],-L[C,A]@Va)      # floating c settles
Ib=-(L[B,A]@Va+L[B,C]@Vc)                  # current sunk into b grounds
Dc=np.diag(Gca.sum(1)+Gbc.sum(0))
Meff=Gab.T+Gbc@np.linalg.inv(Dc)@Gca      # predicted effective matrix
print("Schur-complement formula error:",np.abs(Ib-Meff@Va).max())
# Multiplicative (gated) junction: I_ij = w_ij * V_a,i * V_c,k(i,j), sensed on b_j
w=np.ones((N,N)); x=rng.normal(size=N); z=rng.normal(size=N)
y=np.zeros(N)
for i,j,k in V: y[j]+=w[i,j]*x[i]*z[k]
ref=np.array([sum(x[i]*z[i-j+c0] for i in range(N) if 0<=i-j+c0<N) for j in range(N)])
print("gated tri-grid output:",np.round(y,4))
print("cross-correlation ref:",np.round(ref,4))
