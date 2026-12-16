import numpy as np, matplotlib.pyplot as plt
N=5; m=2                      # 5 lines per family, offset as in Rachel's sketch
# triple points: a_i, b_j, c_k meet where k = i - j + m  (read off the drawing: R00->c2, R01->c1, R10->c3)
pts=[(i,j,i-j+m) for i in range(N) for j in range(N) if 0<=i-j+m<N]
print("triple points inside hexagon:",len(pts))

rng=np.random.default_rng(0)
x=rng.normal(size=N); y=rng.normal(size=N)   # inputs on a-lines and b-lines
# ideal multiplicative 3-terminal cell, all weights = 1: cell current = x_i*y_j, summed on c_k
Ic=np.zeros(N)
for i,j,k in pts: Ic[k]+=x[i]*y[j]
ref=np.correlate(x,y,'full')[N-1-m:N+m]      # lags -2..+2
print("c-line currents :",Ic.round(4)); print("np.correlate   :",ref.round(4))

# same tensor read out three ways (forward + two 'backprop' contractions)
W=rng.uniform(0.2,1,size=(N,N)); z=rng.normal(size=N)
T=np.zeros((N,N,N))
for i,j,k in pts: T[i,j,k]=W[i,j]
print("nonzeros in T:",np.count_nonzero(T),"of",N**3)
print("out on c:",np.einsum('ijk,i,j->k',T,x,y).round(3))
print("out on b:",np.einsum('ijk,i,k->j',T,x,z).round(3))
print("out on a:",np.einsum('ijk,j,k->i',T,y,z).round(3))

# picture of geometry
fig,ax=plt.subplots(figsize=(6,5.5))
P=lambda i,j: np.array([i+0.5*j, j*np.sqrt(3)/2])  # skewed coords -> triangular lattice
for i,j,k in pts:
    p=P(i,j); ax.plot(*p,'ko',ms=5); ax.annotate(f"{i}{j}{k}",p+[0.05,0.05],fontsize=7)
for i in range(N):
    q=np.array([P(i,j) for j in range(N) if 0<=i-j+m<N]); ax.plot(*q.T,'r',lw=1.5,alpha=.6)
for j in range(N):
    q=np.array([P(i,j) for i in range(N) if 0<=i-j+m<N]); ax.plot(*q.T,'y',lw=3,alpha=.6)
for k in range(N):
    q=np.array([P(i,i-k+m) for i in range(N) if 0<=i-k+m<N]); ax.plot(*q.T,'g',lw=1.5,alpha=.6)
ax.set_aspect('equal'); ax.axis('off'); ax.set_title("Tri-grid: labels i j k with k = i - j + 2")
plt.savefig("trigrid_geometry.png",dpi=130,bbox_inches='tight')
