import numpy as np, itertools
n = 5
# Richard's drawing: junction (a,b) labelled R_ab, and c-line index c = a - b + 2
pts = [(a,b,a-b+2) for a in range(n) for b in range(n) if 0 <= a-b+2 < n]
print("triple junctions:", len(pts))
# same set as the central slice of the 5x5x5 cube perpendicular to (1,1,1), with b' = 4-b
cube_slice = {(4-ap,b,c) for ap,b,c in itertools.product(range(n),repeat=3) if ap+b+c==6}
print("equals central cube slice (4-a)+b+c=6:", set(pts)==cube_slice)
# Banded structure of each pairwise matrix
for name,(i,j) in {"A-B":(0,1),"A-C":(0,2),"B-C":(1,2)}.items():
    M = np.zeros((n,n),int)
    for p in pts: M[p[i],p[j]] = 1
    print(name, "\n", M)

# ---- 1) Linear (ohmic) Y-junctions: full nodal analysis ----
rng = np.random.default_rng(0)
lines = [("A",k) for k in range(n)]+[("B",k) for k in range(n)]+[("C",k) for k in range(n)]
idx = {l:i for i,l in enumerate(lines)}
N = len(lines)+len(pts)            # wires + one internal node per junction
Gm = np.zeros((N,N))
g = rng.uniform(0.5,2,(len(pts),3))
for k,(a,b,c) in enumerate(pts):
    centre = len(lines)+k
    for fam,wire,gg in zip("ABC",(a,b,c),g[k]):
        u = idx[(fam,wire)]
        Gm[u,u]+=gg; Gm[centre,centre]+=gg; Gm[u,centre]-=gg; Gm[centre,u]-=gg
def solve(VA,VB,VC):
    V = np.concatenate([VA,VB,VC]); W = len(lines)
    # internal nodes float; wires driven
    Gii = Gm[W:,W:]; Giw = Gm[W:,:W]
    Vi = -np.linalg.solve(Gii, Giw@V)
    I = Gm[:W,:W]@V + Gm[:W,W:]@Vi    # current injected into each wire
    return I
x,y = rng.normal(size=n), rng.normal(size=n)
z0 = np.zeros(n)
I_both = solve(x,y,z0)[2*n:]; I_x = solve(x,z0,z0)[2*n:]; I_y = solve(z0,y,z0)[2*n:]
print("\nOhmic Y-junctions: C-current(x,y) == C(x,0)+C(0,y)?  ",
      np.allclose(I_both, I_x+I_y), "-> purely linear, no x*y term")

# ---- 2) Multiplicative (gated) junctions: trilinear form on the lattice ----
def T(x,y,z,w=None):
    w = np.ones(len(pts)) if w is None else w
    return sum(wk*x[a]*y[b]*z[c] for wk,(a,b,c) in zip(w,pts))
def out(role, u, v, w=None, m=2*n-1):
    # output current on one family = partial derivative of T wrt that family's voltages
    o = np.zeros(n)
    w = np.ones(len(pts)) if w is None else w
    for wk,(a,b,c) in zip(w,pts):
        if role=="C": o[c]+=wk*u[a]*v[b]
        if role=="B": o[b]+=wk*u[a]*v[c]
        if role=="A": o[a]+=wk*u[b]*v[c]
    return o
# On a full parallelogram (all n x n A-B crossings -> 2n-1 C lines) uniform weights give exact correlation
def full_C(x,y):
    o = np.zeros(2*n-1)
    for a in range(n):
        for b in range(n): o[a-b+n-1] += x[a]*y[b]
    return o
print("Full parallelogram, C outputs == np.correlate(x,y,'full'):",
      np.allclose(full_C(x,y), np.correlate(x,y,'full')))
# Role rotation = the three partial derivatives (forward / input-grad / weight-grad)
z = rng.normal(size=n); eps=1e-6
for role,(u,v),vec,slot in [("C",(x,y),z,2),("B",(x,z),y,1),("A",(y,z),x,0)]:
    num = np.array([(T(*[ (vv+eps*np.eye(n)[i]) if s==slot else vv for s,vv in enumerate((x,y,z))])-T(x,y,z))/eps for i in range(n)])
    print(f"output on {role} == dT/d{role}:", np.allclose(out(role,u,v),num,atol=1e-4))
