import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; K=2   # Rachel's labelling: R_ij = a_i ∩ b_j, and the c-line through it is c = 2 + i - j
verts=[(i,j,K+i-j) for i in range(N) for j in range(N) if 0<=K+i-j<N]
print("triple-intersection vertices in hexagon:",len(verts),"of",N**3,"possible (a,b,c) triples")

rng=np.random.default_rng(0)
Va=rng.normal(size=N); Vc=rng.normal(size=N)

# 1) Gated (3-terminal) device, uniform weights: I_b(j) = sum_i Va(i)*Vc(K+i-j)
Ib=np.zeros(N)
for i,j,c in verts: Ib[j]+=Va[i]*Vc[c]
full=np.correlate(Vc,Va,mode="full")   # all lags
lags=np.arange(-(N-1),N)
print("I_b from lattice     :",np.round(Ib,4))
print("cross-correlation    :",np.round([full[lags==K-j][0] for j in range(N)],4))

# 2) Linear (pairwise memristors) with c-lines floating -> Kron reduction
g={}
for i,j,c in verts:
    g[('a',i,'b',j)]=rng.uniform(.1,1); g[('a',i,'c',c)]=rng.uniform(.1,1); g[('b',j,'c',c)]=rng.uniform(.1,1)
def M(x,y):
    A=np.zeros((N,N))
    for (p,u,q,v),val in g.items():
        if (p,q)==(x,y): A[u,v]+=val
    return A
Gab,Gac,Gbc=M('a','b'),M('a','c'),M('b','c')
Dc=np.diag(Gac.sum(0)+Gbc.sum(0))
Va=rng.normal(size=N)  # drive a, hold b at virtual ground (0 V), c floating
Vc_float=np.linalg.solve(Dc,Gac.T@Va)
Ib_circuit=Gab.T@Va + Gbc@Vc_float                  # current into b from a directly and via c
Geff=Gab + Gac@np.linalg.inv(Dc)@Gbc.T              # Kron-reduced a->b conductance
print("Kron check (circuit vs Gab + Gac Dc^-1 Gcb):",np.allclose(Ib_circuit,Geff.T@Va))

# plot lattice
fig,ax=plt.subplots(figsize=(6,5.5))
P=lambda i,j: np.array([i - 0.5*j + 0.5*K, j*np.sqrt(3)/2])  # simple triangular embedding
for i,j,c in verts:
    x,y=P(i,j); ax.plot(x,y,'ko',ms=4); ax.text(x+.05,y+.07,f"{i}{j}\nc{c}",fontsize=6)
for i in range(N):
    pts=np.array([P(i,j) for (ii,j,c) in verts if ii==i]); ax.plot(*pts.T,color='tab:red',alpha=.6)
for j in range(N):
    pts=np.array([P(i,j) for (i,jj,c) in verts if jj==j]); ax.plot(*pts.T,color='gold',lw=3,alpha=.6)
for cc in range(N):
    pts=np.array([P(i,j) for (i,j,c) in verts if c==cc]); ax.plot(*pts.T,color='tab:green',alpha=.6)
ax.set_aspect('equal'); ax.axis('off'); ax.set_title("Tri-grid: every vertex satisfies c - i + j = 2")
plt.savefig("trigrid_lattice.png",dpi=150,bbox_inches='tight')
