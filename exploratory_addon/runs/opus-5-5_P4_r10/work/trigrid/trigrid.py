import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
N=5
# Rachel's labeling: vertex R_ij sits on a_i and b_j; the c line through it is k = i - j + 2
V=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("vertices in hexagon:",len(V))

# --- 1) Passive version: a star of 3 memristors at each vertex to a floating node.
# Full nodal analysis -> check whether outputs on c are linear in (Va,Vb).
rng=np.random.default_rng(0)
G={v:rng.uniform(0.1,1,3) for v in V}          # (Ga,Gb,Gc) per vertex
def passive_Ic(Va,Vb):                          # c lines held at virtual ground
    Ic=np.zeros(N)
    for (i,j,k) in V:
        ga,gb,gc=G[(i,j,k)]
        vn=(ga*Va[i]+gb*Vb[j])/(ga+gb+gc)       # floating centre node
        Ic[k]+=gc*vn
    return Ic
x,y=rng.normal(size=N),rng.normal(size=N)
print("passive superposition error:",
      np.abs(passive_Ic(x,y)-passive_Ic(x,0*y)-passive_Ic(0*x,y)).max())

# --- 2) Gated (3-terminal) version: drain on a, gate on b, source on c (virtual gnd)
# triode: I = W * (Vg - Vt) * Vds  -> bilinear in gate & drain voltages
W={v:1.0 for v in V}                            # uniform weights
def gated_Ic(x,y,W=W,Vt=0.0):
    Ic=np.zeros(N)
    for (i,j,k) in V: Ic[k]+=W[(i,j,k)]*(y[j]-Vt)*x[i]
    return Ic
out=gated_Ic(x,y)
# compare with cross-correlation: Ic[k] = sum_i x_i y_{i-k+2}
ref=np.array([sum(x[i]*y[i-k+2] for i in range(N) if 0<=i-k+2<N) for k in range(N)])
print("gated output   :",np.round(out,4))
print("correlation ref:",np.round(ref,4))
# polynomial multiplication check (flip y -> convolution)
full=np.convolve(x,y[::-1]); print("np.convolve middle lags:",np.round(full[2:7][::-1],4))

# --- figure of the lattice in Rachel's geometry
fig,ax=plt.subplots(figsize=(7,6))
s=np.array([1,0]); t=np.array([0.5,-np.sqrt(3)/2])   # b-step, a-step directions
P=lambda i,j: i*s + (N-1-j)*np.array([-0.5,np.sqrt(3)/2])
cols={'a':'crimson','b':'goldenrod','c':'green'}
for i in range(N):
    pts=np.array([P(i,j) for j in range(N)]); ax.plot(*pts.T,c=cols['a'],lw=2)
    ax.text(*(P(i,N-1)+[-.1,.25]),f"a{i}",color=cols['a'])
for j in range(N):
    pts=np.array([P(i,j) for i in range(N)]); ax.plot(*pts.T,c=cols['b'],lw=2)
    ax.text(*(P(N-1,j)+[.2,0]),f"b{j}",color=cols['b'])
for k in range(N):
    pts=np.array([P(i,j) for (i,j,kk) in V if kk==k]); pts=pts[np.argsort(pts[:,1])]
    ax.plot(*pts.T,c=cols['c'],lw=2); ax.text(*(pts[0]+[-.2,-.3]),f"c{k}",color=cols['c'])
for (i,j,k) in V:
    p=P(i,j); ax.plot(*p,'ko',ms=5); ax.text(*(p+[.05,.08]),f"{i}{j}",fontsize=7)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: vertex (i,j) lies on a_i, b_j, c_k with k=i-j+2\n(19 triple junctions = the hexagon)")
plt.savefig("trigrid_lattice.png",dpi=130,bbox_inches='tight')
