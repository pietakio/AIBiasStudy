import numpy as np
rng = np.random.default_rng(0)
N = 5; OFF = 2                     # site exists iff a = b + c - OFF, all indices in 0..N-1
sites = [(a,b,c) for b in range(N) for c in range(N) for a in [b+c-OFF] if 0<=a<N]
print("sites:", len(sites), "(hexagon side 3 -> 19; full 5x5 crossbar -> 25)")

# ---- 1. Passive Y-node per site: 3 arm conductances to an internal node ----
idx = {('a',i):i for i in range(N)}; idx.update({('b',i):N+i for i in range(N)}); idx.update({('c',i):2*N+i for i in range(N)})
M = 3*N + len(sites); L = np.zeros((M,M))
def add(i,j,g): L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for s,(a,b,c) in enumerate(sites):
    n = 3*N+s
    for fam,k in (('a',a),('b',b),('c',c)): add(idx[(fam,k)], n, rng.uniform(1,10))
ext = np.arange(3*N); intn = np.arange(3*N, M)
# Kron-reduce internal nodes -> effective line-to-line conductance matrix
Leff = L[np.ix_(ext,ext)] - L[np.ix_(ext,intn)] @ np.linalg.solve(L[np.ix_(intn,intn)], L[np.ix_(intn,ext)])
print("passive: reduced matrix symmetric (reciprocal)?", np.allclose(Leff, Leff.T))
Gab = -Leff[:N, N:2*N]
print("passive: a-b coupling sparsity pattern (banded, 19/25):\n", (np.abs(Gab)>1e-12).astype(int))
# superposition check: response to (Vb,Vc) = response to Vb + response to Vc  -> no product terms
def Ia(Vb,Vc):
    V = np.concatenate([np.zeros(N), Vb, Vc]); return (Leff@V)[:N]
Vb, Vc = rng.normal(size=N), rng.normal(size=N)
print("passive: linear superposition holds?", np.allclose(Ia(Vb,Vc), Ia(Vb,0*Vc)+Ia(0*Vb,Vc)))

# ---- 2. Float the c-lines: Schur complement gives an in-situ matrix-product term ----
a_, b_, c_ = range(N), range(N,2*N), range(2*N,3*N)
ab = list(a_)+list(b_)
Lfl = Leff[np.ix_(ab,ab)] - Leff[np.ix_(ab,c_)] @ np.linalg.solve(Leff[np.ix_(c_,c_)], Leff[np.ix_(c_,ab)])
Gac, Gbc = -Leff[:N,2*N:], -Leff[N:2*N,2*N:]
Dc = np.diag(np.diag(Leff[2*N:,2*N:]))
print("floating c: G_eff(a,b) == G_ab + G_ac Dc^-1 G_bc^T ?",
      np.allclose(-Lfl[:N,N:], Gab + Gac @ np.linalg.solve(Dc, Gbc.T)))

# ---- 3. Gated (3-terminal) site: I_ab = g * Vc * (Vb - Va), a-lines at virtual ground ----
def gated(Vb, Vc, g=1.0):
    Ia = np.zeros(N)
    for a,b,c in sites: Ia[a] += g*Vc[c]*Vb[b]
    return Ia
x, y = rng.normal(size=N), rng.normal(size=N)
full = np.convolve(x, y)                 # degrees 0..8
print("gated: a-line currents == polynomial-product coeffs of degree 2..6 ?",
      np.allclose(gated(x,y), full[OFF:OFF+N]))
