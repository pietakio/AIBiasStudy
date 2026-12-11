"""Tri-grid (triangular-lattice) crossbar: geometry and computational model checks."""
import numpy as np, itertools
N = 5
# Geometry: b-lines horizontal (y = b*h); a-lines slope -60deg; c-lines slope +60deg.
# Indices follow the hand-drawing: a increases left->right, b bottom->top, c left->right.
h = np.sqrt(3)/2                      # equilateral lattice, unit line spacing
xa = lambda a, y: a - y/np.sqrt(3)    # a-lines: slope -60 deg
xc = lambda c, y: (c - 2) + y/np.sqrt(3)  # c-lines: slope +60 deg (offset matches drawing)
triples, ab_only = [], []
for a, b in itertools.product(range(N), range(N)):
    y = b*h; x = xa(a, y)
    c = x - xc(0, y)                  # which c-line passes through this a-b crossing
    ci = int(round(c))
    (triples if abs(c-ci) < 1e-9 and 0 <= ci < N else ab_only).append((a, b, ci))
print(f"a-b crossings: {N*N}, triple points: {len(triples)}, a-b-only crossings: {len(ab_only)}")
print("relation check  c = a - b + 2 :", all(c==a-b+2 for a,b,c in triples))
print("with j=4-b, k=4-c:  i+j+k =", {a+(4-b)+(4-c) for a,b,c in triples})
print("a-b-only sites:", [(a,b) for a,b,_ in ab_only])

rng = np.random.default_rng(0)
# ---- Model 1: passive linear junctions (delta of three conductances) ----
gab, gbc, gca = (rng.uniform(1,10,len(triples)) for _ in range(3))
def currents_linear(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for t,(a,b,c) in enumerate(triples):
        Ic[c] += gbc[t]*(Vb[b]-Vc[c]) + gca[t]*(Va[a]-Vc[c])
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
z0 = np.zeros(N)
lhs = currents_linear(x, y, z0)
rhs = currents_linear(x, 0*y, z0) + currents_linear(0*x, y, z0)
print("\nPassive linear: I_c(x,y) == I_c(x,0)+I_c(0,y)?", np.allclose(lhs, rhs),
      "-> superposition holds, no x*y terms")

# ---- Model 2: gated junction, I(a->c) = w * V_a * V_b  (b-line is the gate) ----
w = np.ones(len(triples))
def currents_gated(Va, Vb, w):
    Ic = np.zeros(N)
    for t,(a,b,c) in enumerate(triples):
        Ic[c] += w[t]*Va[a]*Vb[b]
    return Ic
Ic = currents_gated(x, y, w)
# Prediction: with j=4-b, k=4-c: I_c[k] = sum_{a+j=6-k} x_a * y_rev[j]  -> central 5 terms of conv(x, y_rev)
full = np.convolve(x, y[::-1])          # length 9, index n = a + j
pred = np.array([full[6-(4-c)] for c in range(N)])   # n = 6-k = 2+c
print("Gated, uniform w: I_c == central slice of conv(x, reverse(y))?", np.allclose(Ic, pred))
print("  i.e. I_c[c] = sum_a x[a] y[a-c+2]  -> a correlation of two LIVE vectors")

# ---- Model 3: Kron reduction (c-lines floating) yields a matrix product ----
L = np.zeros((3*N,3*N))
def add(i,j,g): L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for t,(a,b,c) in enumerate(triples):
    add(a, N+b, gab[t]); add(N+b, 2*N+c, gbc[t]); add(2*N+c, a, gca[t])
keep, drop = np.arange(2*N), np.arange(2*N,3*N)
Lred = L[np.ix_(keep,keep)] - L[np.ix_(keep,drop)] @ np.linalg.solve(L[np.ix_(drop,drop)], L[np.ix_(drop,keep)])
Gab = np.zeros((N,N)); Gac = np.zeros((N,N)); Gbc = np.zeros((N,N))
for t,(a,b,c) in enumerate(triples): Gab[a,b]+=gab[t]; Gac[a,c]+=gca[t]; Gbc[b,c]+=gbc[t]
Dc = np.diag(Gac.sum(0)+Gbc.sum(0))
pred_ab = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("\nFloating c-lines: effective a-b transconductance == G_ab + G_ac D_c^-1 G_bc^T ?",
      np.allclose(-Lred[:N, N:], pred_ab))
print("Sparsity of each pairwise matrix (1 = device present):")
print((Gab>0).astype(int))
