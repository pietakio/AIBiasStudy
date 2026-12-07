"""
Tri-grid (triangular memristor lattice) simulation.

Geometry (from Rachel's sketch):
  - N 'a' lines (pink), N 'b' lines (yellow), and 'c' lines (green).
  - Junction (i,j) is where a_i crosses b_j; the c line through that
    point is forced by geometry to be c_{i+j}.  Full rhombus => 2N-1 c lines.
  - At each junction, up to three two-terminal memristive devices:
        g_ab[i,j] between a_i and b_j
        g_ac[i,j] between a_i and c_{i+j}
        g_bc[i,j] between b_j and c_{i+j}

We model the whole thing as one conductance (Laplacian) matrix over all
wire nodes and solve Kirchhoff exactly, so sneak paths are captured.
"""

import numpy as np

rng = np.random.default_rng(42)

N = 5          # a and b lines (like the sketch)
NC = 2 * N - 1 # c lines for the full rhombus

def build_laplacian(g_ab, g_ac, g_bc):
    """Node order: [a_0..a_{N-1}, b_0..b_{N-1}, c_0..c_{NC-1}]."""
    n = N + N + NC
    L = np.zeros((n, n))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for j in range(N):
            k = i + j
            A, B, C = i, N + j, 2 * N + k
            add(A, B, g_ab[i, j])
            add(A, C, g_ac[i, j])
            add(B, C, g_bc[i, j])
    return L

def solve(L, fixed_idx, fixed_V):
    """Fix voltages on some nodes, float the rest; return (V_all, I_into_fixed)."""
    n = L.shape[0]
    fixed_idx = np.asarray(fixed_idx)
    free = np.setdiff1d(np.arange(n), fixed_idx)
    V = np.zeros(n)
    V[fixed_idx] = fixed_V
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed_idx)] @ fixed_V)
    I = L @ V                      # current injected at each node by sources
    return V, I

# ----- random device conductances (in, say, units of 100 uS) -----
g_ab = rng.uniform(0.2, 1.0, (N, N))
g_ac = rng.uniform(0.2, 1.0, (N, N))
g_bc = rng.uniform(0.2, 1.0, (N, N))
L = build_laplacian(g_ab, g_ac, g_bc)

a_idx = np.arange(N)
b_idx = N + np.arange(N)
c_idx = 2 * N + np.arange(NC)

x = rng.uniform(-1, 1, N)    # input on a lines
y = rng.uniform(-1, 1, NC)   # input on c lines

# ============================================================
# EXPERIMENT 1: all lines at defined potentials.
# Drive a = x, drive c = y, hold b at virtual ground, read I_b.
# Ideal: I_b[j] = sum_i g_ab[i,j] x[i] + sum_i g_bc[i,j] y[i+j]
# ============================================================
fixed = np.concatenate([a_idx, b_idx, c_idx])
Vfix  = np.concatenate([x, np.zeros(N), y])
_, I = solve(L, fixed, Vfix)
I_b = -I[b_idx]   # current flowing OUT of array into b virtual grounds

ideal = np.array([
    sum(g_ab[i, j] * x[i] for i in range(N)) +
    sum(g_bc[i, j] * y[i + j] for i in range(N))
    for j in range(N)])
err1 = np.max(np.abs(I_b - ideal))
print("EXP 1  (a driven, c driven, b virtual ground)")
print("  I_b          =", np.round(I_b, 6))
print("  ideal        =", np.round(ideal, 6))
print("  max |error|  =", err1)

# ============================================================
# EXPERIMENT 2: convolution 'for free' from geometry.
# Program g_bc[i,j] = h[i]  (constant along each a-direction line).
# Ground a lines, drive c = y, read b.  Expect I_b[j] = sum_i h[i] y[i+j]
# = cross-correlation (h * flip) -- convolution up to index reversal.
# ============================================================
h = np.array([0.25, 0.5, 1.0, 0.5, 0.25])      # a little kernel
g_bc2 = np.tile(h[:, None], (1, N))
L2 = build_laplacian(g_ab, g_ac, g_bc2)
Vfix2 = np.concatenate([np.zeros(N), np.zeros(N), y])
_, I2 = solve(L2, fixed, Vfix2)
I_b2 = -I2[b_idx]
corr = np.array([sum(h[i] * y[i + j] for i in range(N)) for j in range(N)])
print("\nEXP 2  (geometric convolution: g_bc[i,j]=h[i])")
print("  I_b          =", np.round(I_b2, 6))
print("  correlate(h,y)=", np.round(corr, 6))
print("  max |error|  =", np.max(np.abs(I_b2 - corr)))

