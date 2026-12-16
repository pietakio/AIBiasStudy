import numpy as np, matplotlib.pyplot as plt
N=5
# Geometry read off Rachel's sketch: a_i crosses b_j at R_ij; c-line through it is k = i - j + 2
V=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple-junction vertices:",len(V))
# check: any two families meet at most once
from collections import Counter
for name,f in [("a-b",lambda v:(v[0],v[1])),("a-c",lambda v:(v[0],v[2])),("b-c",lambda v:(v[1],v[2]))]:
    print(name,"max meetings per pair:",max(Counter(map(f,V)).values()))

rng=np.random.default_rng(1)
# --- Model 1: passive star (Y) of 3 conductances per vertex, all lines clamped (c at virtual ground)
g=rng.uniform(0.2,1,(len(V),3))
def Ic_passive(Va,Vb,Vc=np.zeros(N)):
    I=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in zip(V,g):
        vn=(ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        I[k]+=gc*(vn-Vc[k])
    return I
x,y=rng.normal(size=N),rng.normal(size=N)
lin=Ic_passive(x,y)-Ic_passive(x,0*y)-Ic_passive(0*x,y)
print("passive: I(x,y)-I(x,0)-I(0,y) =",np.abs(lin).max(),"-> purely additive/linear, no x*y term")

# --- Model 2: 3-terminal memtransistor at each vertex: drain=a, gate=b, source=c (virtual gnd)
# triode: I = K*((Vg-Vth)*Vd - Vd^2/2); Vg = Vth + y_j, Vd = x_i ; differential (+x,-x) kills x^2 term
K=np.ones(len(V))
def Ic_mt(Va,Vb):
    I=np.zeros(N)
    for (i,j,k),Kij in zip(V,K):
        I[k]+=Kij*(Vb[j]*Va[i]-Va[i]**2/2)
    return I
z=(Ic_mt(x,y)-Ic_mt(-x,y))/2
# expected: z_k = sum_{i-j=k-2} x_i y_j  -> cross-correlation lags -2..2
ref=np.correlate(x,y,'full')[N-1-2:N-1+3]
print("memtransistor c-line outputs:",np.round(z,4))
print("np.correlate lags -2..2     :",np.round(ref,4))

# --- figure
fig,ax=plt.subplots(1,2,figsize=(12,5.5))
s3=np.sqrt(3)/2
P={v:(v[0]-0.5*v[1], s3*v[1]) for v in V}
cols=plt.cm.viridis(np.linspace(0,1,N))
for v,(px,py) in P.items():
    ax[0].plot(px,py,'o',ms=22,color=cols[v[2]],alpha=.8)
    ax[0].text(px,py,f"{v[0]}{v[1]}\nc{v[2]}",ha='center',va='center',fontsize=7,color='w')
ax[0].set_title("Rachel's hexagon: 19 triple junctions\ncolor = which c-line (k = i - j + 2)")
ax[0].set_aspect('equal');ax[0].axis('off')
M=np.full((N,N),np.nan)
for i,j,k in V: M[j,i]=k
ax[1].imshow(M,origin='lower',cmap='viridis')
for i,j,k in V: ax[1].text(i,j,f"c{k}",ha='center',va='center',color='w')
ax[1].set_xlabel("a-line i (input x)");ax[1].set_ylabel("b-line j (input y)")
ax[1].set_title("Same thing as a matrix: each c-line\ncollects one DIAGONAL  -> Toeplitz / correlation")
plt.tight_layout();plt.savefig("trigrid.png",dpi=130)
