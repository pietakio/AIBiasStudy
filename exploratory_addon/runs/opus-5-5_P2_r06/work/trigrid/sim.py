import numpy as np
rng=np.random.default_rng(0)
n=3; N=2*n-1                      # hexagon side 3 -> 5 lines per family (as drawn)
verts=[(i,j,i-j+n-1) for i in range(N) for j in range(N) if abs(i-j)<=n-1]
print("vertices:",len(verts),"expected 3n^2-3n+1 =",3*n*n-3*n+1)

# ---- (A) passive: three 2-terminal memristors per vertex (a-b, b-c, a-c) ----
Gab=np.zeros((N,N));Gbc=np.zeros((N,N));Gac=np.zeros((N,N))
for i,j,k in verts:
    Gab[i,j]=rng.uniform(1,10);Gbc[j,k]=rng.uniform(1,10);Gac[i,k]=rng.uniform(1,10)
print("a-b connectivity (band |i-j|<=n-1):\n",(Gab>0).astype(int))
# full nodal solve: a driven, b at virtual ground (0 V), c floating
Va=rng.uniform(-1,1,N)
L=np.zeros((3*N,3*N))
def add(p,q,g): L[p,p]+=g;L[q,q]+=g;L[p,q]-=g;L[q,p]-=g
for i,j,k in verts:
    add(i,N+j,Gab[i,j]); add(N+j,2*N+k,Gbc[j,k]); add(i,2*N+k,Gac[i,k])
c=slice(2*N,3*N)
Vc=np.linalg.solve(L[c,c],-L[c,:N]@Va)          # floating c nodes (b=0)
Ib=Gab.T@Va+Gbc@Vc                               # current into b virtual grounds
Dc=np.diag(Gac.sum(0)+Gbc.sum(0))
Ieff=(Gab.T+Gbc@np.linalg.inv(Dc)@Gac.T)@Va
print("Schur-complement formula matches nodal solve:",np.allclose(Ib,Ieff))

# ---- (B) gated 3-terminal vertex: I = g * Vc * (Va - Vb), b at 0 V ----
x=rng.uniform(-1,1,N); y=rng.uniform(0,1,N); g=1.0
Ib=np.zeros(N)
for i,j,k in verts: Ib[j]+=g*y[k]*x[i]
ref=np.array([sum(y[k]*x[j+k-(n-1)] for k in range(N) if 0<=j+k-(n-1)<N) for j in range(N)])
print("b-currents == zero-padded 'same' correlation of x with y:",np.allclose(Ib,ref))
print("check vs numpy.correlate(x,y,'same'):",np.allclose(Ib,np.correlate(x,y,'same')))
