import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; off=2
nodes=[(i,j,i-j+off) for i in range(N) for j in range(N) if 0<=i-j+off<N]
print("triple-intersection nodes:",len(nodes))
# --- geometry figure (a: '\', b: '-', c: '/')
pos=lambda i,j:(i-0.5*j, j*np.sqrt(3)/2)
fig,ax=plt.subplots(figsize=(6,5))
for (i,j,k) in nodes:
    x,y=pos(i,j); ax.plot(x,y,'ko',ms=4); ax.text(x+.05,y+.07,f"{i}{j}\nc{k}",fontsize=6)
for (i,j,k) in nodes:
    for (di,dj) in [(1,0),(0,1),(1,1)]:
        if (i+di,j+dj,i+di-j-dj+off) in nodes:
            x1,y1=pos(i,j);x2,y2=pos(i+di,j+dj)
            ax.plot([x1,x2],[y1,y2],{(1,0):'y',(0,1):'r',(1,1):'g'}[(di,dj)],lw=1)
ax.set_aspect('equal');ax.axis('off');ax.set_title("R_ij at (a_i, b_j); c index k=i-j+2")
plt.savefig("trigrid_lattice.png",dpi=150)

rng=np.random.default_rng(0)
# --- Model A: Delta cell (3 two-terminal memristors per node), all outputs at virtual ground
Gab,Gac,Gbc=(np.zeros((N,N)) for _ in range(3))
for (i,j,k) in nodes:
    Gab[i,j],Gac[i,k],Gbc[j,k]=rng.uniform(1,10,3)
print("a-b support (band |i-j|<=2):\n",(Gab>0).astype(int))
print("b-c support (anti-band):\n",(Gbc>0).astype(int))
# --- Model C: multiplicative cell, I_node = W_ij * V_a,i * V_c,k  (e.g. c-line gates a triode device), summed on b_j
def mult(W,x,y):
    z=np.zeros(N)
    for (i,j,k) in nodes: z[j]+=W[i,j]*x[i]*y[k]
    return z
x,y=rng.normal(size=N),rng.normal(size=N)
z=mult(np.ones((N,N)),x,y)
# compare with cross-correlation: z_j = sum_i x_i y_{i-j+2}
ref=np.array([sum(x[i]*y[i-j+off] for i in range(N) if 0<=i-j+off<N) for j in range(N)])
print("uniform-W tri-grid output :",np.round(z,4))
print("direct correlation        :",np.round(ref,4))
# bilinearity check (fails superposition in x+y jointly, as a real product should)
print("z(2x,2y)/z(x,y) =",np.round(mult(np.ones((N,N)),2*x,2*y)/z,3))
