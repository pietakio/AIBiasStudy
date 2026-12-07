"""
Tri-grid memristor network analysis (Rachel's triangular-grid idea).

Three families of wires: a_i, b_j, c_k, concurrent at nodes where
i + j + k ≡ 0 (mod N)  (toroidal indexing for clean math; a finite
rhombus like the sketch is the same with boundary truncation).

We test three operating configurations:

  A) "Two-layer" passive mode: devices a-b (G1) and b-c (G2) stacked at
     each node, drive Va = x, sense c-lines at virtual ground, b floats.
     Claim: I_c = G2 · D^{-1} · G1 · x  with D = diag of total conductance
     hanging on each b wire  ->  a passive two-layer matrix product with
     built-in divisive normalization. Verified against a full Kirchhoff solve.

  B) "Gated" mode: device between a_i and c_k whose conductance is
     modulated by the third wire's voltage (1T1R style, gate along b).
     Claim: I_c,k ∝ Σ_{i+j≡k} x_i y_j = circular convolution of two LIVE
     signals -- no stored weights.

  C) Sneak/triangle check: add direct a-c devices too (G3) and show the
     readout becomes G_eff = G3 + G2 D^{-1} G1 (crossbar term + two-hop term).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 8

# node (i,j) lies on a_i, b_j, and c_k with k = (i+j) % N  (toroidal)
K = (np.add.outer(np.arange(N), np.arange(N))) % N   # K[i,j] = k

# ---------- generic Kirchhoff solver ----------
def kirchhoff(edges, n_wires, driven):  # edges: list of (u, v, g)
    L = np.zeros((n_wires, n_wires))
    for u, v, g in edges:
        L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
    d_idx = np.array(sorted(driven)); f_idx = np.array([w for w in range(n_wires) if w not in driven])
    Vd = np.array([driven[w] for w in d_idx])
    V = np.zeros(n_wires); V[d_idx] = Vd
    if len(f_idx):
        V[f_idx] = np.linalg.solve(L[np.ix_(f_idx, f_idx)], -L[np.ix_(f_idx, d_idx)] @ Vd)
    I_into = L @ V          # current delivered BY source into each driven wire... sign: I = L V gives net current injected
    return V, I_into

# wire numbering: a_i -> i, b_j -> N+j, c_k -> 2N+k
A, B, C = (lambda i: i), (lambda j: N + j), (lambda k: 2 * N + k)

x = rng.normal(size=N)

# ---------- Config A: passive two-layer ----------
g1 = rng.uniform(0.1, 1.0, (N, N))   # a_i - b_j device at node (i,j)
g2 = rng.uniform(0.1, 1.0, (N, N))   # b_j - c_k device at node (i,j)

edges = []
for i in range(N):
    for j in range(N):
        k = K[i, j]
        edges.append((A(i), B(j), g1[i, j]))
        edges.append((B(j), C(k), g2[i, j]))

driven = {A(i): x[i] for i in range(N)} | {C(k): 0.0 for k in range(N)}
V, I = kirchhoff(edges, 3 * N, driven)
Ic_network = np.array([-I[C(k)] for k in range(N)])   # current flowing INTO virtual ground = -injected

# analytic claim: I_c = G2 D^{-1} G1 x
G1 = g1.T                                   # G1[j,i]
G2 = np.zeros((N, N))                       # G2[k,j]
for i in range(N):
    for j in range(N):
        G2[K[i, j], j] += g2[i, j]
D = np.diag((g1 + g2).sum(axis=0))          # total conductance on each b wire
Ic_formula = G2 @ np.linalg.inv(D) @ G1 @ x

print("Config A  (passive two-layer, I_c = G2 D^-1 G1 x)")
print("  max |network - formula| =", np.max(np.abs(Ic_network - Ic_formula)))
print("  hidden-layer check: Vb =", np.allclose(V[N:2*N], np.linalg.inv(D) @ G1 @ x))

# ---------- Config B: gated node -> live convolution ----------
y = rng.normal(size=N)                      # second live signal, applied on b (gates)
g0 = 1.0
# with a-lines driven at x, c-lines at virtual ground, gate transconductance ~ g0*y_j:
Ic_gated = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ic_gated[K[i, j]] += g0 * y[j] * x[i]
conv = np.array([sum(x[i] * y[(k - i) % N] for i in range(N)) for k in range(N)])
print("\nConfig B  (gated tri-grid = live circular convolution x ⊛ y)")
print("  max |I_c - conv(x,y)| =", np.max(np.abs(Ic_gated - conv)))

# Toeplitz special case: program g(i,j)=h_j fixed (weight per b-line), passive a->c devices
h = rng.uniform(0.1, 1.0, N)
Ic_toep = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ic_toep[K[i, j]] += h[j] * x[i]
circ = np.array([sum(h[(k - i) % N] * x[i] for i in range(N)) for k in range(N)])
print("  Toeplitz/circulant via per-b-line programming:", np.allclose(Ic_toep, circ))

# ---------- Config C: all three devices -> crossbar + two-hop ----------
g3 = rng.uniform(0.1, 1.0, (N, N))          # direct a_i - c_k device at node (i,j)
edges3 = list(edges)
G3 = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = K[i, j]
        edges3.append((A(i), C(k), g3[i, j]))
        G3[k, i] += g3[i, j]
V3, I3 = kirchhoff(edges3, 3 * N, driven)
Ic3 = np.array([-I3[C(k)] for k in range(N)])
Ic3_formula = (G3 + G2 @ np.linalg.inv(D) @ G1) @ x
print("\nConfig C  (full triangle: G_eff = G3 + G2 D^-1 G1)")
print("  max |network - formula| =", np.max(np.abs(Ic3 - Ic3_formula)))
two_hop = np.linalg.norm(G2 @ np.linalg.inv(D) @ G1 @ x) / np.linalg.norm(G3 @ x)
print("  relative size of two-hop (triangle) term vs direct term:", round(two_hop, 3))
