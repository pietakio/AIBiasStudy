import numpy as np
rng=np.random.default_rng(0); N=5; off=N//2
# nodes of the hexagonal tri-grid: (i,j,k) with k=i-j+off, all indices in 0..N-1
nodes=[(i,j,i-j+off) for i in range(N) for j in range(N) if 0<=i-j+off<N]
print("triple nodes:",len(nodes))
# each node = Y of three conductances (a,b,c) to a hidden centre node
g={n:rng.uniform(0.1,1,3) for n in nodes}
nL=3*N; idx=lambda f,m:f*N+m      # line indices: a=0,b=1,c=2
nT=nL+len(nodes)
def laplacian():
    L=np.zeros((nT,nT))
    for t,n in enumerate(nodes):
        for f in range(3):
            p,q=idx(f,n[f]),nL+t; G=g[n][f]
            L[p,p]+=G;L[q,q]+=G;L[p,q]-=G;L[q,p]-=G
    return L
L=laplacian()
def solve(fixed,vals):
    free=[x for x in range(nT) if x not in fixed]
    V=np.zeros(nT); V[fixed]=vals
    V[free]=np.linalg.solve(L[np.ix_(free,free)],-L[np.ix_(free,fixed)]@vals)
    return V, L@V           # injected currents
# Y->Delta: effective pairwise weights
Wab=np.zeros((N,N));Wcb=np.zeros((N,N));Wac=np.zeros((N,N))
for n in nodes:
    ga,gb,gc=g[n];s=ga+gb+gc;i,j,k=n
    Wab[i,j]=ga*gb/s; Wcb[k,j]=gc*gb/s; Wac[i,k]=ga*gc/s
# Case 1: a,c driven, b virtual ground
Va,Vc=rng.normal(size=N),rng.normal(size=N)
fixed=list(range(nL)); vals=np.r_[Va,np.zeros(N),Vc]
V,I=solve(fixed,vals)
Ib=-I[N:2*N]
print("case1 err:",np.abs(Ib-(Wab.T@Va+Wcb.T@Vc)).max())
# Case 2: c floating -> Schur complement (hidden layer)
fixed=list(range(2*N)); V,I=solve(fixed,np.r_[Va,np.zeros(N)])
Dc=np.diag(Wac.sum(0)+Wcb.sum(1))
Weff=Wab+Wac@np.linalg.inv(Dc)@Wcb
print("case2 err:",np.abs(-I[N:2*N]-Weff.T@Va).max())
# Case 3: multiplicative node (gate-type, I_ab = w*Vc*(Va-Vb)); uniform w -> correlation
Ib3=np.zeros(N)
for (i,j,k) in nodes: Ib3[j]+=Va[i]*Vc[k]
corr=[sum(Va[i]*Vc[i-j+off] for i in range(N) if 0<=i-j+off<N) for j in range(N)]
print("case3 = cross-correlation:",np.allclose(Ib3,corr))