# ============================================================
# EXPERIMENT 3: the price of the triangles (sneak paths).
# Classic crossbar read: drive a = x, read b at virtual ground,
# but leave the c lines FLOATING.  Triangle loops a-c-b now leak.
# ============================================================
fixed3 = np.concatenate([a_idx, b_idx])
Vfix3  = np.concatenate([x, np.zeros(N)])
V3, I3 = solve(L, fixed3, Vfix3)
I_b3 = -I3[b_idx]
ideal3 = g_ab.T @ x
rel = np.abs(I_b3 - ideal3) / np.max(np.abs(ideal3))
print("\nEXP 3  (c lines floating during a->b MVM)")
print("  I_b (float c) =", np.round(I_b3, 4))
print("  ideal G_ab^T x=", np.round(ideal3, 4))
print("  rel. error per output:", np.round(rel, 3))
print("  floating c potentials:", np.round(V3[c_idx], 3))

# same read but c lines grounded (all potentials defined):
Vfix4 = np.concatenate([x, np.zeros(N), np.zeros(NC)])
_, I4 = solve(L, fixed, Vfix4)
I_b4 = -I4[b_idx]
print("  with c grounded, max|err| vs ideal:", np.max(np.abs(I_b4 - ideal3)))

# ============================================================
# EXPERIMENT 4: two-layer network in one array (+ skip connection).
# Phase A: drive a=x, read mid currents on b (c grounded) -> u = G_ab^T x
# Phase B: drive b=u (after TIA gain), read c (a grounded)
#          -> I_c = M_bc u  where M_bc[k,j] = g_bc[k-j, j]
# Plus skip: driving a also couples straight to c via g_ac.
# Net: I_c = M_bc G_ab^T x  +  M_ac x   (two layers + residual path)
# ============================================================
u = I_b4.copy()                       # phase A output (c grounded) = G_ab^T x
VfixB = np.concatenate([np.zeros(N), u, np.zeros(NC)])
_, IB = solve(L, fixed, VfixB)
I_cB = -IB[c_idx]
M_bc = np.zeros((NC, N))
for i in range(N):
    for j in range(N):
        M_bc[i + j, j] += g_bc[i, j]
print("\nEXP 4  (cascade: layer2(layer1(x)) in the same array)")
print("  I_c (phase B)   =", np.round(I_cB, 5))
print("  M_bc @ G_ab^T x =", np.round(M_bc @ (g_ab.T @ x), 5))
print("  max |error|     =", np.max(np.abs(I_cB - M_bc @ (g_ab.T @ x))))

# ============================================================
# EXPERIMENT 5: three projections at once (Radon-ish).
# Uniform devices, drive a=x with b,c grounded: b port reads column-ish
# sums, c port reads anti-diagonal sums of the junction 'image'.
# Here: store an 'image' W on g_ab AND copy on g_ac; show c reads
# anti-diagonal projections of W while b reads row projections.
# ============================================================
W = rng.uniform(0.1, 1.0, (N, N))
Luni = build_laplacian(W, W, np.full((N, N), 1e-12))
ones = np.ones(N)
Vfix5 = np.concatenate([ones, np.zeros(N), np.zeros(NC)])
_, I5 = solve(Luni, fixed, Vfix5)
proj_b = -I5[b_idx]            # should be column sums of W
proj_c = -I5[c_idx]            # should be anti-diagonal sums of W
antidiag = np.array([sum(W[i, k - i] for i in range(N) if 0 <= k - i < N)
                     for k in range(NC)])
print("\nEXP 5  (simultaneous projections of stored image W)")
print("  b port:", np.round(proj_b, 5), " vs col sums:", np.round(W.sum(0), 5))
print("  c port:", np.round(proj_c, 5))
print("  anti-diagonal sums:", np.round(antidiag, 5))
