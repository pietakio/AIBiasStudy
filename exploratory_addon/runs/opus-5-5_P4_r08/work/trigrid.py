import numpy as np
N=5; S=6  # triple points where i+j+k = S  (hexagon)
pts=[(i,j,S-i-j) for i in range(N) for j in range(N) if 0<=S-i-j<N]
print("triple points:",len(pts))
rng=np.random.default_rng(0)
# delta device at each triple point: memristors a-b, b-c, c-a
gab,gbc,gca={},{},{}
for p in pts: gab[p],gbc[p],gca[p]=rng.uniform(0.1,1,3)
# nodes: a0..a4, b0..b4, c0..c4 ; full nodal Laplacian
n=3*N; L=np.zeros((n,n))
def add(u,v,g): L[u,u]+=g;L[v,v]+=g;L[u,v]-=g;L[v,u]-=g
for (i,j,k) in pts:
    add(i,N+j,gab[(i,j,k)]); add(N+j,2*N+k,gbc[(i,j,k)]); add(2*N+k,i,gca[(i,j,k)])
# drive a with Va, hold b at 0 (virtual ground), let c float -> solve
Va=rng.normal(size=N)
A,B,C=range(N),range(N,2*N),range(2*N,3*N)
C=list(C)
Vc=np.linalg.solve(L[np.ix_(C,C)], -L[np.ix_(C,list(A))]@Va)
V=np.concatenate([Va,np.zeros(N),Vc])
Ib=(L@V)[N:2*N]    # current injected at b-lines (into the virtual grounds, sign flipped)
# predicted: G_eff = Gab + Gac D^-1 Gcb   (Schur complement / Kron reduction)
Gab=np.zeros((N,N));Gac=np.zeros((N,N));Gcb=np.zeros((N,N))
for (i,j,k) in pts: Gab[i,j]+=gab[(i,j,k)];Gac[i,k]+=gca[(i,j,k)];Gcb[k,j]+=gbc[(i,j,k)]
D=Gac.sum(0)+Gcb.sum(1)
Geff=Gab+Gac@np.diag(1/D)@Gcb
print("simulated I_b :",np.round(-Ib,5))
print("Schur formula :",np.round(Geff.T@Va,5))
