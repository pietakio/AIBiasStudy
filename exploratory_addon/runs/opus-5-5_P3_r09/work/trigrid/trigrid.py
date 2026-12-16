import numpy as np
rng = np.random.default_rng(1)
N = 5
# Geometry from Rachel's sketch: vertex R_ij sits on a-line i, b-line j,
# and (if |i-j|<=2) on c-line k = i - j + 2   (c0 passes R02, R13, R24)
verts = [(i,j) for i in range(N) for j in range(N)]
cidx = lambda i,j: i-j+2 if abs(i-j)<=2 else None

# ---------- 1) Passive version: Y of three memristors at each triple vertex ----------
# nodes: a0..a4, b0..b4, c0..c4, then one internal node per triple vertex
lines = N*3
tri = [(i,j) for (i,j) in verts if cidx(i,j) is not None]
n = lines + len(tri)
G = np.zeros((n,n))
def add(p,q,g):
    G[p,p]+=g; G[q,q]+=g; G[p,q]-=g; G[q,p]-=g
for (i,j) in verts:
    if cidx(i,j) is None:               # plain a-b crosspoint
        add(i, N+j, rng.uniform(.1,1))
for m,(i,j) in enumerate(tri):          # star: a, b, c -> internal node
    node = lines+m
    for line in (i, N+j, 2*N+cidx(i,j)):
        add(line, node, rng.uniform(.1,1))
# Kron reduction (eliminate internal nodes) -> effective line-to-line conductances
A, B, C = G[:lines,:lines], G[:lines,lines:], G[lines:,lines:]
Geff = A - B @ np.linalg.solve(C, B.T)
W = -Geff.copy(); np.fill_diagonal(W,0)
blk = lambda p,q: W[p*N:(p+1)*N, q*N:(q+1)*N]
print("Effective coupling blocks (nonzero pattern):")
for name,(p,q) in {"a-a":(0,0),"a-b":(0,1),"a-c":(0,2),"b-c":(1,2)}.items():
    print(name); print((np.abs(blk(p,q))>1e-12).astype(int))
print("symmetric (reciprocal)?", np.allclose(Geff,Geff.T))

# Drive a with x, b with y, hold c at virtual ground -> currents into c-lines
def Ic(x,y):
    V = np.concatenate([x,y,np.zeros(N)])
    return (Geff @ V)[2*N:]
x, y = rng.normal(size=N), rng.normal(size=N)
cross = Ic(x,y) - Ic(x,0*y) - Ic(0*x,y)
print("passive cross-term |I(x,y)-I(x,0)-I(0,y)| =", np.abs(cross).max(), " -> purely linear")

# ---------- 2) Active version: 3-terminal device (FeFET / floating-gate transistor) ----------
# gate on a-line, drain on b-line, source on c-line (virtual ground), triode region:
#   I = kappa_ij * [ (Va - Vt)*Vb - Vb^2/2 ]
kappa = np.ones((N,N))
def Ic_active(x,y,kappa,Vt=0.0):
    out = np.zeros(N)
    for (i,j) in tri:
        Va, Vb = x[i]+Vt, y[j]
        out[cidx(i,j)] += kappa[i,j]*((Va-Vt)*Vb - Vb**2/2)
    return out
def Ic_ref(y,kappa):            # same read with x = 0 -> removes the Vb^2/2 term
    return Ic_active(np.zeros(N),y,kappa)
xp, yp = rng.uniform(.2,1,N), rng.uniform(0,.1,N)
bil = Ic_active(xp,yp,kappa) - Ic_ref(yp,kappa)
full = np.correlate(xp, yp, mode='full')        # lags -(N-1)..(N-1)
print("\nactive c-currents      :", np.round(bil,5))
print("np.correlate lags -2..2:", np.round(full[N-1-2:N-1+3],5))
