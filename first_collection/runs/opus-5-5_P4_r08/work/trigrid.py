import numpy as np, matplotlib.pyplot as plt
N=5; off=(N-1)//2   # c-index k = i - j + off  (read off Rachel's drawing: c0 passes R02,R13,R24)
verts=[(i,j,i-j+off) for i in range(N) for j in range(N) if 0<=i-j+off<N]
print("triple-junctions:",len(verts),"of",N*N,"a-b crossings  (hexagonal number for N=5 is 19)")
rng=np.random.default_rng(0)
x=rng.normal(size=N); y=rng.normal(size=N); z=rng.normal(size=N)

# 1) bilinear junction: I_c[k] += g * V_a[i] * V_b[j]
def read_c(x,y,g=None):
    out=np.zeros(N)
    for i,j,k in verts: out[k]+= (1 if g is None else g[i,j])*x[i]*y[j]
    return out
ref=np.array([sum(x[i]*y[i-(k-off)] for i in range(N) if 0<=i-(k-off)<N) for k in range(N)])
print("c-lines = cross-correlation of a and b (lags -2..2):",np.allclose(read_c(x,y),ref))

# 2) three-fold symmetry: one trilinear form T(x,y,z)=sum x_i y_j z_k ; reading each family = gradient
T=lambda x,y,z: sum(x[i]*y[j]*z[k] for i,j,k in verts)
read_a=np.array([sum(y[j]*z[k] for i2,j,k in verts if i2==i) for i in range(N)])
num=np.array([(T(x+e,y,z)-T(x-e,y,z))/2 for e in np.eye(N)])
print("reading a-lines (b,c driven) = dT/dx :",np.allclose(read_a,num))

# 3) purely linear Y-junction (three ohmic memristors to a floating node), c held at virtual ground
ga,gb,gc=rng.uniform(.5,2,(3,N,N))
def lin_c(x,y):
    out=np.zeros(N)
    for i,j,k in verts:
        Vn=(ga[i,j]*x[i]+gb[i,j]*y[j])/(ga[i,j]+gb[i,j]+gc[i,j]); out[k]+=gc[i,j]*Vn
    return out
print("linear junctions obey superposition (no products):",np.allclose(lin_c(x,y),lin_c(x,0*y)+lin_c(0*x,y)))

# 4) quarter-square trick: square-law junction, two arrays with (x,+y) and (x,-y)
sq=lambda x,y: np.array([sum(((x[i]+y[j])/2)**2 for i,j,kk in verts if kk==k) for k in range(N)])
print("square-law junctions, differential pair -> correlation:",np.allclose(sq(x,y)-sq(x,-y),ref))

# picture
P=lambda i,j:(i+0.5*j - 0.0, j*np.sqrt(3)/2)   # a_i fixed-i lines are slanted, b_j horizontal
fig,ax=plt.subplots(figsize=(6,5))
for i in range(N): ax.plot(*zip(P(i,-1),P(i,N)),color='crimson',lw=1)
for j in range(N): ax.plot(*zip(P(-1,j),P(N,j)),color='gold',lw=1)
for k in range(N):
    js=np.array([-1,N]); ax.plot(*zip(*[P(k-off+jj,jj) for jj in js]),color='limegreen',lw=1)
for i in range(N):
    for j in range(N):
        on=0<=i-j+off<N; ax.plot(*P(i,j),'o',color='k' if on else 'lightgray',ms=8 if on else 5)
        if on: ax.annotate(f"{i}{j}",P(i,j),fontsize=6,xytext=(3,3),textcoords='offset points')
ax.set_aspect('equal'); ax.axis('off'); ax.set_title("tri-grid: black = triple junction (k=i-j+2), gray = a-b only")
plt.savefig("trigrid.png",dpi=150,bbox_inches='tight')
