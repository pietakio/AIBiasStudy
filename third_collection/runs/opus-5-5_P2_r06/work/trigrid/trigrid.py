import numpy as np, itertools, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0); N = 5

# --- 1. Geometry: lines a_i (down-right), b_j (horizontal), c_k (up-right), 60 deg lattice.
# Triple point where a_i, b_j, c_k concur.  From the sketch: (a0,b0,c2), (a0,b2,c0), (a2,b0,c4)
# => k = i - j + 2.
triples = [(i,j,i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
ab_only = [(i,j) for i in range(N) for j in range(N) if not 0 <= i-j+2 < N]
print("triple points:", len(triples), " a-b crossings with no c line:", ab_only)

# --- 2. Passive model: each triple site = delta of 3 two-terminal conductances (ab, bc, ca).
# Lines are nodes; network Laplacian L; drive a and b with voltages, hold c at virtual ground.
idx = {('a',i):i for i in range(N)} | {('b',j):N+j for j in range(N)} | {('c',k):2*N+k for k in range(N)}
L = np.zeros((3*N,3*N)); G = {}
for (i,j,k) in triples:
    for p,q in [(('a',i),('b',j)),(('b',j),('c',k)),(('c',k),('a',i))]:
        g = rng.uniform(1e-6,1e-4); G[(p,q)] = g
        u,v = idx[p],idx[q]; L[u,u]+=g; L[v,v]+=g; L[u,v]-=g; L[v,u]-=g
x, y = rng.uniform(-.2,.2,N), rng.uniform(-.2,.2,N)
V = np.concatenate([x,y,np.zeros(N)])
Ic = -(L@V)[2*N:]                       # current flowing into the grounded c lines
Gac = np.zeros((N,N)); Gbc = np.zeros((N,N))
for (p,q),g in G.items():
    if p[0]=='c' and q[0]=='a': Gac[q[1],p[1]] = g
    if p[0]=='b' and q[0]=='c': Gbc[p[1],q[1]] = g
print("passive: I_c == Gac^T x + Gbc^T y ?", np.allclose(Ic, Gac.T@x + Gbc.T@y))
# Linear in (x,y): superposition check
V2 = np.concatenate([2*x,-y,np.zeros(N)])
print("passive: superposition holds ?", np.allclose(-(L@V2)[2*N:], Gac.T@(2*x) + Gbc.T@(-y)))

# Y (star) device with floating centre node: exactly equivalent to a delta (Y-Delta transform)
ga,gb,gc = rng.uniform(1e-6,1e-4,3); S = ga+gb+gc
xa,yb = .1,-.05; Vs = (ga*xa+gb*yb)/S
print("Y-device: I_c == (ga gc/S) x + (gb gc/S) y ?", np.isclose(gc*Vs, ga*gc/S*xa + gb*gc/S*yb))

# --- 3. Three-terminal (gated) site: a = drain (x), b = gate (y), c = source at virtual ground.
# Linear-region FET / memtransistor:  I = w * K * (Vg - Vth - Vds/2) * Vds
def gated_currents(x, y, W, Vth=0.0, quad=True):
    Ic = np.zeros(N)
    for (i,j,k) in triples:
        Ic[k] += W[i,j]*(y[j]-Vth-(x[i]/2 if quad else 0))*x[i]
    return Ic
W1 = np.ones((N,N))
xs, ys = rng.uniform(0,1,N), rng.uniform(0,1,N)
Ic_ideal = gated_currents(xs, ys, W1, quad=False)
corr = np.array([sum(xs[i]*ys[i+2-k] for i in range(N) if 0<=i+2-k<N) for k in range(N)])
print("gated, uniform weights: I_c[k] == sum_i x_i y_(i+2-k) ?", np.allclose(Ic_ideal, corr))
print("   numpy.correlate(y,x) central lags:", np.allclose(Ic_ideal, np.correlate(ys,xs,'full')[N-1-2:N+2][::-1]))
print("   c_2 is the plain dot product x.y ?", np.isclose(Ic_ideal[2], xs@ys))
# Differential readout removes the Vds^2/2 error: run with +x and -x and take half the difference
Id = (gated_currents(xs,ys,W1) - gated_currents(-xs,ys,W1))/2
print("   differential (+x,-x) readout cancels Vds^2 term ?", np.allclose(Id, corr))

# --- Figure
fig,ax = plt.subplots(figsize=(6,5.5))
P = lambda i,j: np.array([0.5*j + (i - 0) - 0.5*(0), j*np.sqrt(3)/2])  # placeholder overwritten below
def pt(i,j):  # a_i x b_j crossing in 60-degree lattice (a lines go down-right)
    return np.array([i + 0.5*j, j*np.sqrt(3)/2]) * np.array([1,1]) + np.array([-j*1.0,0])
for i in range(N):
    p0,p1 = pt(i,-0.6),pt(i,N-0.4); ax.plot(*zip(p0,p1),c='tab:red',lw=1)
for j in range(N):
    p0,p1 = pt(-0.6,j),pt(N-0.4,j); ax.plot(*zip(p0,p1),c='gold',lw=1)
for k in range(N):
    pts = np.array([pt(i,i+2-k) for i in range(-1,N+1)])
    ax.plot(pts[:,0],pts[:,1],c='tab:green',lw=1); ax.text(*pts[0]-[0.1,0.25],f"c{k}",color='g')
for (i,j,k) in triples:
    ax.plot(*pt(i,j),'ko',ms=6); ax.text(*pt(i,j)+[0.05,0.07],f"{i}{j}{k}",fontsize=7)
for (i,j) in ab_only: ax.plot(*pt(i,j),'o',mfc='w',mec='gray',ms=6)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: filled = triple sites (i,j,k), k = i - j + 2\nopen = a-b crossings with no c line")
plt.savefig("trigrid_lattice.png",dpi=150,bbox_inches='tight')
