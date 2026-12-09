"""
Tri-grid (three-wire-family) resistive network demo.
Three families of lines: a, b, c (N lines each).
Memristive devices connect pairs of families at crossings:
  G_ab[i,j] between line a_i and b_j
  G_ac[i,k] between line a_i and c_k
  G_bc[j,k] between line b_j and c_k
Each line is treated as an ideal wire (one electrical node).
We solve full Kirchhoff nodal analysis and compare against
closed-form predictions for three operating modes.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# Random nonnegative conductances (e.g. 0.1 to 1.0 mS)
G_ab = rng.uniform(0.1, 1.0, (N, N))
G_ac = rng.uniform(0.1, 1.0, (N, N))
G_bc = rng.uniform(0.1, 1.0, (N, N))

# ---- Full 3N x 3N conductance (Laplacian) matrix --------------------
# Node order: [a_0..a_4, b_0..b_4, c_0..c_4]
L = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

L[A, B] = -G_ab
L[B, A] = -G_ab.T
L[A, C] = -G_ac
L[C, A] = -G_ac.T
L[B, C] = -G_bc
L[C, B] = -G_bc.T
np.fill_diagonal(L, 0.0)
np.fill_diagonal(L, -L.sum(axis=1))   # diagonal = sum of incident conductances

def solve_network(V_fixed: dict, floating: list):
    """V_fixed: {node_index: voltage}; floating: nodes with zero injected current.
    Returns (V_all, I_all) where I_all = L @ V_all (current injected at each node)."""
    V = np.zeros(3 * N)
    fixed_idx = np.array(sorted(V_fixed))
    for i in fixed_idx:
        V[i] = V_fixed[i]
    flo = np.array(floating, dtype=int)
    if len(flo):
        # 0 = L[flo,fixed] V_fixed + L[flo,flo] V_flo
        V[flo] = np.linalg.solve(L[np.ix_(flo, flo)],
                                 -L[np.ix_(flo, fixed_idx)] @ V[fixed_idx])
    I = L @ V
    return V, I

x = rng.uniform(-1, 1, N)   # input on a-lines
u = rng.uniform(-1, 1, N)   # second input on b-lines

a_idx = np.arange(0, N); b_idx = np.arange(N, 2 * N); c_idx = np.arange(2 * N, 3 * N)

print("=" * 66)
print("MODE 1  (fan-out): drive a with x; b,c held at virtual ground")
print("        -> expect  I_b = G_ab^T x   and   I_c = G_ac^T x  (2 MVMs at once)")
V, I = solve_network({**{i: x[i] for i in range(N)},
                      **{i: 0.0 for i in range(N, 3 * N)}}, [])
I_b, I_c = -I[B], -I[C]   # current flowing INTO the virtual grounds
err1b = np.max(np.abs(I_b - G_ab.T @ x))
err1c = np.max(np.abs(I_c - G_ac.T @ x))
print(f"  max |error| on b-readout: {err1b:.3e}")
print(f"  max |error| on c-readout: {err1c:.3e}")

print("=" * 66)
print("MODE 2  (fan-in): drive a with x AND b with u; c at virtual ground")
print("        -> expect  I_c = G_ac^T x + G_bc^T u   (summed MVMs, one shot)")
V, I = solve_network({**{i: x[i] for i in range(N)},
                      **{N + i: u[i] for i in range(N)},
                      **{2 * N + i: 0.0 for i in range(N)}}, [])
I_c = -I[C]
err2 = np.max(np.abs(I_c - (G_ac.T @ x + G_bc.T @ u)))
print(f"  max |error| on c-readout: {err2:.3e}")

print("=" * 66)
print("MODE 3  (floating third family = Kron reduction / Schur complement):")
print("        drive a with x; b at virtual ground; c FLOATING")
print("        -> expect  I_b = (G_ab^T + G_bc D_c^-1 G_ac^T) x")
print("        where D_c = diag(total conductance hanging on each c-line).")
V, I = solve_network({**{i: x[i] for i in range(N)},
                      **{N + i: 0.0 for i in range(N)}},
                     floating=list(c_idx))
I_b = -I[B]
D_c = np.diag(G_ac.sum(axis=0) + G_bc.sum(axis=0))
M_eff = G_ab.T + G_bc @ np.linalg.inv(D_c) @ G_ac.T
err3 = np.max(np.abs(I_b - M_eff @ x))
print(f"  max |error| vs closed form: {err3:.3e}")
print(f"  NOTE: M_eff contains the matrix PRODUCT G_bc D^-1 G_ac^T,")
print(f"  i.e. a two-layer (normalized) network computed in ONE analog step.")

print("=" * 66)
print("MODE 3b (pure product): remove a-b devices (G_ab = 0) conceptually")
print("        -> I_b = G_bc D_c^-1 G_ac^T x : row-stochastic-flavoured product")
L2 = L.copy()
L2[A, B] = 0; L2[B, A] = 0
np.fill_diagonal(L2, 0.0); np.fill_diagonal(L2, -L2.sum(axis=1))
Lsave = L
try:
    L = L2
    V, I = solve_network({**{i: x[i] for i in range(N)},
                          **{N + i: 0.0 for i in range(N)}},
                         floating=list(c_idx))
finally:
    L = Lsave
I_b = -I[B]
M_prod = G_bc @ np.linalg.inv(D_c) @ G_ac.T
err3b = np.max(np.abs(I_b - M_prod @ x))
print(f"  max |error| vs closed form: {err3b:.3e}")

print("=" * 66)
print("GEOMETRY: triple-point concurrency on the triangular grid")
print("lines a_i, b_j, c_k all meet at one point  iff  i + j + k = N - 1")
print("-> devices at triple points give the c-family anti-diagonal (Hankel)")
print("   readout: I_c[k] = sum over i+j = (N-1)-k  ==  convolution indexing")
# quick convolution check: program a-c device at triple point (i,j,k) with h[j]
h = rng.uniform(0.1, 1.0, N)
G_ac_conv = np.zeros((N, N))
for i in range(N):
    for k in range(N):
        j = (N - 1) - i - k
        if 0 <= j < N:
            G_ac_conv[i, k] = h[j]
xs = rng.uniform(0.0, 1.0, N)
I_c_pred = G_ac_conv.T @ xs                    # what the grid outputs
conv = np.convolve(xs, h)                      # full convolution, length 2N-1
# grid output at c_k should equal conv[(N-1)-k]
err4 = np.max(np.abs(I_c_pred - conv[(N - 1) - np.arange(N)][::1]))
print(f"  max |grid output - np.convolve| on the central taps: {err4:.3e}")
print("=" * 66)
