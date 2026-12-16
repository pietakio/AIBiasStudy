"""
Tri-grid analysis. Vertex (i,j) = crossing of a-line i and b-line j.
c-line through it: k = i - j + (N-1)  (matches the drawing: c2 passes R00,R11,R22,...)
Drawing = N=5 with only the |i-j|<=2 c-lines present (19 triple vertices, a hexagon).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
def verts(N, maxlag=None):
    return [(i, j, i-j+N-1) for i in range(N) for j in range(N)
            if maxlag is None or abs(i-j) <= maxlag]

# ---------- 1. Linear passive 'star' vertices: full nodal solve ----------
def solve_star(N, V, g, floating=()):
    """V: dict line->voltage for clamped lines; g: dict vertex->(ga,gb,gc).
    Lines in `floating` are left open. Returns currents drawn from clamped lines."""
    lines = [('a',i) for i in range(N)]+[('b',j) for j in range(N)]+[('c',k) for k in range(2*N-1)]
    vs = list(g)
    nodes = lines + [('x',v) for v in vs]          # x = floating star centre
    idx = {n:t for t,n in enumerate(nodes)}
    L = np.zeros((len(nodes),)*2)
    def add(p,q,G):
        p,q = idx[p],idx[q]; L[p,p]+=G; L[q,q]+=G; L[p,q]-=G; L[q,p]-=G
    for (i,j,k),(ga,gb,gc) in g.items():
        add(('a',i),('x',(i,j,k)),ga); add(('b',j),('x',(i,j,k)),gb); add(('c',k),('x',(i,j,k)),gc)
    clamped = [n for n in lines if n not in floating and n in V]
    C = [idx[n] for n in clamped]; F = [t for t in range(len(nodes)) if t not in C]
    Vc = np.array([V[n] for n in clamped])
    LFF = L[np.ix_(F,F)] + 1e-15*np.eye(len(F))  # tiny reg for unused lines
    VF = -np.linalg.solve(LFF, L[np.ix_(F,C)] @ Vc)
    I = L[np.ix_(C,C)] @ Vc + L[np.ix_(C,F)] @ VF
    return dict(zip(clamped, I))

vs = verts(N, maxlag=2)
g = {v: tuple(rng.uniform(0.1,1,3)) for v in vs}
V = {('a',i): rng.uniform(-1,1) for i in range(N)}
V.update({('b',j): 0.0 for j in range(N)}); V.update({('c',k): 0.0 for k in range(2*N-1)})
I = solve_star(N, V, g)
# star -> delta: G_ab = ga*gb/S  -> b-line current should be plain crossbar MVM with G_ab
Gab = np.zeros((N,N))
for (i,j,k),(ga,gb,gc) in g.items(): Gab[i,j] = ga*gb/(ga+gb+gc)
Ib_pred = -np.array([sum(Gab[i,j]*V[('a',i)] for i in range(N)) for j in range(N)])
Ib = np.array([I[('b',j)] for j in range(N)])
print("1) clamped linear tri-grid == ordinary crossbar with G_ab=ga*gb/S:",
      np.allclose(Ib, Ib_pred))

# ---------- 2. Float the c-layer: Kron reduction / Schur complement ----------
floating = {('c',k) for k in range(2*N-1)}
I2 = solve_star(N, V, g, floating)
Gac = np.zeros((N,2*N-1)); Gbc = np.zeros((N,2*N-1))
for (i,j,k),(ga,gb,gc) in g.items():
    S=ga+gb+gc; Gac[i,k]=ga*gc/S; Gbc[j,k]=gb*gc/S
# Laplacian restricted to a,b after eliminating c-lines (c-lines only couple via vertices)
def lap_block():
    n=N+N+2*N-1; L=np.zeros((n,n))
    def add(p,q,G): L[p,p]+=G;L[q,q]+=G;L[p,q]-=G;L[q,p]-=G
    for i in range(N):
        for j in range(N): add(i,N+j,Gab[i,j])
        for k in range(2*N-1): add(i,2*N+k,Gac[i,k])
    for j in range(N):
        for k in range(2*N-1): add(N+j,2*N+k,Gbc[j,k])
    return L
L = lap_block(); A=list(range(2*N)); Cc=[t for t in range(2*N,3*N-1+N) if L[t,t]>0]
Leff = L[np.ix_(A,A)] - L[np.ix_(A,Cc)] @ np.linalg.solve(L[np.ix_(Cc,Cc)], L[np.ix_(Cc,A)])
Va = np.array([V[('a',i)] for i in range(N)])
Ib_kron = (Leff @ np.r_[Va, np.zeros(N)])[N:]
print("2) floating c-layer == Schur complement G_ab + G_ac D^-1 G_bc^T:",
      np.allclose(Ib_kron, [I2[('b',j)] for j in range(N)]))

# ---------- 3. Multiplicative 3-terminal vertex (memtransistor, triode) ----------
# gate on a-line (x), drain on b-line (z, driven), source on c-line (virtual ground)
# I_vertex = w_ij * (V_a - Vth) * (V_b - V_c)   (gate draws no current)
def trigrid_mult(x, z, w, Vth=0.0, maxlag=None):
    Ic = np.zeros(2*N-1); Ib = np.zeros(N)
    for (i,j,k) in verts(N, maxlag):
        cur = w[i,j]*(x[i]-Vth)*(z[j]-0.0)
        Ic[k] += cur; Ib[j] += cur
    return Ic, Ib
x = rng.uniform(0,1,N); z = rng.uniform(0,1,N); w = np.ones((N,N))
Ic, Ib = trigrid_mult(x, z, w)
print("3a) c-line currents == full cross-correlation of x,z:",
      np.allclose(Ic, np.correlate(x, z, 'full')))
print("3b) c-line currents (reverse z order) == convolution / polynomial product:",
      np.allclose(trigrid_mult(x, z[::-1], w)[0], np.convolve(x, z)))
w = rng.uniform(0.2,1,(N,N))
Ic, Ib = trigrid_mult(x, z, w)
print("3c) simultaneously b-line currents == z * (W^T x)  (gated MVM):",
      np.allclose(Ib, z*(w.T@x)))
Ic_hex,_ = trigrid_mult(x, z, np.ones((N,N)), maxlag=2)
print("3d) your 19-vertex hexagon gives lags -2..2 only:", np.round(Ic_hex,3),
      "\n    vs full correlation          :", np.round(np.correlate(x,z,'full'),3))
