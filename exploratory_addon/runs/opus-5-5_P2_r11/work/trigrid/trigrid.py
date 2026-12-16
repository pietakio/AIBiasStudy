import numpy as np, itertools
rng=np.random.default_rng(0)
N=5
# node (i,j): red a_i, yellow b_j, green c_k with k=i-j+2 (read from sketch: R00 on c2, R02 on c0, R42 on c4)
nodes=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple-junction nodes:",len(nodes))
Gab=np.zeros((N,N));Gac=np.zeros((N,N));Gbc=np.zeros((N,N))
for i,j,k in nodes:
    Gab[i,j],Gac[i,k],Gbc[j,k]=rng.uniform(1,10,3)   # uS, delta config: 3 devices per node
print("support Gab\n",(Gab>0).astype(int));print("support Gac\n",(Gac>0).astype(int));print("support Gbc\n",(Gbc>0).astype(int))

# full nodal (Laplacian) model: 15 line-nodes
Z=np.zeros((N,N))
W=np.block([[Z,Gab,Gac],[Gab.T,Z,Gbc],[Gac.T,Gbc.T,Z]])
L=np.diag(W.sum(1))-W
A,B,C=range(0,5),range(5,10),range(10,15)

def solve(fixed,vals):
    """fixed: list of node idx held at given voltages; others float (KCL=0). returns V, injected currents"""
    fixed=list(fixed);free=[n for n in range(15) if n not in fixed]
    V=np.zeros(15);V[fixed]=vals
    if free:
        V[free]=np.linalg.solve(L[np.ix_(free,free)],-L[np.ix_(free,fixed)]@V[fixed])
    I=L@V          # current injected by source into each line
    return V,I

Va=rng.uniform(-0.2,0.2,N)
# Mode 1: drive a, virtual-ground b and c -> two MVMs at once
V,I=solve(list(A)+list(B)+list(C),np.r_[Va,np.zeros(10)])
print("\nMode1 Ib err",np.abs(-I[list(B)]-Gab.T@Va).max()," Ic err",np.abs(-I[list(C)]-Gac.T@Va).max())

# Mode 2: drive a, ground b, c FLOATING -> Schur complement: Geff = Gab + Gac Dc^-1 Gcb
V,I=solve(list(A)+list(B),np.r_[Va,np.zeros(5)])
Dc=np.diag(Gac.sum(0)+Gbc.sum(0))
Geff=Gab+Gac@np.linalg.inv(Dc)@Gbc.T
print("Mode2 Ib err vs Gab+Gac Dc^-1 Gbc^T:",np.abs(-I[list(B)]-Geff.T@Va).max())
print("  support of product term:\n",(np.abs(Gac@np.linalg.inv(Dc)@Gbc.T)>0).astype(int))

# Mode 3: hypothetical 3-terminal cell: a->b conductance gated by c-line voltage (G = G0 * g(Vc), g linear here)
Vc=rng.uniform(0,1,N); G0=np.ones((N,N))*(Gab>0)
Weff=np.zeros((N,N))
for i,j,k in nodes: Weff[i,j]=G0[i,j]*Vc[k]
Ib=Weff.T@Va
conv=np.array([sum(Va[i]*Vc[i-j+2] for i in range(N) if 0<=i-j+2<N) for j in range(N)])
print("\nMode3 effective matrix (entries = Vc index):\n",np.array([[ (i-j+2) if 0<=i-j+2<N else -1 for j in range(N)] for i in range(N)]))
print("Mode3 Ib == correlation of Va with Vc:",np.allclose(Ib,conv), np.round(Ib,4))
