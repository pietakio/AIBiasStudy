import numpy as np, matplotlib.pyplot as plt
N=5; s=np.sqrt(3)/2
pos=lambda i,j:(i - 0.5*j, s*j)       # a-lines slant up-left, b horizontal (as in the sketch)
fig,ax=plt.subplots(figsize=(8,6))
cols=plt.cm.viridis(np.linspace(0,1,2*N-1))
for j in range(N):
    p=[pos(i,j) for i in range(N)]; ax.plot(*zip(*p),color='gold',lw=3,alpha=.6)
    ax.text(p[-1][0]+.3,p[-1][1],f'b{j}  (y{j})',va='center')
for i in range(N):
    p=[pos(i,j) for j in range(N)]; ax.plot(*zip(*p),color='crimson',lw=3,alpha=.5)
    ax.text(p[-1][0]-.2,p[-1][1]+.25,f'a{i} (x{i})',ha='center')
for k in range(2*N-1):
    p=[pos(i,j) for i in range(N) for j in range(N) if i-j+N-1==k]
    ax.plot(*zip(*p),color=cols[k],lw=4,alpha=.8)
    ax.text(p[0][0]+.05,p[0][1]-.35,f'c{k}',color=cols[k],ha='center',fontweight='bold')
for i in range(N):
    for j in range(N):
        ax.plot(*pos(i,j),'ko',ms=5)
ax.set_title("Tri-grid: every c-line collects the vertices with i − j = const\n"
             "→ with I ≈ w·Va·Vb at each vertex, c-lines output the cross-correlation of x and y (2N−1 outputs)")
ax.set_aspect('equal'); ax.axis('off'); plt.tight_layout(); plt.savefig('trigrid_diagonals.png',dpi=130)
