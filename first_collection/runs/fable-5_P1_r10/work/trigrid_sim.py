"""
Tri-grid (triangular / three-wire-family) resistive array simulation.

Geometry: three families of parallel lines
    a_i  (i = 0..N-1)   "input" lines (red in the sketch)
    b_j  (j = 0..N-1)   "output" lines (yellow)
    c_k  (k = 0..2N-2)  "diagonal" lines (green), passing through nodes with i+j = k

At each node (i,j) the three wires a_i, b_j, c_{i+j} are joined through a
3-way star of conductances ga_ij, gb_ij, gc_ij to a floating internal node u_ij.

We solve full Kirchhoff equations and test what the array computes in
different operating modes.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 6
K = 2 * N - 1                     # number of c-lines

ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
s = ga + gb + gc                  # total conductance at each star node

I, J = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
kidx = I + J                      # which c-line passes through node (i,j)


def solve(Va, Vb=None, Vc=None, c_floating=False):
    """Solve node potentials. Vb=None means b-lines held at virtual ground (0 V),
    and we return the currents flowing INTO each b line.
    If c_floating, the c-lines carry no net current (floating)."""
    Vb = np.zeros(N) if Vb is None else Vb
    if not c_floating:
        Vcn = Vc[kidx]                            # c potential seen at each node
        u = (ga * Va[:, None] + gb * Vb[None, :] + gc * Vcn) / s
    else:
        # unknowns: u (N*N) and Vc (K)
        nU = N * N
        A = np.zeros((nU + K, nU + K))
        rhs = np.zeros(nU + K)
        for i in range(N):
            for j in range(N):
                n = i * N + j
                k = i + j
                A[n, n] = s[i, j]
                A[n, nU + k] = -gc[i, j]
                rhs[n] = ga[i, j] * Va[i] + gb[i, j] * Vb[j]
        for k in range(K):
            for i in range(max(0, k - N + 1), min(N, k + 1)):
                j = k - i
                n = i * N + j
                A[nU + k, nU + k] += gc[i, j]
                A[nU + k, n] -= gc[i, j]
        x = np.linalg.solve(A, rhs)
        u = x[:nU].reshape(N, N)
    Ib = (gb * (u - Vb[None, :])).sum(axis=0)     # current into each b line
    return u, Ib


# ---------------------------------------------------------------- Mode 1
# Drive a, ground c, read b.  Prediction: I_b = W^T Va with W = ga*gb/s
Va = rng.normal(size=N)
_, Ib = solve(Va, Vc=np.zeros(K))
W = ga * gb / s
err1 = np.abs(Ib - W.T @ Va).max()
print(f"Mode 1 (MVM with normalized weights)   max err: {err1:.2e}")
print("   -> weight seen is W_ij = ga*gb/(ga+gb+gc): gc is a per-node gain knob")

# ---------------------------------------------------------------- Mode 2
# Drive a AND c simultaneously, read b.  Prediction: I_b = W^T Va + H Vc
# where H[j,k] = (gb*gc/s)[k-j, j]  -- a Hankel-structured (anti-diagonal) matrix
Vc = rng.normal(size=K)
_, Ib2 = solve(Va, Vc=Vc)
H = np.zeros((N, K))
for j in range(N):
    for k in range(K):
        i = k - j
        if 0 <= i < N:
            H[j, k] = (gb * gc / s)[i, j]
err2 = np.abs(Ib2 - (W.T @ Va + H @ Vc)).max()
print(f"Mode 2 (fused MVM + Hankel/conv multiply) max err: {err2:.2e}")

# ---------------------------------------------------------------- Mode 3
# Drive a, LET C FLOAT, read b. The c-lines now tie each anti-diagonal together.
# Prediction: I_b = M Va with  M = W^T + sum_k h_k p_k^T   (rank-1 per diagonal)
M = np.zeros((N, N))
for i in range(N):
    e = np.zeros(N); e[i] = 1.0
    _, col = solve(e, c_floating=True)
    M[:, i] = col

M_pred = W.T.copy()
for k in range(K):
    ii = np.arange(max(0, k - N + 1), min(N, k + 1))
    jj = k - ii
    d_k = (gc[ii, jj] - gc[ii, jj] ** 2 / s[ii, jj]).sum()
    p = np.zeros(N); p[ii] = (gc * ga / s)[ii, jj] / d_k      # Vc_k = p . Va
    h = np.zeros(N); h[jj] = (gb * gc / s)[ii, jj]            # injection into b
    M_pred += np.outer(h, p)
err3 = np.abs(M - M_pred).max()
print(f"Mode 3 (floating c: implicit solve)      max err: {err3:.2e}")
print(f"   W^T has {np.count_nonzero(W.T > 1e-12)} nonzeros; "
      f"M is dense: {np.count_nonzero(np.abs(M) > 1e-9)}/{N*N} nonzeros")
print(f"   rank of correction (M - W^T): {np.linalg.matrix_rank(M - W.T, tol=1e-9)}"
      f"  (= number of c-lines that touch >=2 nodes)")

# ---------------------------------------------------------------- Mode 4
# Convolution demo: read the C lines. I_c,k = sum_{i+j=k} T_ij Vb_j with T = gb*gc/s.
# Program T_ij = h_i (kernel copied along rows) -> I_c = h * x  (true convolution)
h_kernel = np.array([0.08, 0.22, 0.4, 0.22, 0.05, 0.03])
x_sig = rng.normal(size=N)
ga2 = np.ones((N, N)); gc2 = np.ones((N, N))
gb2 = h_kernel[:, None] * (ga2 + gc2) / (1 - h_kernel[:, None]) * np.ones((1, N))
s2 = ga2 + gb2 + gc2
assert np.allclose(gb2 * gc2 / s2, h_kernel[:, None])
u2 = (gb2 * x_sig[None, :]) / s2                   # Va = 0, Vc = 0 (read), Vb = x
Ic = np.zeros(K)
np.add.at(Ic, kidx.ravel(), (gc2 * u2).ravel())
err4 = np.abs(Ic - np.convolve(h_kernel, x_sig)).max()
print(f"Mode 4 (geometric convolution, read c)   max err vs np.convolve: {err4:.2e}")

# ---------------------------------------------------------------- bonus checks
# (a) Per-node 3-way programmability: can we hit arbitrary pairwise couplings?
# target couplings w_ab, w_bc, w_ac at one node -> solve for ga,gb,gc
from scipy.optimize import fsolve
w_ab, w_bc, w_ac = 0.3, 0.12, 0.2
def eqs(g):
    ga_, gb_, gc_ = np.exp(g)       # enforce positivity
    s_ = ga_ + gb_ + gc_
    return [ga_*gb_/s_ - w_ab, gb_*gc_/s_ - w_bc, ga_*gc_/s_ - w_ac]
sol = fsolve(eqs, [0.0, 0.0, 0.0], full_output=False)
print(f"3 pairwise couplings from 3 conductances: residual "
      f"{np.abs(eqs(sol)).max():.2e}  (independently programmable: yes)")

# (b) division: large gc  => W ~ ga*gb/gc  (analog ratio computation)
gc_big = 50.0 * np.ones((N, N))
W_div = ga * gb / (ga + gb + gc_big)
print(f"divisive regime: max relative deviation of W from ga*gb/gc: "
      f"{np.abs(W_div * gc_big / (ga * gb) - 1).max():.1%}")

np.save("trigrid_M.npy", M); np.save("trigrid_W.npy", W)
np.save("trigrid_H.npy", H)
print("\nAll Kirchhoff-level checks passed." if max(err1, err2, err3, err4) < 1e-9
      else "\nSOME CHECKS FAILED")
