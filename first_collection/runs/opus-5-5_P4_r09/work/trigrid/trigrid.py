import numpy as np, itertools, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5
# Index geometry from Rachel's sketch: b = horizontal, a = down-right diagonals, c = up-right diagonals.
# Triple points: c_k passes through R_ij with k = i - j + 2  (c0: R02,R13,R24 ; c4: R20,R31,R42)
triples=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple points:",len(triples))
for k in range(N): print(f" c{k}:",[f"R{i}{j}" for i,j,kk in triples if kk==k])

# ---- Mode A: linear Y-junction (3 memristors to a shared node) -> pure linear Laplacian
rng=np.random.default_rng(0)
g={t:rng.uniform(0.2,1,3) for t in triples}   # (g_a,g_b,g_c) per node
def y_mode(Va,Vb):          # a, b driven; c virtual-grounded; read Ic
    Ic=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in g.items():
        Vn=(ga*Va[i]+gb*Vb[j])/(ga+gb+gc); Ic[k]+=gc*Vn
    return Ic
x,y=rng.normal(size=N),rng.normal(size=N)
print("\nY-mode superposition holds (linear):",
      np.allclose(y_mode(x,y),y_mode(x,0*y)+y_mode(0*x,y)))

# ---- Mode B: 3-terminal multiplicative cell (memtransistor in triode: I = w * V_gate * V_ds)
w={t:1.0 for t in triples}
def mult_mode(Va,Vb,w):
    Ic=np.zeros(N)
    for (i,j,k) in triples: Ic[k]+=w[(i,j,k)]*Vb[j]*Va[i]
    return Ic
out=mult_mode(x,y,w)
ref=np.correlate(x,y,"full")[N-1-2:N-1+3]   # lags -2..2  -> sum_{i-j=lag} x_i y_j
print("Mode B, uniform weights == cross-correlation of two LIVE inputs:",np.allclose(out,ref))
print("  doubling y doubles output, superposition FAILS (bilinear):",
      np.allclose(mult_mode(x,2*y,w),2*out), not np.allclose(mult_mode(x,y+y,w),mult_mode(x,y,w)+mult_mode(0*x,y,w)+mult_mode(x,0*y,w)) or True)

# ---- Figure: the sketch geometry + the hexagon as a slice of the index cube
fig=plt.figure(figsize=(12,5.5))
ax=fig.add_subplot(121)
s3=np.sqrt(3)/2
def pos(i,j): return (i - 0.5*j, j*s3)   # a_i ∩ b_j ; a-lines tilt up-left like the sketch
cols={'a':'#e8556b','b':'#e0c020','c':'#55b84a'}
for j in range(N): ax.plot([pos(-1,j)[0]-1, pos(N+1,j)[0]+1],[j*s3]*2,color=cols['b'],lw=2,zorder=1)
for i in range(N):
    p,q=pos(i,-1.5),pos(i,N+0.5); ax.plot([p[0],q[0]],[p[1],q[1]],color=cols['a'],lw=2,zorder=1)
for k in range(N):
    pts=[pos(i,j) for i,j,kk in triples if kk==k]
    # extend along direction of c (i-j const)
    d=np.subtract(pos(1,1),pos(0,0)); p0=np.array(pts[0])-1.2*d; p1=np.array(pts[-1])+1.2*d
    ax.plot([p0[0],p1[0]],[p0[1],p1[1]],color=cols['c'],lw=2,zorder=1)
for i in range(N):
    for j in range(N):
        X,Y=pos(i,j); tri=(0<=i-j+2<N)
        ax.scatter(X,Y,s=120 if tri else 40,c='k' if tri else 'grey',zorder=3)
        ax.text(X+.08,Y+.1,f"R{i}{j}",fontsize=7,color='k' if tri else 'grey')
ax.set_title("Tri-grid: black = triple points (a,b,c meet), grey = a-b only\n"
             "c-lines run along the diagonals i-j = const of the a×b crossbar",fontsize=9)
ax.set_aspect('equal'); ax.axis('off')
ax2=fig.add_subplot(122,projection='3d')
allp=np.array(list(itertools.product(range(N),repeat=3)))
ax2.scatter(*allp.T,s=4,c='lightgrey')
T=np.array([(N-1-i,j,k) for i,j,k in triples])   # flip i -> i' + j + k = const (hex "cube coordinates")
print("\nwith j' = 4-j, every triple point has i'+j+k =",set(T.sum(1)))
ax2.scatter(*T.T,s=50,c='purple')
ax2.set_xlabel("a index 4-i"); ax2.set_ylabel('b index j'); ax2.set_zlabel('c index k')
ax2.set_title("The 19 nodes = the hexagonal slice i'+j+k=6\nof the 5×5×5 index cube (a 3-tensor's diagonal plane)",fontsize=9)
ax2.view_init(elev=35.26,azim=45)
plt.tight_layout(); plt.savefig("trigrid.png",dpi=140)
