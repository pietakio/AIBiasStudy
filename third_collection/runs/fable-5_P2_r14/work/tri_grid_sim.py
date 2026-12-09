"""
Tri-grid (three-direction planar crossbar) analysis.

Geometry: lattice nodes indexed (i, j), i, j in 0..N-1.
  - a-line i   (one of N)      passes through nodes {(i, j) : all j}
  - b-line j   (one of N)      passes through nodes {(i, j) : all i}
  - c-line k   (one of 2N-1)   passes through nodes {(i, j) : i + j = k}
This is the concurrency constraint of three families of parallel lines in
the plane: a_i, b_j, c_k meet at a point iff i + j = k (up to offset/sign).

Experiment 1 (passive devices): each node carries a resistive Y
(g_a, g_b, g_c from the three lines to an internal node). Full nodal
analysis. Claims to verify:
  (1a) The network is a LINEAR map V -> I (superposition holds exactly),
       i.e. computational class = matrix-vector multiply, same as a 2D
       crossbar.
  (1b) With b-lines held at virtual ground, the a->c transfer matrix is
       exactly the Y-Delta value  G_ac(i,k) = g_a*g_c/(g_a+g_b+g_c) at
       node (i, k-i): pairwise couplings with a product constraint, NOT
       an independent third degree of freedom.
  (1c) With b-lines floating, the map is still linear but the transfer
       matrix is polluted by inter-row coupling through the b-lines
       (the tri-grid's version of sneak paths).

Experiment 2 (three-terminal devices): node (i,j) sources a current
I = gm * x_i * w_j into c-line k=i+j (a-line carries live signal x,
b-line carries live signal w, c-lines at virtual ground). Claim:
  (2) I_c[k] = gm * sum_{i+j=k} x_i w_j  = gm * (x * w)[k]
      -> single-shot LINEAR CONVOLUTION of two live analog vectors,
      with exactly 2N-1 output lines = length of the full convolution.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5

# per-node Y conductances (random positive, like programmed memristors)
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))

# ---------------- Experiment 1: passive tri-grid, full nodal analysis ----
def solve_passive(Va, b_floating):
    """Unknowns: N*N internal node voltages (+ N b-line voltages if floating).
    a-lines driven at Va, c-lines at virtual ground (0 V).
    Returns currents flowing into each c-line (2N-1 of them)."""
    nInt = N * N
    nUnk = nInt + (N if b_floating else 0)
    G = np.zeros((nUnk, nUnk))
    rhs = np.zeros(nUnk)
    idx = lambda i, j: i * N + j
    for i in range(N):
        for j in range(N):
            m = idx(i, j)
            G[m, m] += ga[i, j] + gb[i, j] + gc[i, j]
            rhs[m] += ga[i, j] * Va[i]          # a-line source
            # c-line at 0 V: no rhs term
            if b_floating:
                bj = nInt + j
                G[m, bj] -= gb[i, j]
                G[bj, m] -= gb[i, j]
                G[bj, bj] += gb[i, j]
            # else b-line at 0 V: no rhs term
    V = np.linalg.solve(G, rhs)
    Ic = np.zeros(2 * N - 1)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += gc[i, j] * V[idx(i, j)]   # current into grounded c-line
    return Ic

def transfer_matrix(b_floating):
    T = np.zeros((2 * N - 1, N))
    for i in range(N):
        e = np.zeros(N); e[i] = 1.0
        T[:, i] = solve_passive(e, b_floating)
    return T

# (1a) superposition check
x1, x2 = rng.normal(size=N), rng.normal(size=N)
al, be = 1.7, -0.6
lin_err = np.max(np.abs(solve_passive(al * x1 + be * x2, True)
                        - al * solve_passive(x1, True) - be * solve_passive(x2, True)))
print(f"(1a) superposition error (b floating, worst case): {lin_err:.2e}")

# (1b) virtual-ground b-lines -> exact Y-Delta pairwise couplings
T_vg = transfer_matrix(b_floating=False)
T_pred = np.zeros_like(T_vg)
for i in range(N):
    for j in range(N):
        T_pred[i + j, i] += ga[i, j] * gc[i, j] / (ga[i, j] + gb[i, j] + gc[i, j])
print(f"(1b) ||T_sim - T_YDelta|| (b grounded): {np.max(np.abs(T_vg - T_pred)):.2e}")

# (1c) floating b-lines -> still linear, but transfer matrix polluted
T_fl = transfer_matrix(b_floating=True)
print(f"(1c) relative change of transfer matrix when b floats: "
      f"{np.linalg.norm(T_fl - T_vg) / np.linalg.norm(T_vg):.1%}  (sneak-path loading)")

# ---------------- Experiment 2: three-terminal (multiplicative) nodes ----
x = rng.normal(size=N)   # live signal on a-lines
w = rng.normal(size=N)   # live signal on b-lines
gm = 0.37
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic[i + j] += gm * x[i] * w[j]
conv_err = np.max(np.abs(Ic - gm * np.convolve(x, w)))
print(f"(2)  tri-grid output vs np.convolve(x, w): max error {conv_err:.2e}")
print(f"     output lines = {2*N-1} = 2N-1 = full convolution length. x*w =")
print("     ", np.round(Ic / gm, 4))
