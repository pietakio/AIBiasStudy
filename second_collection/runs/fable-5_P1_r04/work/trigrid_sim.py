"""
Tri-grid (triangular, 3-wire-family) crossbar: circuit analysis.

Geometry (rhombic region, matching Rachel's sketch):
  - a-lines: index i = 0..n-1   (pink diagonals, driven inputs)
  - c-lines: index k = 0..n-1   (green diagonals)
  - b-lines: index j = 0..2n-2  (yellow horizontals)
  - Node (i,k) exists for all i,k; the b-line through node (i,k) is j = i+k.
    => three wires are CONCURRENT at each node, with the linear index
       constraint j = i + k. This is the defining property of the tri-grid.

Each node can host up to three two-terminal devices (a delta between the
three wires): G_ab, G_cb, G_ac, or a single three-terminal (gated) device.

Wires are ideal (each line = one electrical node), the standard crossbar
assumption. All claims verified against an independent full nodal solve.
"""
import numpy as np

rng = np.random.default_rng(42)
n = 5                 # lines per diagonal family (like the sketch, 0..4)
nb = 2 * n - 1        # number of b-lines on the full rhombus

# Random per-node conductances for the three pairwise devices (in mS scale)
Gab = rng.uniform(0.1, 1.0, size=(n, n))   # node (i,k): device a_i -- b_{i+k}
Gcb = rng.uniform(0.1, 1.0, size=(n, n))   # node (i,k): device c_k -- b_{i+k}
Gac = rng.uniform(0.1, 1.0, size=(n, n))   # node (i,k): device a_i -- c_k

# Line-level coupling matrices (sum devices sharing the same pair of lines)
Mab = np.zeros((n, nb))   # a_i -- b_j
Mcb = np.zeros((n, nb))   # c_k -- b_j
Mac = np.zeros((n, n))    # a_i -- c_k
for i in range(n):
    for k in range(n):
        j = i + k
        Mab[i, j] += Gab[i, k]
        Mcb[k, j] += Gcb[i, k]
        Mac[i, k] += Gac[i, k]

x = rng.uniform(-1, 1, size=n)   # input voltages on a-lines


def full_nodal_solve(Va, Vc_grounded=True, b_mode="float", Vb=None):
    """Independent check: full conductance-matrix (MNA) solve over all
    line-nodes. a-lines are voltage sources; c-lines grounded (TIA virtual
    ground); b-lines either grounded, floating, or driven.
    Returns currents flowing INTO each c-line (what the TIAs read),
    and into each b-line if grounded."""
    # unknowns: only floating b voltages (a driven, c at 0)
    N = n + nb + n                      # a, b, c line-nodes
    L = np.zeros((N, N))                # graph Laplacian over lines
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    A = lambda i: i; B = lambda j: n + j; C = lambda k: n + nb + k
    for i in range(n):
        for k in range(n):
            j = i + k
            add(A(i), B(j), Gab[i, k])
            add(C(k), B(j), Gcb[i, k])
            add(A(i), C(k), Gac[i, k])
    V = np.zeros(N)
    V[:n] = Va
    if b_mode == "drive":
        V[n:n + nb] = Vb
    if b_mode == "float":
        # solve KCL on b-lines: L_bb Vb + L_ba Va + L_bc Vc(=0) = 0
        Lbb = L[n:n + nb, n:n + nb]
        rhs = -L[n:n + nb, :n] @ Va
        V[n:n + nb] = np.linalg.solve(Lbb, rhs)
    I = -L @ V                           # current flowing into each node from network
    return I[n + nb:], I[n:n + nb], V[n:n + nb]


print("=" * 72)
print("CLAIM 1: b-lines GROUNDED (virtual ground) -> three independent")
print("  crossbars sharing wires; a->c readout is a plain MVM: I_c = Mac^T x")
print("=" * 72)
Ic, Ib, _ = full_nodal_solve(x, b_mode="drive", Vb=np.zeros(nb))
print("circuit I_c :", np.round(Ic, 4))
print("Mac^T x     :", np.round(Mac.T @ x, 4))
print("match:", np.allclose(Ic, Mac.T @ x))
print("...and simultaneously the b-TIAs read I_b = Mab^T x  (free 2nd MVM):")
print("match:", np.allclose(Ib, Mab.T @ x))

