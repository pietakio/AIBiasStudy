import numpy as np, itertools, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
N,S=5,6
fig=plt.figure(figsize=(11,5))
ax=fig.add_subplot(121,projection='3d')
allp=np.array(list(itertools.product(range(N),repeat=3)))
on=allp.sum(1)==S
ax.scatter(*allp[~on].T,c='lightgray',s=8,alpha=.4)
ax.scatter(*allp[on].T,c='crimson',s=40)
ax.set_xlabel('a index i');ax.set_ylabel('b index j');ax.set_zlabel('c index k')
ax.set_title('Full 5×5×5 tensor (125 cells)\nTri-grid = hexagonal slice i+j+k=6 (19 cells)')
ax.view_init(elev=35,azim=45)
ax2=fig.add_subplot(122)
e=[np.array([1,0]),np.array([-.5,np.sqrt(3)/2]),np.array([-.5,-np.sqrt(3)/2])]
P=np.array([p for p in allp if p.sum()==S])
XY=P@np.array(e)
for fam,col in zip(range(3),['tab:red','gold','tab:green']):
    for v in range(N):
        sel=XY[P[:,fam]==v]
        if len(sel)>1:
            d=sel[np.argsort(sel@np.array([-e[fam][1],e[fam][0]]))]
            ax2.plot(d[:,0],d[:,1],c=col,lw=3,alpha=.7)
ax2.scatter(XY[:,0],XY[:,1],c='k',zorder=3)
for p,(x,y) in zip(P,XY): ax2.annotate(f"{p[0]}{p[1]}{p[2]}",(x,y),fontsize=7,xytext=(3,3),textcoords='offset points')
ax2.set_aspect('equal');ax2.axis('off');ax2.set_title('Same 19 cells seen face-on: your hexagon!\nlabel = (i j k), red=a, yellow=b, green=c')
plt.tight_layout();plt.savefig('trigrid_cube_slice.png',dpi=140)
