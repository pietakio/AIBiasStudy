import numpy as np, matplotlib.pyplot as plt
N=5
# Rachel's drawing: R_ij at a_i x b_j ; c-lines run through R00,R11,R22.. => k = i - j (+offset)
nodes=[(i,j,i-j) for i in range(N) for j in range(N) if abs(i-j)<=2]   # 5 c-lines cover lags -2..2
print("triple points in hexagon:",len(nodes))
# full version: 2N-1 c-lines -> every a-b crossing is a triple point
full=[(i,j,i-j) for i in range(N) for j in range(N)]
rng=np.random.default_rng(1)
x,y,z=rng.normal(size=N),rng.normal(size=N),rng.normal(size=2*N-1)  # z indexed by k+N-1
G=1.0  # uniform conductance; multiplicative node: charge = G * u * v (amplitude x pulse width)
# read on c (inputs on a,b): cross-correlation
Qc=np.zeros(2*N-1)
for i,j,k in full: Qc[k+N-1]+=G*x[i]*y[j]
print("c-readout == correlate(x,y):",np.allclose(Qc,np.correlate(x,y,'full')[::-1]) or np.allclose(Qc,np.correlate(x,y,'full')))
# read on a (inputs on b,c): convolution   i = j + k
Qa=np.zeros(N)
for i,j,k in full: Qa[i]+=G*y[j]*z[k+N-1]
ref=np.convolve(y,z)  # index j + (k+N-1)
print("a-readout == convolve(y,z):",np.allclose(Qa,ref[N-1:2*N-1]))
# draw the geometry
e1=np.array([1,0]);e2=np.array([.5,np.sqrt(3)/2])
pos=lambda i,j:(i*e1+j*(e2-e1)) # a-index moves right; going up along a-line moves left (like the sketch)
fig,ax=plt.subplots(figsize=(7,6))
for i in range(N):
    p=np.array([pos(i,j) for j in [-1,N]]);ax.plot(*p.T,color='crimson',lw=2,alpha=.7)
    q=np.array([pos(i+t,t) for t in [-1,N]]) if False else None
for j in range(N):
    p=np.array([pos(i,j) for i in [-1,N]]);ax.plot(*p.T,color='gold',lw=2,alpha=.9)
for k in range(-2,3):
    p=np.array([pos(j+k,j) for j in [-2+min(0,-k),N+1]]);ax.plot(*p.T,color='limegreen',lw=2,alpha=.7)
for i,j,k in full:
    P=pos(i,j);tp=abs(k)<=2
    ax.plot(*P,'o',color='k' if tp else 'lightgray',ms=9)
    ax.text(P[0]+.05,P[1]+.08,f"{i}{j}",fontsize=7)
ax.set_aspect('equal');ax.axis('off')
ax.set_title("a (red) x b (gold) x c (green): c-index = i - j\nblack = triple points (19, the hexagon); gray = only a,b cross")
plt.savefig('trigrid_geometry.png',dpi=130,bbox_inches='tight')
