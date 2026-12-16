import numpy as np, itertools
rng = np.random.default_rng(1)
N, S = 5, 6                      # 5 lines per family, triple points where i+j+k = S
pts = [(i,j,k) for i,j,k in itertools.product(range(N),repeat=3) if i+j+k==S]
print("triple points:", len(pts), "of", N**3, "in the full cube")

# ---- Mode A: linear memristors (pairwise delta at each triple point) ----
def blocks(g):
    Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gca=np.zeros((N,N))
    for (i,j,k),(x,y,z) in zip(pts,g):
        Gab[i,j]=x; Gbc[j,k]=y; Gca[k,i]=z
    return Gab,Gbc,Gca
g = rng.uniform(0.1,1,(len(pts),3))
Gab,Gbc,Gca = blocks(g)
print("nonzeros per pair-block:", (Gab>0).sum(), "of", N*N, "(banded)")
print((Gab>0).astype(int))

# full nodal solve: 3N lines; L = graph Laplacian of tripartite graph
Z=np.zeros((N,N))
W = np.block([[Z,Gab,Gca.T],[Gab.T,Z,Gbc],[Gca,Gbc.T,Z]])
L = np.diag(W.sum(1)) - W
a,b,c = range(0,N), range(N,2*N), range(2*N,3*N)

# A1: drive a and b, hold c at virtual ground, read c currents
Va, Vb = rng.uniform(-1,1,N), rng.uniform(-1,1,N)
V = np.concatenate([Va,Vb,np.zeros(N)])
Ic = -(L@V)[2*N:]
print("A1 two-MVM fusion error:", np.abs(Ic - (Gca@Va + Gbc.T@Vb)).max())

# A2: drive a, ground c, let b FLOAT -> b solves itself (Schur complement)
Lbb = L[N:2*N,N:2*N]; Lba = L[N:2*N,:N]
Vb_float = np.linalg.solve(Lbb, -Lba@Va)          # c=0
V = np.concatenate([Va,Vb_float,np.zeros(N)])
Ic = -(L@V)[2*N:]
Db = np.diag(Lbb.diagonal())
Geff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("A2 floating-layer (direct + normalized two-hop product) error:", np.abs(Ic-Geff@Va).max())

# A3: superposition test -> response is LINEAR, no x*y products possible
V1=np.concatenate([Va,np.zeros(N),np.zeros(N)]); V2=np.concatenate([np.zeros(N),Vb,np.zeros(N)])
print("A3 linearity: I(x,y) - I(x,0) - I(0,y) =", np.abs(L@(V1+V2)-L@V1-L@V2).max())

# ---- Mode B: multiplicative triple-point cell (memtransistor / pulse-width x amplitude) ----
gm = np.ones(len(pts))
x, y = rng.uniform(0,1,N), rng.uniform(0,1,N)
z = np.zeros(N)
for (i,j,k),w in zip(pts,gm): z[k] += w*x[i]*y[j]
full = np.convolve(x,y)          # length 9
print("B  tri-grid output z_k (k=0..4):", np.round(z,4))
print("   np.convolve(x,y)[6-k]       :", np.round(full[S-np.arange(N)],4))
