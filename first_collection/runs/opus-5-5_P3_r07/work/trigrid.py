import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; OFF=2  # a_i, b_j, c_k meet iff i = j + k - OFF  (triangular-lattice concurrency rule)
triples=[(j+k-OFF,j,k) for j in range(N) for k in range(N) if 0<=j+k-OFF<N]
print("triple points:",len(triples))

# ---------- 1) passive Y-star memristor at every triple point ----------
rng=np.random.default_rng(0)
g=rng.uniform(0.2,1.0,(len(triples),3))      # conductances to a,b,c wire
def passive(Va,Vc):        # b wires held at virtual ground; return currents into b
    Ib=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in zip(triples,g):
        Vn=(ga*Va[i]+gc*Vc[k])/(ga+gb+gc)       # star node voltage (b at 0 V)
        Ib[j]+=gb*Vn
    return Ib
x,y=rng.normal(size=N),rng.normal(size=N)
print("passive superposition error:",np.abs(passive(x,y)-passive(x,0*y)-passive(0*x,y)).max())
print("passive scaling: f(2x,2y)/f(x,y) =",(passive(2*x,2*y)/passive(x,y)).round(6))

# ---------- 2) gated (memtransistor-like) junction: I = W * Vgate * Vds ----------
def gated(Vb,Vc,W=None):   # b drives channel, c drives gate, read current on a
    W=np.ones(len(triples)) if W is None else W
    Ia=np.zeros(N)
    for w,(i,j,k) in zip(W,triples): Ia[i]+=w*Vb[j]*Vc[k]
    return Ia
print("gated scaling: f(2x,2y)/f(x,y) =",(gated(2*x,2*y)/gated(x,y)).round(6))
print("gated (W=1) :",gated(x,y).round(4))
print("np.convolve :",np.convolve(x,y)[OFF:OFF+N].round(4))

# ---------- picture ----------
h=np.sqrt(3)/2; P=lambda j,k:(k+j/2, j*h)     # b=row j, c=k
fig,ax=plt.subplots(figsize=(7,6))
for t in range(N):
    pts=[P(j,k) for (i,j,k) in triples if j==t]; ax.plot(*zip(*pts),color='gold',lw=3)
    pts=[P(j,k) for (i,j,k) in triples if k==t]; ax.plot(*zip(*pts),color='limegreen',lw=3)
    pts=[P(j,k) for (i,j,k) in triples if i==t]; ax.plot(*zip(*pts),color='salmon',lw=3)
for (i,j,k) in triples:
    X,Y=P(j,k); ax.plot(X,Y,'ko'); ax.text(X+.05,Y+.08,f"{i}{j}{k}",fontsize=8)
ax.set_aspect('equal'); ax.axis('off'); ax.set_title("19 triple points: a_i ∩ b_j ∩ c_k only where i = j + k − 2")
plt.savefig("trigrid_hexagon.png",dpi=130,bbox_inches='tight')
