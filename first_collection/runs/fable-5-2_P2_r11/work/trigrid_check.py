"""Numerical checks for the tri-grid (triangular-lattice, three wire family) crossbar.

Geometry: families a_i, b_j, c_k (N lines each). In a triangular lattice the three
families meet at triple points satisfying i + j + k = s. For N = 2m+1 and s = 3m the
triple points form a hexagon.

Check 1: node counts / index constraint.
Check 2: passive two-terminal devices (delta at each node), layer c floating:
         full nodal solve vs. Schur-complement formula.
Check 3: three-terminal multiplicative device (c = gate): b-line currents vs. convolution.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2
s = 3 * m

nodes = [(i, j, s - i - j) for i in range(N) for j in range(N) if 0 <= s - i - j < N]
print(f"N = {N}: triple points = {len(nodes)}  (formula (3N^2+1)/4 = {(3*N*N+1)//4}); "
      f"square crossbar with 2N wires has {N*N}; a-b pair crossings total {N*N}")

# ---------- Check 2: passive delta network, c floating -------------------------------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for (i, j, k) in nodes:
    Gab[i, j] = rng.uniform(0.1, 1.0)   # device between a_i and b_j
    Gbc[j, k] = rng.uniform(0.1, 1.0)   # device between b_j and c_k
    Gca[k, i] = rng.uniform(0.1, 1.0)   # device between c_k and a_i

# Full 3N x 3N weighted Laplacian of the tripartite graph, ordering [a, b, c]
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = Gab; W[B, A] = Gab.T
W[B, C] = Gbc; W[C, B] = Gbc.T
W[C, A] = Gca; W[A, C] = Gca.T
L = np.diag(W.sum(1)) - W

Va = rng.uniform(-1, 1, N)
Vb = np.zeros(N)                         # b lines at virtual ground (TIA readout)
# Solve for floating c: L_cc Vc = -(L_ca Va + L_cb Vb)
Vc = np.linalg.solve(L[C, C], -(L[C, A] @ Va + L[C, B] @ Vb))
V = np.concatenate([Va, Vb, Vc])
I = L @ V                                # current injected INTO each terminal
Ib_into_tia = -I[B]                      # current flowing out of b lines into the TIAs

Dc = np.diag(W[C].sum(1))
M_eff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca   # N_b x N_a effective matrix
print("\nCheck 2 (c floating): max |I_b - (G_ba + G_bc Dc^-1 G_ca) V_a| =",
      np.abs(Ib_into_tia - M_eff @ Va).max())
print("   KCL residual on floating c lines:", np.abs(I[C]).max())
print("   rank(G_ba) =", np.linalg.matrix_rank(Gab),
      " rank(M_eff) =", np.linalg.matrix_rank(M_eff))
# floating c wire voltage is a conductance-weighted mean of what it touches
wmean = (Gca @ Va + Gbc.T @ Vb) / W[C].sum(1)
print("   V_c equals conductance-weighted mean of neighbours:", np.allclose(Vc, wmean))

# ---------- Check 3: gated (three-terminal) device, bilinear --------------------------
a = rng.uniform(-1, 1, N)
c = rng.uniform(-1, 1, N)
Ib = np.zeros(N)
for (i, j, k) in nodes:                  # unit transconductance: I = a_i * c_k into b_j
    Ib[j] += a[i] * c[k]
full = np.convolve(a, c)                 # length 2N-1, index n = i + k
expected = np.array([full[s - j] for j in range(N)])
print("\nCheck 3 (uniform gated devices): max |I_b[j] - (a*c)[s-j]| =",
      np.abs(Ib - expected).max())
print("   b lines return convolution indices", [s - j for j in range(N)],
      "of 0..", 2 * N - 2, " -> central 'same' window:",
      np.allclose(Ib[::-1], np.convolve(a, c, mode='same')))

# weighted version: T_ijk = g_ij * delta(i+j+k, s): N^2-ish free parameters, not N^3
g = {(i, j): rng.uniform(0.1, 1) for (i, j, k) in nodes}
T = np.zeros((N, N, N))
for (i, j, k) in nodes:
    T[i, j, k] = g[(i, j)]
print(f"   weighted tensor: {np.count_nonzero(T)} nonzeros out of {N**3} "
      f"(support confined to the plane i+j+k={s})")

# Triode-FET style device: I = beta * (Vg - VT_ij) * Vds  -> convolution minus a matvec
beta = 1.0
VT = np.zeros((N, N))
for (i, j, k) in nodes:
    VT[i, j] = rng.uniform(0.0, 0.5)
Ib2 = np.zeros(N)
for (i, j, k) in nodes:
    Ib2[j] += beta * (c[k] - VT[i, j]) * a[i]
print("   programmable-threshold FET: I_b = conv(a,c) - VT^T a :",
      np.allclose(Ib2, expected - VT.T @ a))