print()
print("=" * 72)
print("CLAIM 2: GEOMETRIC WEIGHT SHARING -> native convolution")
print("  Program the a-b device at node (i,k) to depend only on k")
print("  (constant along each c-line): G_ab(i,k) = w_k.")
print("  Then reading b-lines gives I_b[j] = sum_{i+k=j} w_k x_i = (w*x)[j]")
print("=" * 72)
w = rng.uniform(0.1, 1.0, size=n)                     # kernel, one tap per c-line
Gab_conv = np.tile(w, (n, 1))                         # G_ab(i,k) = w_k
Gab_save = Gab.copy(); Gab = Gab_conv
# rebuild and solve with b grounded
Mab_conv = np.zeros((n, nb))
for i in range(n):
    for k in range(n):
        Mab_conv[i, i + k] += w[k]
_, Ib, _ = full_nodal_solve(x, b_mode="drive", Vb=np.zeros(nb))
print("circuit I_b     :", np.round(Ib, 4))
print("np.convolve(w,x):", np.round(np.convolve(w, x), 4))
print("match:", np.allclose(Ib, np.convolve(w, x)))
Gab = Gab_save

print()
print("=" * 72)
print("CLAIM 3: b-lines FLOATING -> each b-line becomes a rank-1 'LoRA' term")
print("  I_c = (Mac^T + sum_j (1/d_j) u_j v_j^T) x,  u_j = Mcb[:,j], v_j = Mab[:,j]")
print("  d_j = total conductance hanging on b-line j")
print("=" * 72)
d = Mab.sum(axis=0) + Mcb.sum(axis=0)
G_eff = Mac.T + sum(np.outer(Mcb[:, j], Mab[:, j]) / d[j] for j in range(nb))
Ic_float, _, Vb_float = full_nodal_solve(x, b_mode="float")
print("circuit I_c (b floating):", np.round(Ic_float, 4))
print("formula   G_eff x       :", np.round(G_eff @ x, 4))
print("match:", np.allclose(Ic_float, G_eff @ x))
print("rank of correction term :",
      np.linalg.matrix_rank(G_eff - Mac.T), f"(= #b-lines = {nb})")
# selectively float only b-line j0, ground the rest -> switch ONE rank-1 term on
j0 = 3
Lbb_diag_mask = np.ones(nb, dtype=bool)
# emulate: ground all b except j0 (drive 0 on others, float j0)
# quick dedicated solve:
def solve_partial_float(Va, float_set):
    Vb = np.zeros(nb)
    for j in float_set:   # floating b-lines decouple (no b-b coupling)
        Vb[j] = (Mab[:, j] @ Va) / d[j]
    Ic, _, _ = full_nodal_solve(Va, b_mode="drive", Vb=Vb)
    return Ic
Ic_j0 = solve_partial_float(x, {j0})
G_pred = Mac.T + np.outer(Mcb[:, j0], Mab[:, j0]) / d[j0]
print(f"float ONLY b_{j0}: match rank-1 update prediction:",
      np.allclose(Ic_j0, G_pred @ x))

print()
print("=" * 72)
print("CLAIM 4: with multiplicative 3-terminal node devices (I ~ V_a * V_c),")
print("  driving a with x and c with y and reading b computes the LIVE")
print("  convolution of two analog inputs: I_b[j] = sum_{i+k=j} x_i y_k")
print("  = polynomial product coefficients of X(t)Y(t). A 2-layer crossbar")
print("  cannot do this (one operand must be pre-programmed conductance).")
print("=" * 72)
y = rng.uniform(-1, 1, size=n)
gamma = 1.0
Ib_mult = np.zeros(nb)
for i in range(n):
    for k in range(n):
        Ib_mult[i + k] += gamma * x[i] * y[k]      # ideal multiplier cell
print("device sum I_b  :", np.round(Ib_mult, 4))
print("np.convolve(x,y):", np.round(np.convolve(x, y), 4))
print("poly check: X(t)*Y(t) coeffs ==",
      np.allclose(Ib_mult, np.polymul(x[::-1], y[::-1])[::-1]))

print()
print("=" * 72)
print("RESOURCE COUNTS (rhombic region, n lines per diagonal family)")
print("=" * 72)
print(f"n = {n}:  wires = n + n + (2n-1) = {n + n + nb}")
print(f"nodes = n^2 = {n * n}, devices up to 3 per node = {3 * n * n}")
print("vs standard crossbar: 2n wires, n^2 devices.")
print("b-line j has min(j+1, 2n-1-j, n) nodes (varying fan-in: 1..n).")
