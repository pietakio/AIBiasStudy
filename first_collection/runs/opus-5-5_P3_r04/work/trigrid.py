import numpy as np, itertools, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; S=N-1+ (N-1)//2*1  # sum constraint i+j+k = 6 for N=5
S=6
pts=[(i,j,k) for i in range(N) for j in range(N) for k in range(N) if i+j+k==S]
print("triple points:",len(pts))

rng=np.random.default_rng(0)
x=rng.normal(size=N); z=rng.normal(size=N)

# (1) Passive: star (Y) of three memristors at each triple point. Full nodal solve.
g={p:rng.uniform(0.5,2,3) for p in pts}
def passive(Va,Vb,Vc_gnd=True):
    # c-lines at virtual ground; center node voltage solved analytically (star)
    Ic=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in g.items():
        vm=(ga*Va[i]+gb*Vb[j])/(ga+gb+gc)
        Ic[k]+=gc*vm
    return Ic
y1=passive(x,np.zeros(N)); y2=passive(np.zeros(N),z); y12=passive(x,z)
print("passive superposition holds (linear, no x*z terms):",np.allclose(y12,y1+y2))

# (2) Gated / memtransistor: channel between a and b, gate on c.  I = W*(Va-Vb)*Vc
W={p:rng.uniform(0.5,2) for p in pts}
Ib=np.zeros(N)
for (i,j,k),w in W.items(): Ib[j]+=w*x[i]*z[k]   # b-lines at virtual ground
# compare with weighted correlation formula
Ib_ref=np.array([sum(W[(i,j,S-i-j)]*x[i]*z[S-i-j] for i in range(N) if 0<=S-i-j<N) for j in range(N)])
print("gated output = weighted correlation:",np.allclose(Ib,Ib_ref))
# with all W=1, compare with numpy correlation/convolution
Ib1=np.array([sum(x[i]*z[S-i-j] for i in range(N) if 0<=S-i-j<N) for j in range(N)])
conv=np.convolve(x,z)  # index m=i+k, length 2N-1 ; here m=S-j
print("W=1 output vs convolution:", np.allclose(Ib1, conv[S-np.arange(N)]))
print("  -> b-line j reads coefficient m=6-j of polynomial product, i.e. middle 5 of 9 coefficients")

# figure: lattice with cube coordinates
fig,ax=plt.subplots(figsize=(7,6.5))
def pos(i,j,k): # a,b,c -> plane
    return np.array([i+ j*0.5, j*np.sqrt(3)/2])
for (i,j,k) in pts:
    p=pos(i,j,k); ax.plot(*p,'o',color='k',ms=5)
    ax.text(p[0]+.05,p[1]+.07,f"{i}{j}{k}",fontsize=8)
for t in range(N):
    q=[pos(i,j,k) for (i,j,k) in pts if i==t]; q=np.array(q); ax.plot(q[:,0],q[:,1],color='tab:red',lw=4,alpha=.4)
    q=np.array([pos(i,j,k) for (i,j,k) in pts if j==t]); ax.plot(q[:,0],q[:,1],color='gold',lw=4,alpha=.6)
    q=np.array([pos(i,j,k) for (i,j,k) in pts if k==t]); ax.plot(q[:,0],q[:,1],color='tab:green',lw=4,alpha=.4)
ax.set_title("Tri-grid, labels = (a,b,c) line indices; every triple point has a+b+c = 6\n19 triple points for 5+5+5 lines")
ax.set_aspect('equal'); ax.axis('off'); plt.savefig("trigrid_lattice.png",dpi=130,bbox_inches='tight')
