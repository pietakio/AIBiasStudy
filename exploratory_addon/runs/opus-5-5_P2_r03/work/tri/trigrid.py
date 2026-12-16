import numpy as np
rng=np.random.default_rng(0)
N=5
# Triple points read from the sketch: c = a - b + 2 (R02 on c0, R00 on c2, R20 on c4)
nodes=[(a,b,a-b+2) for a in range(N) for b in range(N) if 0<=a-b+2<N]
print("triple points:",len(nodes))
M=len(nodes)
ga,gb,gc=[rng.uniform(1,10,M)*1e-6 for _ in range(3)]   # Y-node branch conductances (S)

# Build full nodal matrix: 3N line nodes + M internal star nodes
n=3*N+M; Y=np.zeros((n,n))
def stamp(i,j,g):
    Y[i,i]+=g;Y[j,j]+=g;Y[i,j]-=g;Y[j,i]-=g
for m,(a,b,c) in enumerate(nodes):
    s=3*N+m
    stamp(a,s,ga[m]); stamp(N+b,s,gb[m]); stamp(2*N+c,s,gc[m])
# Kron-reduce internal star nodes -> terminal Laplacian L (3N x 3N)
T=slice(0,3*N); I_=slice(3*N,n)
L=Y[T,T]-Y[T,I_]@np.linalg.solve(Y[I_,I_],Y[I_,T])
A,B,C=slice(0,N),slice(N,2*N),slice(2*N,3*N)
Gab,Gac,Gbc=-L[A,B],-L[A,C],-L[B,C]
# check star-delta: g_ab = ga*gb/(ga+gb+gc)
Gab_sd=np.zeros((N,N))
for m,(a,b,c) in enumerate(nodes): Gab_sd[a,b]=ga[m]*gb[m]/(ga[m]+gb[m]+gc[m])
print("star-delta match:",np.allclose(Gab,Gab_sd))
print("support of G_ab (1=device):\n",(Gab>0).astype(int))
print("support of G_ac:\n",(Gac>0).astype(int))

Va=rng.uniform(-0.2,0.2,N)
# Mode 1: drive a, hold b and c at virtual ground -> two MVMs at once
Ib=Gab.T@Va; Ic=Gac.T@Va
# verify by full circuit solve
def solve(fixed):  # fixed: dict node->voltage; returns all voltages and injected currents
    idx=np.array(list(fixed)); free=np.setdiff1d(np.arange(n),idx)
    V=np.zeros(n); V[idx]=list(fixed.values())
    V[free]=np.linalg.solve(Y[np.ix_(free,free)],-Y[np.ix_(free,idx)]@V[idx])
    return V, Y@V
fx={i:Va[i] for i in range(N)}; fx.update({N+j:0 for j in range(N)}); fx.update({2*N+k:0 for k in range(N)})
V,Iinj=solve(fx)
print("Mode1 I_b matches G_ab^T Va:",np.allclose(-Iinj[B],Ib),"; I_c matches:",np.allclose(-Iinj[C],Ic))
# Mode 2: drive a, ground b, leave c floating -> Schur complement
fx={i:Va[i] for i in range(N)}; fx.update({N+j:0 for j in range(N)})
V,Iinj=solve(fx)
Dc=np.diag(L[C,C].diagonal())
Geff=Gab.T+Gbc@np.linalg.solve(Dc,Gac.T)
print("Mode2 floating c: I_b = (G_ab^T + G_bc Dc^-1 G_ac^T) Va :",np.allclose(-Iinj[B],Geff@Va))
print("Vc = Dc^-1 G_ac^T Va (weighted averages):",np.allclose(V[C],np.linalg.solve(Dc,Gac.T@Va)))
print("effective matrix support (dense?):\n",(np.abs(Geff)>1e-15).astype(int))
