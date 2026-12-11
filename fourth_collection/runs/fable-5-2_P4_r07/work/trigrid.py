"""
Tri-grid crossbar: checks on the geometry in Richard's drawing.

Indexing read off the drawing:
  R_ij  = crossing of a-line i with b-line j
  c-line k passes through R_ij  iff  k = i - j + 2
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
OFFSET = 2


def c_index(i, j):
    return i - j + OFFSET


# ---------- 1. Geometry: which crossings are triple points? ----------
triple = [(i, j, c_index(i, j)) for i in range(N) for j in range(N)
          if 0 <= c_index(i, j) < N]
double_only = [(i, j) for i in range(N) for j in range(N)
               if not 0 <= c_index(i, j) < N]
print("1. GEOMETRY")
print(f"   triple points: {len(triple)}   a-b-only crossings: {len(double_only)}")
print(f"   a-b-only: {['R%d%d' % p for p in double_only]}")
for k in range(N):
    pts = ["R%d%d" % (i, j) for i, j, kk in triple if kk == k]
    print(f"   c{k} (lag i-j = {k - OFFSET:+d}): {pts}")

# Latin-square property: on the triple points, each (a,c) pair and each
# (b,c) pair meets at most once.
assert len({(i, k) for i, j, k in triple}) == len(triple)
assert len({(j, k) for i, j, k in triple}) == len(triple)

# ---------- 2. Three-terminal (multiplying) device at each triple point ----
# current into c_k = sum over triple points on that line of w_ij * a_i * b_j
a = rng.normal(size=N)
b = rng.normal(size=N)
I_c = np.zeros(N)
for i, j, k in triple:
    I_c[k] += a[i] * b[j]          # unit weights
full = np.correlate(a, b, mode="full")     # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
expected = np.array([full[lags == (k - OFFSET)][0] for k in range(N)])
print("\n2. MULTIPLYING DEVICES, unit weights")
print("   grid output      :", np.round(I_c, 6))
print("   cross-correlation:", np.round(expected, 6))
print("   match:", np.allclose(I_c, expected))

# ---------- 3. Passive two-terminal memristors between every pair of layers --
# Node order: a(0..N-1), b(N..2N-1), c(2N..3N-1). Tripartite resistor network.
Gab = rng.uniform(0.1, 1.0, size=(N, N))
Gbc = rng.uniform(0.1, 1.0, size=(N, N))
Gac = rng.uniform(0.1, 1.0, size=(N, N))
W = np.zeros((3 * N, 3 * N))
W[:N, N:2 * N] = Gab
W[N:2 * N, 2 * N:] = Gbc
W[:N, 2 * N:] = Gac
W = W + W.T
L = np.diag(W.sum(1)) - W                  # graph Laplacian: I = L V

A_, B_, C_ = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# 3a. everything driven, c at virtual ground: plain superposition
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
I_into_c = -(L @ V)[C_]
print("\n3a. PASSIVE, all lines driven, c grounded")
print("   I_c == Gac^T Va + Gbc^T Vb :",
      np.allclose(I_into_c, Gac.T @ Va + Gbc.T @ Vb))

# 3b. drive a, ground c, let the b layer FLOAT -> solve KCL on b
Vb_float = np.linalg.solve(L[B_, B_], -L[B_, A_] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
I_into_c = -(L @ V)[C_]
D = np.diag(Gab.sum(0) + Gbc.sum(1))       # total conductance on each b line
M_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("3b. PASSIVE, b layer floating")
print("   I_c == (Gac + Gab D^-1 Gbc)^T Va :", np.allclose(I_into_c, M_eff @ Va))
print("   floating-block L_bb is diagonal  :",
      np.allclose(L[B_, B_], np.diag(np.diag(L[B_, B_]))))

# 3c. sneak-path length: shortest odd cycle
import networkx as nx
tri = nx.from_numpy_array((W > 0).astype(int))
bip = nx.complete_bipartite_graph(N, N)
print("\n3c. shortest cycle: tri-grid =", nx.girth(tri), " ordinary crossbar =", nx.girth(bip))
