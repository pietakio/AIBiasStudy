import numpy as np
N=5; c0=2
nodes=[(i,j,i-j+c0) for i in range(N) for j in range(N) if 0<=i-j+c0<N]
print("triple-intersection nodes:",len(nodes),"of",N*N,"a-b crossings")
print("missing:",[(i,j) for i in range(N) for j in range(N) if not 0<=i-j+c0<N])

# --- Linear passive version: each node = Y of 3 conductances to an internal node
rng=np.random.default_rng(0)
g=rng.uniform(0.1,1,(len(nodes),3))
def solve(Va,Vb,Vc):
    """All 15 lines voltage-driven; returns currents flowing INTO each line from the array."""
    Ia,Ib,Ic=np.zeros(N),np.zeros(N),np.zeros(N)
    for (i,j,k),(ga,gb,gc) in zip(nodes,g):
        vn=(ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        Ia[i]+=ga*(vn-Va[i]); Ib[j]+=gb*(vn-Vb[j]); Ic[k]+=gc*(vn-Vc[k])
    return np.concatenate([Ia,Ib,Ic])
# 15x15 response matrix
G=np.column_stack([solve(*np.split(e,3)) for e in np.eye(3*N)])
print("symmetric:",np.allclose(G,G.T)," rows sum to 0:",np.allclose(G.sum(1),0))
x,y=rng.normal(size=N),rng.normal(size=N)
z=np.zeros(N)
print("superposition holds (no x*y term):",
      np.allclose(solve(x,y,z),solve(x,0*y,z)+solve(0*x,y,z)))
A=G[2*N:,:N]; B=G[2*N:,N:2*N]
print("c<-a block sparsity (nonzero):\n",(np.abs(A)>0).astype(int))

# --- Multiplying-node version: node current into c_k = w_ij * x_i * y_j
w=np.ones((N,N))
zc=np.zeros(N)
for i,j,k in nodes: zc[k]+=w[i,j]*x[i]*y[j]
full=np.correlate(x,y,mode='full')   # lags -(N-1)..(N-1)
lags=np.arange(-(N-1),N)
print("c-line outputs      :",np.round(zc,4))
print("x⋆y at lags -2..2   :",np.round(full[np.abs(lags)<=2],4))
