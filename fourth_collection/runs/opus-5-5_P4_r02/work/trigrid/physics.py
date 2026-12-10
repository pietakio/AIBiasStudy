import numpy as np
rng=np.random.default_rng(1); N=5
V=[(a,b,a-b+2) for a in range(N) for b in range(N) if abs(a-b)<=2]

# ---------- Mode A: passive, 3 two-terminal memristors per vertex (delta) ----------
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gac=np.zeros((N,N))
for a,b,c in V:
    Gab[a,b],Gbc[b,c],Gac[a,c]=rng.uniform(.1,1,3)
# nodes: a0..a4, b0..b4, c0..c4 ; build Laplacian
L=np.zeros((15,15))
def add(i,j,g): L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for a,b,c in V:
    add(a,5+b,Gab[a,b]); add(5+b,10+c,Gbc[b,c]); add(a,10+c,Gac[a,c])

# Drive a, hold b at virtual ground, let c FLOAT. Solve KCL on c nodes.
x=rng.uniform(-1,1,N)
Vn=np.zeros(15); Vn[:5]=x
cc=np.arange(10,15)
Vn[cc]=np.linalg.solve(L[np.ix_(cc,cc)], -L[np.ix_(cc,range(5))]@x)
Ib_sim=-(L@Vn)[5:10]                      # current flowing out of b into the TIAs
Dc=L[np.ix_(cc,cc)].diagonal()
Ib_theory=(Gab.T + Gbc@np.diag(1/Dc)@Gac.T)@x   # direct + two-hop (a->c->b) path
print("Floating-c (Kron reduction) check:", np.allclose(Ib_sim,Ib_theory))
print("  direct term   :",np.round(Gab.T@x,3))
print("  two-hop term  :",np.round((Gbc@np.diag(1/Dc)@Gac.T)@x,3))

# ---------- Mode B: 3-terminal gated device per vertex (memtransistor-like) ----------
# triode: I_ab = W_ab * Vgate * (Va - Vb); gate = c line (draws no DC current)
W=np.zeros((N,N))
for a,b,c in V: W[a,b]=rng.uniform(.5,1)
x=rng.uniform(-1,1,N)       # signal on a-lines
h=rng.uniform(0,1,N)        # kernel taps on c-lines (as VOLTAGES, rewritable instantly)
Ib=np.zeros(N)
for a,b,c in V: Ib[b]+=W[a,b]*h[c]*x[a]
# with uniform W this is exactly a correlation  y[b] = sum_a x[a] h[a-b+2]
Wu=np.ones((N,N)); Iu=np.zeros(N)
for a,b,c in V: Iu[b]+=h[c]*x[a]
ref=np.array([sum(x[a]*h[a-b+2] for a in range(N) if 0<=a-b+2<N) for b in range(N)])
print("Uniform-W gated tri-grid == correlation of x with kernel h:", np.allclose(Iu,ref))
print("  (same as np.correlate 'same'):", np.allclose(Iu, np.correlate(x,h,'same')))
