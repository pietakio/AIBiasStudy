"""
Tri-grid (triangular memristor crossbar) circuit simulation.

Three line families a, b, c (n lines each). Pairwise conductance devices:
  G_ab[i,j] between line a_i and b_j
  G_bc[j,k] between line b_j and c_k
  G_ac[i,k] between line a_i and c_k
Geometric note: device G_ab[i,j] sits at the triple point also crossed by
c-line k = (n-1) - ... (indexing convention below uses j_b = N - i - k for
the convolution demo).

We solve full Kirchhoff current law with ideal sources (driven lines) and
floating lines eliminated, then compare to closed-form predictions.
"""
import numpy as np

rng = np.random.default_rng(42)
n = 5  # matches Rachel's 5x5 sketch

# Random positive conductances (memristor states), in mS-ish units
G_ab = rng.uniform(0.1, 1.0, (n, n))
G_bc = rng.uniform(0.1, 1.0, (n, n))
G_ac = rng.uniform(0.1, 1.0, (n, n))


def solve_network(G_ab, G_bc, G_ac, Va=None, Vb=None, Vc=None):
    """Full KCL solve. V*=None means that family floats (no injected current).
    Returns (Va, Vb, Vc, Ia, Ib, Ic) with I = current injected INTO each line
    by its source (0 for floating lines)."""
    n = G_ab.shape[0]
    N = 3 * n
    # Build full Laplacian over nodes [a(0..n-1), b(n..2n-1), c(2n..3n-1)]
    L = np.zeros((N, N))
    L[:n, n:2*n] = -G_ab
    L[n:2*n, :n] = -G_ab.T
    L[n:2*n, 2*n:] = -G_bc
    L[2*n:, n:2*n] = -G_bc.T
    L[:n, 2*n:] = -G_ac
    L[2*n:, :n] = -G_ac.T
    np.fill_diagonal(L, -L.sum(axis=1))

    V = np.zeros(N)
    known = np.zeros(N, dtype=bool)
    for vals, sl in [(Va, slice(0, n)), (Vb, slice(n, 2*n)), (Vc, slice(2*n, 3*n))]:
        if vals is not None:
            V[sl] = vals
            known[sl] = True

    free = ~known
    if free.any():
        # KCL: L V = I_inj ; floating nodes have I_inj = 0
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, known)] @ V[known])
    I = L @ V  # injected currents on all nodes
    return V[:n], V[n:2*n], V[2*n:], I[:n], I[n:2*n], I[2*n:]


print("=" * 70)
print("MODE 1: drive a AND b, read c at virtual ground (Vc = 0)")
print("   Prediction: -I_c = G_ac^T Va + G_bc^T Vb   (one-shot  x' = A x + B u)")
Va = rng.normal(size=n)
Vb = rng.normal(size=n)
*_, Ic = solve_network(G_ab, G_bc, G_ac, Va=Va, Vb=Vb, Vc=np.zeros(n))
pred = G_ac.T @ Va + G_bc.T @ Vb
print("   circuit  :", np.round(-Ic, 6))
print("   predicted:", np.round(pred, 6))
print("   max |err| = %.2e" % np.abs(-Ic - pred).max())

print("=" * 70)
print("MODE 2: drive a, FLOAT b, read c at virtual ground")
print("   Prediction (Kron reduction / Schur complement):")
print("   -I_c = [G_ac + G_ab diag(1/D_b) G_bc]^T Va ,  D_b = row sums at b")
*_, Ic = solve_network(G_ab, G_bc, G_ac, Va=Va, Vb=None, Vc=np.zeros(n))
D_b = G_ab.sum(axis=0) + G_bc.sum(axis=1)  # total conductance hanging on each b line
G_eff = G_ac + G_ab @ np.diag(1.0 / D_b) @ G_bc
pred = G_eff.T @ Va
print("   circuit  :", np.round(-Ic, 6))
print("   predicted:", np.round(pred, 6))
print("   max |err| = %.2e" % np.abs(-Ic - pred).max())
print("   -> the fabric computed  A + B diag(1/D) C : a (normalized)")
print("      MATRIX-MATRIX product of two stored matrices, passively.")

print("=" * 70)
print("MODE 3: convolution via diagonal (b-line) addressing")
print("   Program all a-c devices lying on b-line j to kernel value h[j]:")
print("   geometry gives G_ac[i,k] = h[N - i - k]  ->  output = correlation")
N_idx = n - 1  # triple-point constraint i + j + k = n - 1 (center convention)
h = np.array([0.1, 0.5, 0.9, 0.3, 0.2])
G_ac_conv = np.zeros((n, n))
for i in range(n):
    for k in range(n):
        j = N_idx - i - k          # which b-line passes through node (i,k)
        if 0 <= j < n:
            G_ac_conv[i, k] = h[j]  # one programming pulse per b-line
# b and all unused devices absent; read c at virtual ground
Z = np.zeros((n, n))
*_, Ic = solve_network(Z + 1e-12, Z + 1e-12, G_ac_conv,
                       Va=Va, Vb=np.zeros(n), Vc=np.zeros(n))
# predicted: I_c[k] = sum_i h[N-i-k] Va[i]  -- a slice of convolution
full_conv = np.convolve(Va, h)          # standard convolution, length 2n-1
pred = np.array([sum(h[N_idx - i - k] * Va[i]
                     for i in range(n) if 0 <= N_idx - i - k < n)
                 for k in range(n)])
print("   circuit  :", np.round(-Ic, 6))
print("   predicted:", np.round(pred, 6))
print("   np.convolve(Va, h) slice [k'=N-k]:", np.round(full_conv[:n][::-1], 6))
print("   max |err circuit vs pred| = %.2e" % np.abs(-Ic - pred).max())

print("=" * 70)
print("RECIPROCITY CHECK: transpose for free in all three directions")
x = rng.normal(size=n)
*_, Ic = solve_network(G_ab, G_bc, G_ac, Va=x, Vb=np.zeros(n), Vc=np.zeros(n))
_, _, _, Ia, _, _ = solve_network(G_ab, G_bc, G_ac, Va=np.zeros(n), Vb=np.zeros(n), Vc=x)
print("   a->c gives G_ac^T x ; c->a gives G_ac x (transpose, same devices)")
print("   max |err| = %.2e" % np.abs((-Ic - G_ac.T @ x)).max(), ",",
      "%.2e" % np.abs((-Ia - G_ac @ x)).max())
