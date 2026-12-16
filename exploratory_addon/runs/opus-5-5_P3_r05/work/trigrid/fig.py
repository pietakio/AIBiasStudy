import numpy as np, matplotlib.pyplot as plt
N=5; J=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
cols=plt.cm.viridis(np.linspace(0,.9,N))
fig,ax=plt.subplots(1,2,figsize=(11,5))
# left: sketch-like geometry (a-lines slant down-right, b horizontal)
pos=lambda i,j:(i+0.5*(-j)*-1+ -0.0, j*np.sqrt(3)/2)  # sheared lattice
P={ (i,j):np.array([i+0.5*j - 1.0*j, j*np.sqrt(3)/2]) for i in range(N) for j in range(N)}
P={(i,j):np.array([i+0.5*j,j*np.sqrt(3)/2]) for i in range(N) for j in range(N)}
for i in range(N): ax[0].plot(*np.array([P[i,0],P[i,N-1]]).T,color='salmon',lw=2)
for j in range(N): ax[0].plot(*np.array([P[0,j],P[N-1,j]]).T,color='gold',lw=2)
for i in range(N):
  for j in range(N):
    if (i,j,i-j+2) in J: ax[0].scatter(*P[i,j],s=160,color=cols[i-j+2],zorder=3,ec='k')
    else: ax[0].scatter(*P[i,j],s=60,color='w',ec='gray',zorder=3)
    ax[0].text(*(P[i,j]+[.08,.12]),f"R{i}{j}",fontsize=7)
ax[0].set_title("a-lines (red) x b-lines (yellow); dot colour = which c-line\nhollow = Rachel's 6 corner crossings with no c-line")
ax[0].set_aspect('equal'); ax[0].axis('off')
M=np.full((N,N),np.nan)
for i,j,k in J: M[j,i]=k
ax[1].imshow(M,cmap='viridis',vmin=0,vmax=N-1/0.9*0+4.4)
for i,j,k in J: ax[1].text(i,j,f"c{k}",ha='center',va='center',color='w')
ax[1].set_xlabel("a-line i (input)"); ax[1].set_ylabel("b-line j (output)")
ax[1].set_title("Same junctions as a matrix: every c-line is a DIAGONAL\n-> c-line voltages = Toeplitz / convolution kernel taps")
plt.tight_layout(); plt.savefig("trigrid_diagonals.png",dpi=130)
