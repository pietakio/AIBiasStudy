import numpy as np, itertools
rng=np.random.default_rng(0)
N=5; OFF=2
# triple points: k = i - j + OFF  (derived from 60-degree line geometry)
nodes=[(i,j,i-j+OFF) for i in range(N) for j in range(N) if 0<=i-j+OFF<N]
print("triple points:",len(nodes))
# Delta config: devices a-b, b-c, a-c at each triple point
Gab=np.zeros((N,N));Gbc=np.zeros((N,N));Gac=np.zeros((N,N))
for i,j,k in nodes:
    Gab[i,j]=rng.uniform(1,10);Gbc[j,k]=rng.uniform(1,10);Gac[i,k]=rng.uniform(1,10)
# full nodal Laplacian over 3N line nodes (a,b,c)
A=lambda f,x:f*N+x
L=np.zeros((3*N,3*N))
def add(p,q,g):
    L[p,p]+=g;L[q,q]+=g;L[p,q]-=g;L[q,p]-=g
for i,j,k in nodes:
    add(A(0,i),A(1,j),Gab[i,j]);add(A(1,j),A(2,k),Gbc[j,k]);add(A(0,i),A(2,k),Gac[i,k])
def solve(fixed,vals):
    free=[n for n in range(3*N) if n not in fixed]
    V=np.zeros(3*N);V[fixed]=vals
    V[free]=np.linalg.solve(L[np.ix_(free,free)],-L[np.ix_(free,fixed)]@vals)
    return V, L@V   # currents injected at each node
a=list(range(N));b=list(range(N,2*N));c=list(range(2*N,3*N))
x=rng.uniform(-1,1,N)
# Mode 1: drive a, ground b and c -> two MVMs at once
V,I=solve(a+b+c,np.r_[x,np.zeros(2*N)])
print("Mode1 b-out err",np.abs(-I[b]-Gab.T@x).max()," c-out err",np.abs(-I[c]-Gac.T@x).max())
# Mode 3: drive a, b floating, c grounded -> Schur complement
V,I=solve(a+c,np.r_[x,np.zeros(N)])
S=Gab.sum(0)+Gbc.sum(1)
M=Gac.T+Gbc.T@np.diag(1/S)@Gab.T
print("Mode3 Schur err",np.abs(-I[c]-M@x).max())
# linearity check: superposition holds in every mode
y=rng.uniform(-1,1,N)
f=lambda v:solve(a+c,np.r_[v,np.zeros(N)])[1][c]
print("superposition err",np.abs(f(x+2*y)-f(x)-2*f(y)).max())
# Multiplicative (3-terminal, triode-like) node: I_c += kappa*(Vb - Vth)*Va
kap={n:1.0 for n in nodes}
Ic=np.zeros(N)
for i,j,k in nodes: Ic[k]+=kap[(i,j,k)]*y[j]*x[i]
corr=np.array([sum(x[i]*y[i-l] for i in range(N) if 0<=i-l<N) for l in range(-OFF,N-OFF)])
print("multiplicative node -> correlation, lags -2..2 err",np.abs(Ic-corr).max())
