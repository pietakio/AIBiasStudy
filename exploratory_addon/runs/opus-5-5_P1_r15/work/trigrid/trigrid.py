import numpy as np
np.random.seed(0)
N=5
# Vertex R_ij = a_i ∩ b_j; from the sketch, the c-line through it is k = i - j + 2
V=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("vertices in hexagon:",len(V))

# ---- 1. PASSIVE LINEAR: star (Y) of 3 conductances at each vertex ----
L=lambda f,n:{'a':0,'b':N,'c':2*N}[f]+n
G=np.zeros((3*N,3*N))
g={v:np.random.uniform(0.1,1,3) for v in V}
for v,(ga,gb,gc) in g.items():
    t=[L('a',v[0]),L('b',v[1]),L('c',v[2])]; gs=np.array([ga,gb,gc]); S=gs.sum()
    for p in range(3):
        for q in range(3):
            G[t[p],t[q]]+= (gs[p]*S if p==q else 0)/S - gs[p]*gs[q]/S  # eliminate internal node
print("symmetric:",np.allclose(G,G.T)," rows sum to 0:",np.allclose(G.sum(1),0))
# Is it exactly a Delta (pairwise) network? off-diagonals = -ga*gb/S etc.
D=np.zeros_like(G)
for v,(ga,gb,gc) in g.items():
    S=ga+gb+gc; a,b,c=L('a',v[0]),L('b',v[1]),L('c',v[2])
    for (p,q,w) in [(a,b,ga*gb/S),(b,c,gb*gc/S),(a,c,ga*gc/S)]:
        D[p,q]-=w;D[q,p]-=w;D[p,p]+=w;D[q,q]+=w
print("Y-network == sum of three pairwise crossbars (Delta):",np.allclose(G,D))
AB=G[:N,N:2*N]; print("A-B coupling pattern (banded |i-j|<=2):\n",(np.abs(AB)>1e-12).astype(int))
# Float the c-lines (zero current) -> Schur complement / Kron reduction
idx=np.arange(2*N); cidx=np.arange(2*N,3*N)
Geff=G[np.ix_(idx,idx)]-G[np.ix_(idx,cidx)]@np.linalg.solve(G[np.ix_(cidx,cidx)],G[np.ix_(cidx,idx)])
print("A-B coupling with c floating (fill-in):\n",(np.abs(Geff[:N,N:])>1e-12).astype(int))

# ---- 2. MULTIPLICATIVE vertex: I = G_ij * x_i * y_j (e.g. 1T1R, or pulse-width x amplitude) ----
x=np.random.randn(N); y=np.random.randn(N); W=np.ones((N,N))
z=np.zeros(N)
for i,j,k in V: z[k]+=W[i,j]*x[i]*y[j]
full=np.correlate(x,y,'full')          # lags -(N-1)..(N-1)
print("c-readout   :",np.round(z,4))
print("xcorr lags -2..2:",np.round(full[N-1-2:N-1+3],4))
# other readout directions (the 'triality')
zz=np.random.randn(N)
ya=np.zeros(N); xb=np.zeros(N)
for i,j,k in V: ya[i]+=x[0]*0+y[j]*zz[k]; xb[j]+=x[i]*zz[k]
print("a-readout = sum_j y_j z_{i-j+2}  (convolution-type):",np.round(ya,3))
print("b-readout = sum_i x_i z_{i-j+2}  (correlation-type):",np.round(xb,3))
