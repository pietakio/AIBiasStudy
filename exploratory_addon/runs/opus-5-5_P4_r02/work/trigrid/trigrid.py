import numpy as np, matplotlib.pyplot as plt
N=5
# Rachel's indexing: R_ij at a_i x b_j; c line through it has k = i - j + 2
verts=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("vertices in hexagon:",len(verts))
M=np.zeros((N,N),int)
for i,j,k in verts: M[j,i]=k+1
print("c-line index (+1) over the a-b crossbar (rows=b_j, cols=a_i); 0 = no c line:\n",M[::-1])

# --- Model 1: passive Y-star at each vertex (3 memristive arms to a center node)
rng=np.random.default_rng(0)
ga,gb,gc=[rng.uniform(0.1,1,len(verts)) for _ in range(3)]
# Kron-reduce each star -> Delta conductances: g_xy = g_x g_y / (g_a+g_b+g_c)
S=ga+gb+gc
Gab=np.zeros((N,N));Gbc=np.zeros((N,N));Gac=np.zeros((N,N))
for n,(i,j,k) in enumerate(verts):
    Gab[i,j]=ga[n]*gb[n]/S[n]; Gbc[j,k]=gb[n]*gc[n]/S[n]; Gac[i,k]=ga[n]*gc[n]/S[n]
# c lines at virtual ground, drive a and b: output is linear
x=rng.normal(size=N); y=rng.normal(size=N)
Ic=Gac.T@x+Gbc.T@y
print("\nPassive Y-star, c at virtual ground: I_c = Gac^T Va + Gbc^T Vb  (just linear):",np.round(Ic,3))

# --- Model 2: gated vertex (memtransistor-like): a->b channel, c line is the gate
# I into b_j = sum_i w_ij * z_k * x_i  with k = i-j+2   (linear-gate approximation)
w=np.ones((N,N))
z=rng.normal(size=N)
Ib=np.zeros(N)
for i,j,k in verts: Ib[j]+=w[i,j]*z[k]*x[i]
# compare to cross-correlation of x and z
corr=np.array([sum(x[i]*z[i-j+2] for i in range(N) if 0<=i-j+2<N) for j in range(N)])
print("\nGated tri-grid, b outputs:",np.round(Ib,4))
print("cross-correlation x*z    :",np.round(corr,4), " match:",np.allclose(Ib,corr))

# Model 2b: products formed at vertices, summed on c lines -> convolution-like
Ic2=np.zeros(N)
for i,j,k in verts: Ic2[k]+=x[i]*y[j]
ref=np.array([sum(x[i]*y[j] for i in range(N) for j in range(N) if i-j+2==k) for k in range(N)])
print("\nProducts summed on c lines (lag k-2 correlation of x,y):",np.allclose(Ic2,ref))

# figure: crossbar view with c-diagonals
fig,ax=plt.subplots(1,2,figsize=(11,5))
cols=plt.cm.viridis(np.linspace(0,1,N))
for i in range(N):
    for j in range(N):
        k=i-j+2
        ax[0].plot(i,j,'o',ms=14,color=cols[k] if 0<=k<N else 'lightgrey')
        ax[0].text(i,j,f"R{i}{j}",ha='center',va='center',fontsize=7,color='w' if 0<=k<N else 'k')
ax[0].set_xlabel("a_i"); ax[0].set_ylabel("b_j")
ax[0].set_title("Same lattice, sheared to a square crossbar:\nc-lines are the DIAGONALS (colour = c index)")
ax[0].set_aspect('equal')
# triangular view
for i,j,k in verts:
    X=i-0.5*j; Y=j*np.sqrt(3)/2   # shear back
    ax[1].plot(X,Y,'o',ms=16,color=cols[k]); ax[1].text(X,Y,f"{i}{j}{k}",ha='center',va='center',fontsize=7,color='w')
ax[1].set_title("Triangular view: (i, j, k) with k = i - j + 2\n(the hexagon = band |i-j| <= 2)")
ax[1].set_aspect('equal'); ax[1].axis('off')
plt.tight_layout(); plt.savefig("trigrid_views.png",dpi=130)
