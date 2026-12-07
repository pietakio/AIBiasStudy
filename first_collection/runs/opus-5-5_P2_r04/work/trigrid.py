"""Nodal analysis of a 3-family (triangular) crossbar, n lines per family.
Triple points: (a,b) with c = a - b + (n-1)//2 in [0, n-1]  (hexagonal patch, as sketched).
Device model A: three pairwise two-terminal devices per triple point (a-b, b-c, a-c).
Device model B: star (Y) device with one internal node per triple point."""
import numpy as np
rng = np.random.default_rng(0)
n = 5; k = (n - 1)//2
pts = [(a, b, a - b + k) for a in range(n) for b in range(n) if 0 <= a - b + k < n]
print(f"n={n}: triple points = {len(pts)}  (rectangular n x n crossbar: {n*n})")

def solve(Gnet, nN, driven, Vd, grounded):
    """Gnet: list of (i,j,g). Returns currents into grounded nodes; other nodes float."""
    L = np.zeros((nN, nN))
    for i, j, g in Gnet:
        L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
    fixed = list(driven)+list(grounded); V = np.zeros(nN); V[driven] = Vd
    free = [i for i in range(nN) if i not in fixed]
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free,free)], -L[np.ix_(free,fixed)] @ V[fixed])
    return -(L @ V)[grounded]          # current flowing into the virtual-ground lines

A = lambda a: a; B = lambda b: n+b; C = lambda c: 2*n+c
Vin = rng.uniform(-1, 1, n)

# ---- Model A: pairwise devices; drive a, read b at virtual ground, c lines floating
gab, gbc, gac = (rng.uniform(1, 10, len(pts)) for _ in range(3))
net = []
for p,(a,b,c) in enumerate(pts):
    net += [(A(a),B(b),gab[p]), (B(b),C(c),gbc[p]), (A(a),C(c),gac[p])]
I_sim = solve(net, 3*n, [A(a) for a in range(n)], Vin, [B(b) for b in range(n)])
Gab = np.zeros((n,n)); Gac = np.zeros((n,n)); Gbc = np.zeros((n,n))
for p,(a,b,c) in enumerate(pts):
    Gab[a,b]+=gab[p]; Gac[a,c]+=gac[p]; Gbc[b,c]+=gbc[p]
D = Gac.sum(0) + Gbc.sum(0)                       # total conductance on each c line
I_formula = (Gab.T + Gbc @ np.diag(1/D) @ Gac.T) @ Vin
print("Model A, c floating: max|I_sim - Schur formula| =", np.abs(I_sim-I_formula).max())

# same array, c lines also at virtual ground -> plain MVMs, b-c devices inert
I2 = solve(net, 3*n, [A(a) for a in range(n)], Vin, [B(b) for b in range(n)]+[C(c) for c in range(n)])
print("Model A, b & c grounded: matches [Gab^T; Gac^T] V :",
      np.allclose(I2, np.concatenate([Gab.T@Vin, Gac.T@Vin])))

# ---- Model B: star device with internal node; check Y-Delta equivalence
ga, gb, gc = (rng.uniform(1, 10, len(pts)) for _ in range(3))
netY = []
for p,(a,b,c) in enumerate(pts):
    m = 3*n+p; netY += [(A(a),m,ga[p]), (B(b),m,gb[p]), (C(c),m,gc[p])]
IY = solve(netY, 3*n+len(pts), [A(a) for a in range(n)], Vin, [B(b) for b in range(n)]+[C(c) for c in range(n)])
S = ga+gb+gc; GabY = np.zeros((n,n)); GacY = np.zeros((n,n))
for p,(a,b,c) in enumerate(pts):
    GabY[a,b]+=ga[p]*gb[p]/S[p]; GacY[a,c]+=ga[p]*gc[p]/S[p]
print("Model B (Y device) == Delta-equivalent MVM:",
      np.allclose(IY, np.concatenate([GabY.T@Vin, GacY.T@Vin])))

# ---- Linearity check: double inputs -> outputs double, for every passive configuration
print("Passive network linear in V:",
      np.allclose(solve(net,3*n,[A(a) for a in range(n)],2*Vin,[B(b) for b in range(n)]), 2*I_sim))

# ---- Gated (memtransistor-like) device: I = w_ab * x_a * y_b collected on line c
x, y = rng.uniform(-1,1,n), rng.uniform(-1,1,n); w = np.ones(len(pts))
z = np.zeros(n)
for p,(a,b,c) in enumerate(pts): z[c] += w[p]*x[a]*y[b]
corr = np.correlate(x, y, mode='full')[n-1-k:n+k]   # lags -k..k
print("Gated, uniform weights: z_c equals cross-correlation lags -k..k:", np.allclose(z, corr))
