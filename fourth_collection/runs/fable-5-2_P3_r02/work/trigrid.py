import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; OFF = (N-1)//2
# Triple points as read off the sketch: R_ij sits on a_i, b_j and c_k with k = i - j + 2
nodes = [(i,j,i-j+OFF) for i in range(N) for j in range(N) if 0 <= i-j+OFF < N]
print("triple points:", len(nodes), " a-b-only crossings:", N*N-len(nodes))

# ---------- Test 1: linear star device (3 memristors meeting at an internal node) ----------
ga,gb,gc = (rng.uniform(0.1,1,(N,N)) for _ in range(3))
# full nodal analysis: unknowns = wires a(0..4) b(5..9) c(10..14) + one internal node per triple point
M = 3*N+len(nodes); L = np.zeros((M,M))
def add(p,q,g): L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
for n,(i,j,k) in enumerate(nodes):
    m = 3*N+n; add(i,m,ga[i,j]); add(N+j,m,gb[i,j]); add(2*N+k,m,gc[i,j])
def solve(fixed, vals):
    free = [x for x in range(M) if x not in fixed]
    V = np.zeros(M); V[fixed]=vals
    V[free] = np.linalg.solve(L[np.ix_(free,free)], -L[np.ix_(free,fixed)]@vals)
    return V, L@V            # node voltages, currents injected at each node
Va = rng.normal(size=N)
# prediction via Y-Delta: three pairwise matrices
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gca=np.zeros((N,N))
for (i,j,k) in nodes:
    s=ga[i,j]+gb[i,j]+gc[i,j]
    Gab[i,j]=ga[i,j]*gb[i,j]/s; Gbc[j,k]=gb[i,j]*gc[i,j]/s; Gca[k,i]=gc[i,j]*ga[i,j]/s
# mode A: drive a, b and c at virtual ground -> two mat-vecs at once
V,I = solve(list(range(3*N)), np.r_[Va,np.zeros(2*N)])
print("mode A  I_b err:", np.abs(-I[N:2*N]-Gab.T@Va).max(), " I_c err:", np.abs(-I[2*N:3*N]-Gca@Va).max())
# mode B: drive a, FLOAT b, c at virtual ground -> skip path + normalised product path
fx = list(range(N))+list(range(2*N,3*N))
V,I = solve(fx, np.r_[Va,np.zeros(N)])
D = np.diag(Gab.sum(0)+Gbc.sum(1))
pred = (Gca + Gbc.T@np.linalg.inv(D)@Gab.T)@Va
print("mode B  I_c err:", np.abs(-I[2*N:3*N]-pred).max())

# ---------- Test 2: multiplicative (gated) device: I = w_ij * Vb_j * Va_i into line c_k ----------
a = rng.normal(size=N); b = rng.normal(size=N)
Ic = np.zeros(N)
for (i,j,k) in nodes: Ic[k] += a[i]*b[j]
full = np.correlate(a,b,"full")          # lags -(N-1)..(N-1)
print("tri-grid c-line currents :", np.round(Ic,4))
print("np.correlate central lags:", np.round(full[N-1-OFF:N+OFF],4))
# with 2N-1 c-lines every a-b crossing becomes a triple point -> all lags
Ic9 = np.zeros(2*N-1)
for i in range(N):
    for j in range(N): Ic9[i-j+N-1]+=a[i]*b[j]
print("9 c-lines == full correlation:", np.allclose(Ic9,full))

# ---------- figure ----------
fig,ax = plt.subplots(1,2,figsize=(12,5.2))
e_b=np.array([1,0]); e_a=np.array([-0.5,np.sqrt(3)/2])   # step along b-line (i+1), along a-line (j+1)
P=lambda i,j: i*e_b + j*e_a
cols=plt.cm.viridis(np.linspace(0,0.95,N))
for i in range(N): ax[0].plot(*zip(P(i,-1.2),P(i,N+.2)),color="#e57373",lw=1.5,zorder=1)
for j in range(N): ax[0].plot(*zip(P(-1.2,j),P(N+.2,j)),color="#e0c030",lw=1.5,zorder=1)
for k in range(N):
    pts=[P(i,j) for (i,j,kk) in nodes if kk==k]; d=(e_a+e_b)
    p0,p1=pts[0]-1.2*d,pts[-1]+1.2*d
    ax[0].plot([p0[0],p1[0]],[p0[1],p1[1]],color=cols[k],lw=3,zorder=2)
    ax[0].text(*(p0-0.35*d),f"c{k}\n(i−j={k-OFF})",ha="center",va="center",fontsize=8,color=cols[k])
for i in range(N):
    for j in range(N):
        tri=0<=i-j+OFF<N
        ax[0].scatter(*P(i,j),s=260,color="k" if tri else "white",edgecolor="k",zorder=3)
        ax[0].text(*P(i,j),f"{i}{j}",color="w" if tri else "k",ha="center",va="center",fontsize=7,zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid indexing: c-lines collect diagonals of R$_{ij}$\n(filled = triple point, open = a–b only)")
lags=np.arange(-(N-1),N)
ax[1].bar(lags,full,color="#cccccc",label="np.correlate(a, b), all lags")
ax[1].plot(np.arange(-OFF,OFF+1),Ic,"o",ms=11,color="#2a788e",label="tri-grid c-line currents (5 c-lines)")
ax[1].plot(lags,Ic9,"x",ms=9,color="#d1495b",label="with 9 c-lines")
ax[1].axhline(0,color="k",lw=.6); ax[1].set_xlabel("lag  i − j"); ax[1].set_ylabel("output current (arb.)")
ax[1].set_title("Gated-node mode: one-shot cross-correlation"); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("trigrid.png",dpi=140)
