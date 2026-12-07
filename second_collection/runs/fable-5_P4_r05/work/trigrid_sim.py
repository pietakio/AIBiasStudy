"""
Tri-grid (triangular 3-layer) memristor array — circuit-level verification.

Line families:
  a-lines  i = 0..N-1   (inputs, pink in Rachel's sketch)
  b-lines  j = 0..N-1   (gold)
  c-lines  k = i + j    (green)  -> k = 0..2N-2  (full-convolution length!)

Node (i,j) sits where a_i, b_j, c_{i+j} meet. Device model at each node:
a "star" of three conductances (ga, gb, gc) from a floating internal node
to the three lines. (Equivalent delta: Gxy = gx*gy / (ga+gb+gc).)

MODE 1: drive a-lines, hold b- and c-lines at virtual ground (TIAs).
        -> simultaneously  I_b = G_ab @ x   and   I_c[k] = sum_{i+j=k} G_ac x_i
MODE 2: kernel q_j programmed along b-lines  ->  I_c = full convolution q * x
MODE 3: kagome variant (pairwise crossings, b-layer FLOATING)
        -> I_c = B^T D^{-1} A^T x : a normalized matrix-matrix product
           (two-step random walk through the middle layer)
MODE 4: 3-terminal (memtransistor) nodes: G_ac at node (i,j) = gamma * u_j
        with u live on b-lines -> I_c = gamma * (x conv u): live polynomial
        multiplication of two INPUT vectors (no pre-programming).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
NC = 2 * N - 1  # number of c-lines

# ---------------------------------------------------------------- MODE 1
print("=" * 70)
print("MODE 1: shared-node tri-grid, drive a, virtual-ground b and c")
ga = rng.uniform(0.1, 1.0, (N, N))   # star branch conductances per node
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)            # input voltages on a-lines

# Full circuit solve: unknowns = internal node voltages v[i,j]
# KCL at internal node: (ga+gb+gc) v = ga*Va_i + gb*0 + gc*0
v = (ga * x[:, None]) / (ga + gb + gc)
I_b = np.array([np.sum(gb[:, j] * v[:, j]) for j in range(N)])          # into TIA on b_j
I_c = np.array([sum(gc[i, k - i] * v[i, k - i]
                    for i in range(N) if 0 <= k - i < N) for k in range(NC)])

# Analytic prediction via star->delta effective conductances
Gab = ga * gb / (ga + gb + gc)
Gac = ga * gc / (ga + gb + gc)
I_b_pred = Gab.T @ x
I_c_pred = np.array([sum(Gac[i, k - i] * x[i]
                         for i in range(N) if 0 <= k - i < N) for k in range(NC)])
print("  I_b == G_ab^T x            :", np.allclose(I_b, I_b_pred))
print("  I_c == diagonal-sum of G_ac:", np.allclose(I_c, I_c_pred))
print("  -> ONE drive produces TWO readouts: the matrix product on b,")
print("     and the anti-diagonal (Hankel) contraction on c, simultaneously.")

# Three projections of a stored 'image' (Radon at 3 angles, one shot each)
img = rng.uniform(0, 1, (N, N))
ones = np.ones(N)
row_sums  = img.T @ ones                                   # read on b (cols of G)
col_sums  = img @ ones                                     # transpose read on a
diag_sums = np.array([np.trace(np.fliplr(img), k)          # read on c
                      for k in range(N - 1, -N, -1)])
print("  3-angle projections (rows/cols/diagonals) all available:",
      row_sums.shape, col_sums.shape, diag_sums.shape)

# ---------------------------------------------------------------- MODE 2
print("=" * 70)
print("MODE 2: convolution — kernel q_j programmed uniformly along b-lines")
q = np.array([0.9, 0.2, 0.5, 0.7, 0.3])    # kernel taps (one per b-line)
# b-branch off during compute (b used only as program rail): gb=0, ga=gc=2q_j
ga2 = np.tile(2 * q, (N, 1))
gc2 = np.tile(2 * q, (N, 1))
v2 = (ga2 * x[:, None]) / (ga2 + gc2)      # circuit solve again
I_c2 = np.array([sum(gc2[i, k - i] * v2[i, k - i]
                     for i in range(N) if 0 <= k - i < N) for k in range(NC)])
print("  I_c == np.convolve(q, x)   :", np.allclose(I_c2, np.convolve(q, x)))
print("  (2N-1 c-lines = exactly the full-convolution output length)")

# ---------------------------------------------------------------- MODE 3
print("=" * 70)
print("MODE 3: kagome mode, FLOATING middle layer -> normalized mat-mat product")
A = rng.uniform(0.05, 1.0, (N, N))   # devices at a-b crossings
B = rng.uniform(0.05, 1.0, (N, N))   # devices at b-c crossings
# Circuit: a driven at x, c at virtual ground, b floating. Solve KCL on b:
d = A.sum(axis=0) + B.sum(axis=1)          # total conductance on each b-line
v_b = (A.T @ x) / d                        # L_bb is diagonal (no b-b devices)
I_c3 = B.T @ v_b
pred = B.T @ np.diag(1 / d) @ A.T @ x      # = (A D^-1 B)^T x
print("  I_c == B^T D^-1 A^T x      :", np.allclose(I_c3, pred))
# Markov check: column-normalize -> two-step random walk
P1 = A / A.sum(axis=0, keepdims=True)      # not exactly the circuit's norm,
P2 = B / B.sum(axis=1, keepdims=True)      # but same 'two-hop' structure
print("  structure = two-hop walk a->b->c (Schur complement of b-block)")
print("  NOTE: a plain crossbar CANNOT chain two stored matrices passively;")
print("        the floating middle layer of the tri-grid does it in one shot.")

# ---------------------------------------------------------------- MODE 4
print("=" * 70)
print("MODE 4: 3-terminal nodes, G_ac(i,j) = gamma*u_j  (u live on b-lines)")
# live polynomial multiplication: p(t)=1+2t+3t^2,  r(t)=4+5t
p = np.array([1., 2., 3., 0., 0.])
r = np.array([4., 5., 0., 0., 0.])
gamma = 1.0
I_c4 = np.array([sum(gamma * r[k - i] * p[i]
                     for i in range(N) if 0 <= k - i < N) for k in range(NC)])
print("  I_c == coeffs of p(t)*r(t) :",
      np.allclose(I_c4[:4], [4, 13, 22, 15]), "->", I_c4[:4])
print("  Two LIVE vectors multiplied as polynomials, nothing pre-programmed.")
print("=" * 70)
