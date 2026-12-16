import numpy as np, matplotlib.pyplot as plt
rng=np.random.default_rng(0)
N=5; OFF=2                       # 5 lines per family, k = i - j + 2 (read off Rachel's drawing)
nodes=[(i,j,i-j+OFF) for i in range(N) for j in range(N) if 0<=i-j+OFF<N]
print("triple nodes:",len(nodes),"of",N*N,"a-b crossings; missing:",
      [(i,j) for i in range(N) for j in range(N) if not 0<=i-j+OFF<N])

# --- 1. Linear passive nodes (delta of 3 conductances per node) -> it's a graph Laplacian
idx=lambda f,n:{'a':0,'b':N,'c':2*N}[f]+n
L=np.zeros((3*N,3*N)); Gab=np.zeros((N,N)); Gac=np.zeros((N,N)); Gbc=np.zeros((N,N))
for i,j,k in nodes:
    g=rng.uniform(0.1,1,3)
    for (p,q,gg) in [(idx('a',i),idx('b',j),g[0]),(idx('a',i),idx('c',k),g[1]),(idx('b',j),idx('c',k),g[2])]:
        L[p,p]+=gg;L[q,q]+=gg;L[p,q]-=gg;L[q,p]-=gg
    Gab[i,j]=g[0];Gac[i,k]=g[1];Gbc[j,k]=g[2]
x=rng.normal(size=N)
# drive a, hold b and c at virtual ground (TIAs): currents out of b and c lines
I=-L@np.concatenate([x,np.zeros(2*N)])
print("b-currents = Gab^T x ?",np.allclose(I[N:2*N],Gab.T@x),
      "| c-currents = Gac^T x ?",np.allclose(I[2*N:],Gac.T@x))
# drive a, ground b, let c FLOAT: c acts as a 'hidden layer' (Schur complement)
A,B,C=slice(0,N),slice(N,2*N),slice(2*N,3*N)
Vc=np.linalg.solve(L[C,C],-L[C,A]@x)          # KCL at floating c-lines
Ib=-(L[B,A]@x+L[B,C]@Vc)
Geff=Gab+Gac@np.linalg.solve(L[C,C],Gbc.T)    # direct + two-hop path through c
print("floating-c output = (Gab + Gac Dc^-1 Gbc^T)^T x ?",np.allclose(Ib,Geff.T@x))

# --- 2. Multiplicative 3-terminal nodes (memtransistor: I = W_ij * x_i * z_j, collected on c_k)
W=np.ones((N,N)); z=rng.normal(size=N)
Ic=np.zeros(N)
for i,j,k in nodes: Ic[k]+=W[i,j]*x[i]*z[j]
ref=np.correlate(x,z,'full')[N-1-OFF:N-1-OFF+N]  # lags i-j = k-2 in [-2,2]
print("c-currents with W=1 == cross-correlation of x,z at lags -2..2 ?",np.allclose(Ic,ref))
print("zero-lag channel c_2 = x.z (dot product of two LIVE vectors):",np.isclose(Ic[OFF],x@z))

# --- figure: the three projections
h=np.sqrt(3)/2
fig,ax=plt.subplots(1,2,figsize=(11,5))
pos=lambda i,j:(i+0.5*j, h*j)    # triangular lattice embedding
for i,j,k in nodes:
    ax[0].plot(*pos(i,j),'ko'); ax[0].annotate(f"{i}{j}\nc{k}",pos(i,j),fontsize=7,xytext=(3,3),textcoords='offset points')
for i in range(N): ax[0].plot(*zip(pos(i,0),pos(i,N-1)),'r',lw=3,alpha=.4)
for j in range(N): ax[0].plot(*zip(pos(0,j),pos(N-1,j)),'gold',lw=3,alpha=.5)
for k in range(N):
    pts=[pos(i,j) for i,j,kk in nodes if kk==k]; ax[0].plot(*zip(*pts),'g',lw=3,alpha=.4)
ax[0].set_title("Triple nodes: a_i (red) ∩ b_j (yellow) ∩ c_{i-j+2} (green)"); ax[0].axis('equal'); ax[0].axis('off')
M=np.full((N,N),np.nan)
for i,j,k in nodes: M[i,j]=k
ax[1].imshow(M,cmap='viridis'); ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
for i,j,k in nodes: ax[1].text(j,i,f"c{k}",ha='center',va='center',color='w')
ax[1].set_title("In matrix view: c-lines are the DIAGONALS\n(rows, columns, diagonals = 3 projections)")
plt.tight_layout(); plt.savefig("trigrid.png",dpi=130)
