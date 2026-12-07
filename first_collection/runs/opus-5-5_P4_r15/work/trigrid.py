import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; off=2
# junctions: a-line index = b + c - off  (read off Rachel's drawing: R00=(a0,b0,c2), R02=(a0,b2,c0), R13=(a1,b3,c0))
nodes=[(b+c-off,b,c) for b in range(N) for c in range(N) if 0<=b+c-off<N]
print("triple junctions:",len(nodes))
rng=np.random.default_rng(0)

# 1) Bilinear (gated/memtransistor) junction: I into a-line += w * V_b * V_c
x=rng.normal(size=N); y=rng.normal(size=N)
Ia=np.zeros(N)
for a,b,c in nodes: Ia[a]+=1.0*x[b]*y[c]
print("unit weights  -> a-line currents :",np.round(Ia,4))
print("np.convolve 'same'               :",np.round(np.convolve(x,y,'same'),4))

# role rotation: drive a & b, read c  -> correlation
z=rng.normal(size=N); Ic=np.zeros(N)
for a,b,c in nodes: Ic[c]+=z[a]*x[b]
ref=np.array([sum(z[b+c-off]*x[b] for b in range(N) if 0<=b+c-off<N) for c in range(N)])
print("read c-lines (correlation) match:",np.allclose(Ic,ref))

# 2) Passive Y junction (three memristors to a floating centre node), all 15 lines voltage-clamped
L=3*N; idx=lambda fam,i: fam*N+i
G=np.zeros((L,L))
for (a,b,c) in nodes:
    g=rng.uniform(0.1,1,3); lines=[idx(0,a),idx(1,b),idx(2,c)]; S=g.sum()
    for p in range(3):
        for q in range(3):
            G[lines[p],lines[q]]+= (g[p]*(p==q) - g[p]*g[q]/S)   # Y eliminated -> delta Laplacian
V=rng.normal(size=L)
print("passive: symmetric (reciprocal)?",np.allclose(G,G.T),"| linear in V?",
      np.allclose(G@(2*V),2*(G@V)))

# figure
fig,ax=plt.subplots(figsize=(7,6.5))
P=lambda b,c:(c-b*np.cos(np.pi/3)*0+0.5*b, b*np.sqrt(3)/2)  # placeholder
def pos(a,b,c): return np.array([c+0.5*b, b*np.sqrt(3)/2])
for a,b,c in nodes:
    p=pos(a,b,c); ax.plot(*p,'ko',ms=5)
    ax.annotate(f"a{a} b{b} c{c}",p,fontsize=7,xytext=(3,3),textcoords="offset points")
for (a,b,c) in nodes:
    for (a2,b2,c2) in nodes:
        if (b==b2 and abs(c-c2)==1): ax.plot(*zip(pos(a,b,c),pos(a2,b2,c2)),color='gold',lw=3,alpha=.6,zorder=0)
        if (a==a2 and abs(b-b2)==1): ax.plot(*zip(pos(a,b,c),pos(a2,b2,c2)),color='tomato',lw=3,alpha=.6,zorder=0)
        if (c==c2 and abs(b-b2)==1): ax.plot(*zip(pos(a,b,c),pos(a2,b2,c2)),color='limegreen',lw=3,alpha=.6,zorder=0)
ax.set_title("Rachel's tri-grid: every junction obeys  a = b + c − 2\n(yellow=b, green=c, red=a)  →  a-lines collect a convolution of b and c")
ax.set_aspect('equal'); ax.axis('off'); plt.tight_layout(); plt.savefig("trigrid_indices.png",dpi=130)
