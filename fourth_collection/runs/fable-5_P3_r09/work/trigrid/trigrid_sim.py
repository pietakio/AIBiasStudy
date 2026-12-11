"""
Tri-grid (triangular memristor lattice) simulations.

Geometry: lines a_i (i=0..n-1), b_j (j=0..n-1), c_k (k=0..2n-2).
Triple-concurrency rule: a_i, b_j, c_k meet at one node iff k = i + j.

Experiment 1 (linear regime, full Kirchhoff solve):
  Each node (i,j) holds a Delta of conductances g_ab, g_ac, g_bc.
  (a) Virtual-ground readout: verify I_b = A^T v_a and I_c = C^T v_a
      simultaneously from one drive.
  (b) Two-input mode: drive a AND b, read c -> I_c = C^T v_a + B^T v_b
      (RNN-cell-shaped op) in one shot.
  (c) Sneak paths: let the c-lines float, solve Kirchhoff exactly,
      and measure how badly I_b deviates from A^T v_a.

Experiment 2 (bilinear regime, three-terminal devices):
  Node current into c:  i = G_ij * v_a(i) * v_b(j)
  -> I_c(k) = sum_{i+j=k} G_ij va_i vb_j  == weighted convolution.
  With G = 1: exact polynomial multiplication; check vs numpy.convolve.
  Also check the 5-c-line version as drawn == mode="same".
"""
import numpy as np

rng = np.random.default_rng(42)
n = 5
nc = 2 * n - 1  # c-lines needed for full convolution

# ---------- Experiment 1: linear Delta elements ----------
g_ab = rng.uniform(0.1, 1.0, (n, n))   # matrix A
g_ac = rng.uniform(0.1, 1.0, (n, n))   # matrix C (routed to c-line k=i+j)
g_bc = rng.uniform(0.1, 1.0, (n, n))   # matrix B

v_a = rng.uniform(-1, 1, n)
v_b = rng.uniform(-1, 1, n)

# Build line-level Laplacian. Electrical nodes = the wires themselves
# (each Delta sits between three wires, no internal nodes).
# Node ordering: a0..a4, b0..b4, c0..c8  -> N = 19
N = n + n + nc
A_idx = lambda i: i
B_idx = lambda j: n + j
C_idx = lambda k: 2 * n + k

L = np.zeros((N, N))
def add_cond(p, q, g):
    L[p, p] += g; L[q, q] += g
    L[p, q] -= g; L[q, p] -= g

for i in range(n):
    for j in range(n):
        k = i + j
        add_cond(A_idx(i), B_idx(j), g_ab[i, j])
        add_cond(A_idx(i), C_idx(k), g_ac[i, j])
        add_cond(B_idx(j), C_idx(k), g_bc[i, j])

def solve_network(driven, vdriven):
    """Exact Kirchhoff solve: 'driven' nodes held at vdriven, rest float.
    Returns full voltage vector and current injected at each driven node."""
    driven = np.asarray(driven)
    free = np.setdiff1d(np.arange(N), driven)
    V = np.zeros(N)
    V[driven] = vdriven
    if len(free):
        # L_ff V_f + L_fd V_d = 0
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, driven)] @ vdriven)
    I = L @ V  # current injected into each node by sources (0 at floats)
    return V, I

# (a) drive a-lines, hold b and c at 0 (virtual ground): everything driven
driven = np.r_[[A_idx(i) for i in range(n)],
               [B_idx(j) for j in range(n)],
               [C_idx(k) for k in range(nc)]]
vdr = np.r_[v_a, np.zeros(n), np.zeros(nc)]
V, I = solve_network(driven, vdr)
I_b = -I[n:2*n]          # current flowing OUT of grid into b virtual grounds
I_c = -I[2*n:]

# effective a->c matrix M (nc x n): M[k,i] = g_ac[i, k-i]
M = np.zeros((nc, n))
for i in range(n):
    for j in range(n):
        M[i + j, i] = g_ac[i, j]

print("=== Exp 1a: one drive, two simultaneous MVM readouts ===")
print("  max|I_b - A^T v_a| :", np.max(np.abs(I_b - g_ab.T @ v_a)))
print("  max|I_c - M  v_a|  :", np.max(np.abs(I_c - M @ v_a)))

