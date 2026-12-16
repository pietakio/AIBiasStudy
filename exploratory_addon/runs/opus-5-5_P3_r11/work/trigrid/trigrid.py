import numpy as np, matplotlib.pyplot as plt
N=5; OFF=2
# Triple points in Rachel's sketch: c = a - b + 2  (read off R00->Vc2, R02->Vc0, R20->Vc4)
V=[(a,b,a-b+OFF) for a in range(N) for b in range(N) if 0<=a-b+OFF<N]
print("triple junctions:",len(V))
M=np.zeros((N,N),int)
for a,b,c in V: M[b,a]=1
print("which (b,a) pairs exist:\n",M)

rng=np.random.default_rng(1)
x=rng.normal(size=N)   # a-line voltages
y=rng.normal(size=N)   # c-line voltages

# (1) passive Y-junctions, b-lines at virtual ground -> strictly linear
g=rng.uniform(0.5,2,(len(V),3))
def Ib_passive(x,y):
    I=np.zeros(N)
    for (a,b,c),(ga,gb,gc) in zip(V,g):
        Vn=(ga*x[a]+gc*y[c])/(ga+gb+gc); I[b]+=gb*Vn
    return I
print("passive linear? ",np.allclose(Ib_passive(2*x,2*y),2*Ib_passive(x,y)))

# (2) gated junction (memtransistor-like): G_ab = w*(g0 + beta*V_c)
g0,beta=1.0,0.2
def Ib_gated(x,y,w=1.0):
    I=np.zeros(N)
    for a,b,c in V: I[b]+=w*(g0+beta*y[c])*x[a]
    return I
prod=(Ib_gated(x,y)-Ib_gated(x,0*y))/beta     # remove baseline
ref=np.array([sum(x[a]*y[a-b+OFF] for a in range(N) if 0<=a-b+OFF<N) for b in range(N)])
full=np.correlate(y,x,'full')   # lags -(N-1)..N-1
lags=np.arange(-(N-1),N); want=[full[lags==OFF-b][0] for b in range(N)]
print("b-line outputs      :",np.round(prod,4))
print("numpy cross-corr     :",np.round(want,4))

# (3) quarter-square route with a square-law two-terminal device
def Ib_sq(x,y,s=+1):
    I=np.zeros(N)
    for a,b,c in V: I[b]+=((x[a]+s*y[c])/2)**2
    return I
print("quarter-square route :",np.round(Ib_sq(x,y,+1)-Ib_sq(x,y,-1),4))

# picture
fig,ax=plt.subplots(1,2,figsize=(11,5))
e1=np.array([1,0]); e2=np.array([.5,np.sqrt(3)/2])
P={v:(v[0]-v[1]*0)*e1+v[1]*e2 for v in V}
P={ (a,b,c): a*e1 + b*(e2-e1) for a,b,c in V}
for a,b,c in V:
    p=P[(a,b,c)]; ax[0].plot(*p,'ko')
    ax[0].text(p[0]+.05,p[1]+.05,f"{a}{b}{c}",fontsize=8)
for k,col,fam in [(0,'r','a'),(1,'gold','b'),(2,'g','c')]:
    for i in range(N):
        pts=np.array([P[v] for v in V if v[k]==i])
        if len(pts)>1: ax[0].plot(pts[:,0],pts[:,1],color=col,lw=2,alpha=.6)
ax[0].set_title("19 triple junctions (label = a b c), c = a-b+2"); ax[0].set_aspect('equal'); ax[0].axis('off')
ax[1].bar(np.arange(N)-.2,prod,.4,label='tri-grid b-line currents')
ax[1].bar(np.arange(N)+.2,want,.4,label='numpy correlate')
ax[1].set_xlabel('b-line index (lag = 2-b)'); ax[1].legend(); ax[1].set_title("Gated tri-grid = cross-correlator")
plt.tight_layout(); plt.savefig('trigrid.png',dpi=130)
