import numpy as np
N=5; S=2*(N-1)//2*3  # i+j+k = 6 for N=5 (cube coords shifted by +2)
S=3*(N-1)//2
V=[(i,j,k) for i in range(N) for j in range(N) for k in range(N) if i+j+k==S]
print("vertices:",len(V))
for fam in range(3):
    print("family",fam,"devices per line:",[sum(v[fam]==l for v in V) for l in range(N)])
rng=np.random.default_rng(0)

# 1) Passive delta cell, all lines clamped: it reduces to three ordinary crossbars
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gac=np.zeros((N,N))
for (i,j,k) in V:
    Gab[i,j],Gbc[j,k],Gac[i,k]=rng.uniform(1,2,3)
print("G_ab support mask:\n",(Gab>0).astype(int))

# Full nodal Laplacian over the 15 lines
n=3*N; L=np.zeros((n,n))
def add(p,q,g): L[p,p]+=g;L[q,q]+=g;L[p,q]-=g;L[q,p]-=g
for (i,j,k) in V:
    add(i,N+j,Gab[i,j]); add(N+j,2*N+k,Gbc[j,k]); add(i,2*N+k,Gac[i,k])
Va=rng.normal(size=N)
# clamp a=Va, b=0, c=0 -> current sunk by c lines
x=np.concatenate([Va,np.zeros(2*N)]); I=L@x
print("clamped: I_c == -Gac^T Va ?", np.allclose(I[2*N:],-Gac.T@Va))

# 2) b lines floating, a driven, c at virtual ground -> Kron reduction
A=list(range(N)); B=list(range(N,2*N)); C=list(range(2*N,3*N))
Vb=np.linalg.solve(L[np.ix_(B,B)], -L[np.ix_(B,A)]@Va)
Ic=L[np.ix_(C,A)]@Va+L[np.ix_(C,B)]@Vb
Db=np.diag(Gab.sum(0)+Gbc.sum(1))
pred=-(Gac.T + Gbc.T@np.linalg.inv(Db)@Gab.T)@Va
print("floating b: I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va ?",np.allclose(Ic,pred))

# 3) Three-terminal cell: c line gates the a-b conductance, G = g0 + alpha*Vc
x=rng.normal(size=N); y=rng.normal(size=N)
Ib=np.zeros(N)
for (i,j,k) in V: Ib[j]+= x[i]*y[k]          # uniform alpha, bilinear part only
full=np.convolve(x,y)                          # length 2N-1, index i+k
print("gated cell: I_b[j] == (x*y)[S-j] ?",np.allclose(Ib,[full[S-j] for j in range(N)]))
print("  -> outputs are the central", N, "of", 2*N-1, "full-convolution taps ('same' mode)")