# (b) drive a AND b, read c at virtual ground
vdr2 = np.r_[v_a, v_b, np.zeros(nc)]
V2, I2 = solve_network(driven, vdr2)
I_c2 = -I2[2*n:]
Mb = np.zeros((nc, n))          # effective b->c matrix
for i in range(n):
    for j in range(n):
        Mb[i + j, j] = g_bc[i, j]
target = M @ v_a + Mb @ v_b
print("\n=== Exp 1b: two-input sum  I_c = C^T v_a + B^T v_b (RNN-cell shape) ===")
print("  max|I_c - (M v_a + Mb v_b)| :", np.max(np.abs(I_c2 - target)))

# (c) sneak paths: c-lines FLOAT, only a driven and b grounded
driven3 = np.r_[[A_idx(i) for i in range(n)], [B_idx(j) for j in range(n)]]
vdr3 = np.r_[v_a, np.zeros(n)]
V3, I3 = solve_network(driven3, vdr3)
I_b_sneak = -I3[n:2*n]
ideal = g_ab.T @ v_a
err = np.linalg.norm(I_b_sneak - ideal) / np.linalg.norm(ideal)
print("\n=== Exp 1c: sneak paths when c-lines float ===")
print("  ideal I_b     :", np.round(ideal, 4))
print("  floating-c I_b:", np.round(I_b_sneak, 4))
print("  relative error from sneak currents: {:.1%}".format(err))
print("  floating c-line voltages:", np.round(V3[2*n:], 3))

# ---------- Experiment 2: bilinear three-terminal devices ----------
print("\n=== Exp 2: bilinear nodes -> convolution / polynomial multiply ===")
# polynomials p(x) = 3 + 2x + x^2,  q(x) = 1 + 4x + 0x^2 + 2x^3
p = np.array([3., 2., 1., 0., 0.])
q = np.array([1., 4., 0., 2., 0.])
G = np.ones((n, n))
I_c_bilin = np.zeros(nc)
for i in range(n):
    for j in range(n):
        I_c_bilin[i + j] += G[i, j] * p[i] * q[j]
ref = np.convolve(p, q)
print("  tri-grid I_c      :", I_c_bilin)
print("  numpy.convolve    :", ref)
print("  match:", np.allclose(I_c_bilin, ref))

# Richard's drawing has only 5 c-lines -> central band = mode='same'
center = (nc - n) // 2
print("  central 5 c-lines :", I_c_bilin[center:center + n])
print("  np 'same' mode    :", np.convolve(p, q, mode="same"),
      " match:", np.allclose(I_c_bilin[center:center+n],
                             np.convolve(p, q, mode="same")))

# weighted version: arbitrary G -> Hankel-weighted bilinear form
Gw = rng.uniform(0.2, 1.0, (n, n))
I_cw = np.zeros(nc)
for i in range(n):
    for j in range(n):
        I_cw[i + j] += Gw[i, j] * p[i] * q[j]
print("  weighted-conv output (programmable!):", np.round(I_cw, 3))

# ---------- Figure ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))

im = axes[0].imshow(M, cmap="viridis", aspect="auto")
axes[0].set_title("Effective a→c matrix:\ngeometry forces a sheared band\n(convolution-layer sparsity)")
axes[0].set_xlabel("a-line i"); axes[0].set_ylabel("c-line k")
plt.colorbar(im, ax=axes[0], fraction=0.046)

x = np.arange(nc)
axes[1].bar(x - 0.2, I_c_bilin, 0.4, label="tri-grid $I_c(k)$", color="#2a9d8f")
axes[1].bar(x + 0.2, ref, 0.4, label="numpy.convolve(p,q)", color="#e76f51")
axes[1].set_title("Bilinear regime:\npolynomial product in one shot")
axes[1].set_xlabel("c-line k  (coeff of $x^k$)"); axes[1].legend()

axes[2].bar(np.arange(n) - 0.2, ideal, 0.4, label="ideal $A^T v_a$", color="#264653")
axes[2].bar(np.arange(n) + 0.2, I_b_sneak, 0.4,
            label="c-lines floating ({:.0%} err)".format(err), color="#e9c46a")
axes[2].set_title("Sneak paths:\nwhy virtual grounds matter")
axes[2].set_xlabel("b-line j"); axes[2].legend()

fig.suptitle("Triangular tri-grid: three wire families, k = i + j concurrency", y=1.02)
fig.tight_layout()
fig.savefig("/home/richard/AIWork/work/trigrid/trigrid_results.png",
            dpi=150, bbox_inches="tight")
print("\nFigure saved: trigrid_results.png")
