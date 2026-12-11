import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
n=5; m=2
cols = plt.cm.viridis(np.linspace(0.05,0.95,n))
def pos(i,j):  # a index i shifts right along b-line; b index j shifts up-right (matches the drawing)
    return np.array([i + 0.5*j, (np.sqrt(3)/2)*j])
fig,(ax,ax2)=plt.subplots(1,2,figsize=(13,6))
ext=0.9
for i in range(n):   # a-lines (red): fixed i, j varies
    p0,p1=pos(i,-ext),pos(i,n-1+ext); ax.plot(*zip(p0,p1),color="#e0506a",lw=2,zorder=1)
    ax.text(*pos(i,n-1+ext+0.25),f"$V_{{a{i}}}$",color="#e0506a",ha="center",fontsize=11)
for j in range(n):   # b-lines (gold): fixed j
    p0,p1=pos(-ext,j),pos(n-1+ext,j); ax.plot(*zip(p0,p1),color="#d4a800",lw=2,zorder=1)
    ax.text(*pos(n-1+ext+0.3,j),f"$V_{{b{j}}}$",color="#b08c00",va="center",fontsize=11)
for k in range(n):   # c-lines: i-j = k-m
    pts=[pos(i,i-(k-m)) for i in np.linspace(-1.2,n+0.2,2)]
    ii=[i for i in range(n) if 0<=i-(k-m)<n]
    p0=pos(ii[0]-ext,ii[0]-ext-(k-m)); p1=pos(ii[-1]+ext,ii[-1]+ext-(k-m))
    ax.plot(*zip(p0,p1),color=cols[k],lw=3,zorder=2)
    ax.text(*(p0+np.array([-0.15,-0.25])),f"$V_{{c{k}}}$",color=cols[k],ha="center",fontsize=11)
for i in range(n):
    for j in range(n):
        k=i-j+m; p=pos(i,j)
        if 0<=k<n:
            ax.scatter(*p,s=330,color=cols[k],edgecolor="k",zorder=3)
            ax.text(*p,f"{i}{j}",ha="center",va="center",fontsize=8,color="w" if k<3 else "k",zorder=4)
        else:
            ax.scatter(*p,s=120,facecolor="w",edgecolor="gray",zorder=3)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: node $R_{ij}$ sits on c-line $k=i-j+2$\n(19 triple points; 6 open a–b crossings have no c-line)",fontsize=11)
M=np.full((n,n),np.nan)
for i in range(n):
    for j in range(n):
        if 0<=i-j+m<n: M[i,j]=i-j+m
ax2.imshow(M,cmap="viridis",vmin=-0.2,vmax=4.2)
for i in range(n):
    for j in range(n):
        k=i-j+m
        ax2.text(j,i,f"$R_{{{i}{j}}}$"+(f"\nc{k}" if 0<=k<n else ""),ha="center",va="center",
                 color=("w" if 0<=k<3 else "k"),fontsize=10)
ax2.set_xticks(range(n)); ax2.set_yticks(range(n))
ax2.set_xticklabels([f"b{j}" for j in range(n)]); ax2.set_yticklabels([f"a{i}" for i in range(n)])
ax2.set_title("Same thing as a matrix: the third wire family\nruns along the diagonals of a banded matrix",fontsize=11)
plt.tight_layout(); plt.savefig("trigrid_structure.png",dpi=130)
