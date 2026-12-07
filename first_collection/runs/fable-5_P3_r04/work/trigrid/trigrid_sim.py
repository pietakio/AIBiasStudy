"""
Tri-grid (tripartite) memristor crossbar — full nodal analysis check.

Three line families a, b, c (N lines each). Devices at pairwise crossings:
G_ab[i,j] between a_i and b_j, G_ac[i,k] between a_i and c_k,
G_bc[j,k] between b_j and c_k.  Wires treated as ideal (one node per line).

We verify the block-matrix picture by solving raw KCL, and we quantify
what happens when the third family is left floating (sneak paths).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# Random programmed conductances (memristor-ish range, 1–100 microsiemens)
G_ab = rng.uniform(1e-6, 1e-4, (N, N))
G_ac = rng.uniform(1e-6, 1e-4, (N, N))
G_bc = rng.uniform(1e-6, 1e-4, (N, N))

Va = rng.uniform(-0.2, 0.2, N)   # input vector on a-lines
Vc = rng.uniform(-0.2, 0.2, N)   # second input vector on c-lines


def solve_network(Va, Vb=None, Vc=None):
    """Solve KCL. Each of Vb, Vc is either an array of driven voltages
    or None, meaning that family floats. Returns (Vb, Vc, Ib, Ic) where
    I* = current flowing OUT of each line into its driver/TIA."""
    # Node ordering: a0..aN-1, b0.., c0..
    n = 3 * N
    # Laplacian of the tripartite conductance graph
    L = np.zeros((n, n))
    A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    L[A, B] = -G_ab; L[B, A] = -G_ab.T
    L[A, C] = -G_ac; L[C, A] = -G_ac.T
    L[B, C] = -G_bc; L[C, B] = -G_bc.T
    np.fill_diagonal(L, -L.sum(axis=1))

    V = np.zeros(n)
    V[A] = Va
    driven = np.zeros(n, dtype=bool)
    driven[A] = True
    if Vb is not None:
        V[B] = Vb; driven[B] = True
    if Vc is not None:
        V[C] = Vc; driven[C] = True

    free = ~driven
    if free.any():  # solve floating-node voltages: L_ff V_f = -L_fd V_d
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, driven)] @ V[driven])
    I = L @ V  # current injected by each node's source (0 at floating nodes)
    return V[B], V[C], I[B], I[C]


print("=== Mode 1: dual-output MVM  (drive a; b and c at virtual ground) ===")
_, _, Ib, Ic = solve_network(Va, Vb=np.zeros(N), Vc=np.zeros(N))
print("Ib  == G_ab^T Va ?", np.allclose(Ib, -G_ab.T @ Va * -1 - 0))  # Ib out of b
# current flowing from network INTO the b TIAs is -I_source convention; check both
print("max|Ib - (-G_ab^T Va)| =", np.max(np.abs(Ib - (-(G_ab.T @ Va)))))
print("max|Ic - (-G_ac^T Va)| =", np.max(np.abs(Ic - (-(G_ac.T @ Va)))))

print("\n=== Mode 2: fused multiply-add  (drive a AND c; sense b) ===")
_, _, Ib, _ = solve_network(Va, Vb=np.zeros(N), Vc=Vc)
ideal = G_ab.T @ Va + G_bc @ Vc
print("max|(-Ib) - (G_ab^T Va + G_bc Vc)| =", np.max(np.abs(-Ib - ideal)))
print("-Ib   =", np.array2string(-Ib, precision=3))
print("ideal =", np.array2string(ideal, precision=3))

print("\n=== Mode 3: role rotation (drive b, sense a and c) — same fabric ===")
Vb_in = rng.uniform(-0.2, 0.2, N)
# drive b, hold a and c at virtual ground: need a generalized call
def solve_drive_b(Vb_in):
    n = 3 * N
    L = np.zeros((n, n))
    A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    L[A, B] = -G_ab; L[B, A] = -G_ab.T
    L[A, C] = -G_ac; L[C, A] = -G_ac.T
    L[B, C] = -G_bc; L[C, B] = -G_bc.T
    np.fill_diagonal(L, -L.sum(axis=1))
    V = np.zeros(n); V[B] = Vb_in
    I = L @ V
    return I[A], I[C]
Ia, Ic = solve_drive_b(Vb_in)
print("max|(-Ia) - G_ab Vb|   =", np.max(np.abs(-Ia - G_ab @ Vb_in)))
print("max|(-Ic) - G_bc^T Vb| =", np.max(np.abs(-Ic - G_bc.T @ Vb_in)))

print("\n=== Sneak-path warning: drive a, sense b, let c FLOAT ===")
_, Vc_float, Ib_f, _ = solve_network(Va, Vb=np.zeros(N), Vc=None)
ideal_b = G_ab.T @ Va
err = np.abs(-Ib_f - ideal_b)
print("floating c-line voltages:", np.array2string(Vc_float, precision=4))
print("relative output error per b-line:",
      np.array2string(err / np.abs(ideal_b), precision=3))
