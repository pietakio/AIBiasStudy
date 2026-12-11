"""Tri-grid (three wire families on a triangular lattice) - checks.
Labelling follows Richard's sketch: vertex R_ij sits on wire a_i and wire b_j.
"""
import numpy as np
import itertools
rng = np.random.default_rng(0)
N = 5

# ---------- 1. Geometry: which a/b crossings also lie on a c wire? ----------
# Lattice coordinates: a_i, b_j cross at one point. Put b_j horizontal at height j,
# a wires slanting up-left, c wires slanting up-right (as in the sketch).
h = np.sqrt(3) / 2
def pos(i, j):                      # crossing of a_i and b_j
    return np.array([i - 0.5 * j, h * j])
# c wires run up-right, direction (1/2, h). A point lies on c-wire with invariant x - y/(2h)... 
def c_invariant(p):                 # constant along the up-right direction
    return p[0] - p[1] / (2 * h) * 1.0   # = i - j
inv = {(i, j): round(c_invariant(pos(i, j))) for i in range(N) for j in range(N)}
# 5 c wires centred on the array -> invariants -2..2  => k = i - j + 2
triple = {(i, j): inv[(i, j)] + 2 for (i, j) in inv if 0 <= inv[(i, j)] + 2 < N}
print("a-b crossings:", N * N, "| triple points (a,b,c all meet):", len(triple))
for k in range(N):
    print(f"  c{k} passes through:", [f"R{i}{j}" for (i, j), kk in sorted(triple.items()) if kk == k])
print("  a-b crossings with no c wire:", [f"R{i}{j}" for (i, j) in sorted(inv) if (i, j) not in triple])

# ---------- 2. Two-terminal devices (delta at each triple point) ----------
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for (i, j), k in triple.items():
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)
print("\nnonzeros per pairwise matrix:", (Gab > 0).sum(), (Gac > 0).sum(), (Gbc > 0).sum(),
      "-> total weights", int((Gab > 0).sum() + (Gac > 0).sum() + (Gbc > 0).sum()))

# full nodal Laplacian, node order [a(5), b(5), c(5)]
W = np.zeros((3 * N, 3 * N))
W[:N, N:2*N] = Gab; W[:N, 2*N:] = Gac; W[N:2*N, 2*N:] = Gbc
W = W + W.T
L = np.diag(W.sum(1)) - W

Va = rng.normal(size=N)
# (i) drive a, hold b and c at virtual ground -> two mat-vecs at once
V = np.concatenate([Va, np.zeros(2 * N)])
I = L @ V
print("\n(i) b,c grounded: I_b == -Gab^T Va ?", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c == -Gac^T Va ?", np.allclose(I[2*N:], -Gac.T @ Va))

# (ii) drive a, ground b, let c FLOAT (KCL sets V_c)
idx_c = np.arange(2 * N, 3 * N); idx_k = np.arange(0, 2 * N)
Vk = np.concatenate([Va, np.zeros(N)])
Vc = np.linalg.solve(L[np.ix_(idx_c, idx_c)], -L[np.ix_(idx_c, idx_k)] @ Vk)
Vfull = np.concatenate([Vk, Vc]); Ifull = L @ Vfull
D = np.diag(Gac.sum(0) + Gbc.sum(0))
Meff = Gab.T + Gbc @ np.linalg.inv(D) @ Gac.T
print("(ii) c floating: I_b == -(Gab^T + Gbc D^-1 Gac^T) Va ?", np.allclose(Ifull[N:2*N], -Meff @ Va))
print("     direct matrix Gab nonzeros:", (Gab > 0).sum(), "of 25; effective matrix nonzeros:",
      (np.abs(Meff) > 1e-12).sum(), "of 25")
print("     rank of the indirect (through-c) part:", np.linalg.matrix_rank(Gbc @ np.linalg.inv(D) @ Gac.T))

# (iii) is a linear 2-terminal network ever more than pairwise?  superposition test
Vb = rng.normal(size=N)
def Ic(Va_, Vb_):
    return -(Gac.T @ Va_ + Gbc.T @ Vb_)
print("(iii) I_c(Va,Vb) == I_c(Va,0)+I_c(0,Vb) ?", np.allclose(Ic(Va, Vb), Ic(Va, 0*Vb) + Ic(0*Va, Vb)),
      " (purely additive: no a*b cross term)")

# ---------- 3. Three-terminal (gated) device at each triple point ----------
# small-signal model: current into c_k = w_ij * x_i * y_j  (x on a = bias, y on b = gate)
x = rng.normal(size=N); y = rng.normal(size=N)
Wt = np.ones((N, N))
Ic3 = np.zeros(N)
for (i, j), k in triple.items():
    Ic3[k] += Wt[i, j] * x[i] * y[j]
full = np.correlate(x, y, mode="full")       # lags -(N-1)..(N-1)
print("\n3-terminal, unit weights: I_c == central lags of cross-correlation(x,y)?",
      np.allclose(Ic3, full[N-1-2:N-1+3]))
print("  I_c:", np.round(Ic3, 4)); print("  xcorr lags -2..2:", np.round(full[N-1-2:N-1+3], 4))
print("  middle wire c2 alone = dot product x.y ?", np.isclose(Ic3[2], x @ y))

# tensor bookkeeping
print("\nfull 3-index tensor entries N^3 =", N**3, "| entries the planar tri-grid realises =", len(triple))
for n in (5, 9, 33, 129):
    m = (n + 1) // 2
    print(f"  N={n:4d} wires/family: triple points={3*m*(m-1)+1:6d}  (3/4 N^2={0.75*n*n:9.1f})  "
          f"x3 weights={3*(3*m*(m-1)+1):6d}  vs best bipartite split of 3N wires={(3*n//2)*(3*n - 3*n//2):6d}")

# ---------- 4. Used backwards: three projections of a sparse pattern ----------
def ghosts(nhits, trials=4000):
    g2 = g3 = 0
    pts = list(triple.keys())
    for _ in range(trials):
        hit = [pts[t] for t in rng.choice(len(pts), nhits, replace=False)]
        A = {i for i, j in hit}; B = {j for i, j in hit}; C = {triple[p] for p in hit}
        cand2 = [p for p in pts if p[0] in A and p[1] in B]
        cand3 = [p for p in cand2 if triple[p] in C]
        g2 += len(cand2) - nhits; g3 += len(cand3) - nhits
    return g2 / trials, g3 / trials
print("\nfalse candidates per event (2 wire families vs 3):")
for n in (2, 3, 4):
    print(f"  {n} simultaneous hits: 2-view ghosts = %.2f, 3-view ghosts = %.2f" % ghosts(n))
