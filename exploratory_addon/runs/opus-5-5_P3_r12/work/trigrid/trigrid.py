import numpy as np
rng = np.random.default_rng(1)
n = 5
# Triple-intersection sites in Rachel's hexagon: c = a - b + 2, valid if 0<=c<n
sites = [(a, b, a-b+2) for a in range(n) for b in range(n) if 0 <= a-b+2 < n]
print("number of triple sites:", len(sites))   # hexagonal number

# ---------- Test 1: linear 'delta' cell (3 memristors per site: ab, bc, ca) ----------
Gab = np.zeros((n,n)); Gbc = np.zeros((n,n)); Gac = np.zeros((n,n))
for a,b,c in sites:
    Gab[a,b], Gbc[b,c], Gac[a,c] = rng.uniform(1e-6, 1e-4, 3)
print("\nG_ab support (banded!):\n", (Gab>0).astype(int))

# Drive a-lines with x, hold b-lines at 0 V (virtual ground), let c-lines FLOAT.
x = rng.uniform(-0.2, 0.2, n)
# KCL on each floating c-line: sum_a Gac(xa - Vc) + sum_b Gbc(0 - Vc) = 0
D = Gac.sum(0) + Gbc.sum(0)
Vc = (Gac.T @ x) / D
I_b_circuit = Gab.T @ x + Gbc @ Vc                       # current into each grounded b-line
I_b_formula = (Gab.T + Gbc @ np.diag(1/D) @ Gac.T) @ x  # Kron reduction / Schur complement
print("\nfloating c-lines -> effective matrix  Gab^T + Gbc D^-1 Gac^T  (a matrix PRODUCT)")
print("circuit :", I_b_circuit)
print("formula :", I_b_formula)
# full nodal solve as an independent check
N = 3*n; Y = np.zeros((N,N))
idx = lambda fam,i: {'a':0,'b':n,'c':2*n}[fam]+i
def add(p,q,g):
    Y[p,p]+=g; Y[q,q]+=g; Y[p,q]-=g; Y[q,p]-=g
for a,b,c in sites:
    add(idx('a',a),idx('b',b),Gab[a,b]); add(idx('b',b),idx('c',c),Gbc[b,c]); add(idx('a',a),idx('c',c),Gac[a,c])
fixed = list(range(2*n)); free = list(range(2*n,3*n))
Vfix = np.r_[x, np.zeros(n)]
Vfree = np.linalg.solve(Y[np.ix_(free,free)], -Y[np.ix_(free,fixed)] @ Vfix)
V = np.r_[Vfix, Vfree]; I = Y @ V
print("nodal   :", -I[n:2*n], " (sign: current flowing OUT into the virtual ground)")

# ---------- Test 2: multiplicative cell  I_c += W_ab * V_a * V_b ----------
x = rng.uniform(0,1,n); y = rng.uniform(0,1,n)
W = np.zeros((n,n))
for a,b,c in sites: W[a,b] = 1.0
Ic = np.zeros(n)
for a,b,c in sites: Ic[c] += W[a,b]*x[a]*y[b]
full = np.correlate(x, y, mode='full')   # lags -(n-1)..(n-1)
print("\nmultiplicative cell, uniform weights:")
print("c-line currents      :", Ic)
print("np.correlate lags -2..2:", full[n-1-2:n-1+3])
