import numpy as np
N=5
# From the sketch: R_ij sits on a_i and b_j; the c-line through it is k = i - j + 2
trip=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple junctions:",len(trip))
print("a-b crossings with no c-line:",[f"R{i}{j}" for i in range(N) for j in range(N) if not 0<=i-j+2<N])

# (1) Passive check: star (Y) junction of 3 memristors, internal node floating.
# Build full nodal network and test superposition (linearity) + extract equivalent pairwise matrices
rng=np.random.default_rng(0)
nL=3*N; nodes=nL+len(trip)
G=np.zeros((nodes,nodes))
def add(p,q,g): G[p,p]+=g;G[q,q]+=g;G[p,q]-=g;G[q,p]-=g
for m,(i,j,k) in enumerate(trip):
    c=nL+m
    for line in (i, N+j, 2*N+k): add(line,c,rng.uniform(0.1,1))
L=G[:nL,:nL]-G[:nL,nL:]@np.linalg.solve(G[nL:,nL:],G[nL:,:nL])  # Kron reduction
def Ic(Va,Vb): V=np.r_[Va,Vb,np.zeros(N)]; return -(L@V)[2*N:]   # c-lines at virtual ground
x,y=rng.normal(size=N),rng.normal(size=N)
print("superposition error (Y-junctions):",np.abs(Ic(x,y)-Ic(x,0*y)-Ic(0*x,y)).max())

# (2) Multiplicative 3-terminal junction (gate=a, channel b->c), I = w*Va*Vb
w=np.ones((N,N))
z=np.zeros(N)
for i,j,k in trip: z[k]+=w[i,j]*x[i]*y[j]
ref=np.correlate(x,y,mode='full')[N-1-2:N-1+3]  # lags -2..+2
print("c-line outputs:",z.round(4)); print("cross-correlation lags -2..2:",ref.round(4))
