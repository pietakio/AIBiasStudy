import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng=np.random.default_rng(0); N=5
# nodes (i,j): a-line i, b-line j, c-line k=i-j (matches the sketch: c2 passes R00,R11,R22,...)
nodes=[(i,j) for i in range(N) for j in range(N)]
K=2*N-1; kidx=lambda i,j: i-j+(N-1)

# ---- 1) Gated (3-terminal) node: I_ab = W_ij * Vc_k * (Va_i - Vb_j), b at virtual ground
x=rng.normal(size=N); z=rng.normal(size=K)
y=np.zeros(N)
for i,j in nodes: y[j]+=1.0*z[kidx(i,j)]*x[i]          # W=1 everywhere
corr=np.array([sum(x[i]*z[i-j+N-1] for i in range(N)) for j in range(N)])
print("gated tri-grid with W=1 == correlation of x with z :", np.allclose(y,corr))
W=rng.uniform(0.1,1,(N,N)); T=np.array([[z[kidx(i,j)] for j in range(N)] for i in range(N)])
y2=np.zeros(N)
for i,j in nodes: y2[j]+=W[i,j]*z[kidx(i,j)]*x[i]
print("general W: y = (W ∘ Toeplitz(z))^T x :", np.allclose(y2,(W*T).T@x))

# ---- 2) Passive delta node, c-lines left floating -> Kron reduction
Gab=np.zeros((N,N)); Gac=np.zeros((N,K)); Gbc=np.zeros((N,K))
for i,j in nodes:
    k=kidx(i,j); Gab[i,j],Gac[i,k],Gbc[j,k]=rng.uniform(0.1,1,3)
# full nodal solve: a driven by x, b clamped to 0, c floating (KCL on each c wire)
D=Gac.sum(0)+Gbc.sum(0)
Vc=np.linalg.solve(np.diag(D), Gac.T@x)
Ib=Gab.T@x + Gbc@Vc                       # current flowing into each b wire
pred=(Gab.T + Gbc@np.diag(1/D)@Gac.T)@x
print("floating c = direct path + hidden 'c-layer' path :", np.allclose(Ib,pred))

# ---- figure: the lattice with c-lines labelled by k=i-j
fig,ax=plt.subplots(figsize=(7,6))
pos={(i,j):(i-0.5*j, j*np.sqrt(3)/2) for i,j in nodes}
for i in range(N): ax.plot(*zip(*[pos[(i,j)] for j in range(N)]),c='crimson',lw=2,alpha=.6)
for j in range(N): ax.plot(*zip(*[pos[(i,j)] for i in range(N)]),c='gold',lw=3,alpha=.8)
for k in range(-(N-1),N):
    pts=[pos[(i,j)] for i,j in nodes if i-j==k]
    ax.plot(*zip(*pts),c='limegreen',lw=2,alpha=.7)
    p=min(pts,key=lambda p:p[1]); ax.text(p[0]-.25,p[1]-.35,f"k={k}",color="green",fontsize=8)
for (i,j),p in pos.items():
    hexa=abs(i-j)<=2
    ax.scatter(*p,s=90,c='slateblue' if hexa else 'lightgray',zorder=3)
    ax.text(p[0]+.06,p[1]+.06,f"R{i}{j}",fontsize=7)
ax.set_title("Rachel's tri-grid: blue = your shaded hexagon (|i−j|≤2, 19 nodes)\n"
             "full parallelogram needs 2N−1 = 9 green lines")
ax.set_aspect('equal'); ax.axis('off'); fig.savefig("trigrid_lattice.png",dpi=150,bbox_inches='tight')
