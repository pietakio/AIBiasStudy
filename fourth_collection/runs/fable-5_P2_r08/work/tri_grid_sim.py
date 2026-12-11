"""
Tri-grid (three-line-family) resistive network: nodal analysis.

Model: three line families
  a-lines : i = 0..N-1   (inputs in the sketch, pink)
  b-lines : j = 0..N-1   (horizontal readout lines, yellow)
  c-lines : k = 0..2N-2  (diagonals, green), with the geometric
                         concurrency constraint k = i + j.

At each lattice node (i,j) the most general *passive linear* junction is a
delta (triangle) of three two-terminal conductances:
  gab[i,j] between a_i and b_j
  gac[i,j] between a_i and c_{i+j}
  gbc[i,j] between b_j and c_{i+j}
(Any linear 3-terminal element is equivalent to such a delta/star.)

We verify four operating modes:
  1) c grounded            -> I_b = Gab^T Va              (plain MVM)
  2) a and c driven        -> I_b = Gab^T Va + Gbc Vc     (fused double-MVM)
  3) c floating            -> I_b = (Gab^T + Gbc D^-1 Gac^T) Va
                              (Schur complement: passive matrix *product*)
  4) a driven, c read      -> I_c = convolution of Va with kernel h
                              when gac[i,j] = h[j]        (Toeplitz by wiring)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1          # number of diagonals needed to cover an NxN rhombus
nT = N + N + K         # total terminal lines
ia = lambda i: i
ib = lambda j: N + j
ic = lambda k: 2 * N + k


def build_L(gab, gac, gbc):
    L = np.zeros((nT, nT))

    def add(p, q, g):
        L[p, p] += g
        L[q, q] += g
        L[p, q] -= g
        L[q, p] -= g

    for i in range(N):
        for j in range(N):
            k = i + j
            add(ia(i), ib(j), gab[i, j])
            add(ia(i), ic(k), gac[i, j])
            add(ib(j), ic(k), gbc[i, j])
    return L


def aggregate(gab, gac, gbc):
    """Line-to-line coupling matrices implied by the node conductances."""
    Gab = gab.copy()                       # N x N  (a_i -- b_j)
    Gac = np.zeros((N, K))                 # a_i -- c_k
    Gbc = np.zeros((N, K))                 # b_j -- c_k
    for i in range(N):
        for j in range(N):
            Gac[i, i + j] += gac[i, j]
            Gbc[j, i + j] += gbc[i, j]
    return Gab, Gac, Gbc


def run(L, Va, Vc=None, float_c=False):
    """Drive a-lines; b-lines at virtual ground; c driven, grounded or floating.
    Returns (I_b, I_c_or_None, V_c_solved_or_None)."""
    V = np.zeros(nT)
    V[:N] = Va
    A = np.arange(N); B = N + np.arange(N); C = 2 * N + np.arange(K)
    if float_c:
        # zero injected current on floating c-lines: L[C,:] V = 0
        Vc_sol = np.linalg.solve(L[np.ix_(C, C)], -L[np.ix_(C, A)] @ Va)
        V[C] = Vc_sol
        Ib = -(L @ V)[B]
        return Ib, None, Vc_sol
    if Vc is not None:
        V[C] = Vc
    Iall = L @ V
    return -Iall[B], -Iall[C], None


# ---- programmed conductances (mS-scale arbitrary units) --------------------
gab = np.where(np.abs(np.subtract.outer(range(N), range(N))) <= 1,
               rng.uniform(0.2, 1.0, (N, N)), 0.0)        # banded, for contrast
gac = rng.uniform(0.2, 1.0, (N, N))
gbc = rng.uniform(0.2, 1.0, (N, N))
L = build_L(gab, gac, gbc)
Gab, Gac, Gbc = aggregate(gab, gac, gbc)
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, K)

print("== Mode 1: c grounded -> plain MVM ==")
Ib, _, _ = run(L, Va, Vc=np.zeros(K))
err = np.max(np.abs(Ib - Gab.T @ Va))
print(f"   max |I_b - Gab^T Va|            = {err:.3e}")

print("== Mode 2: a and c driven -> fused double-MVM ==")
Ib, _, _ = run(L, Va, Vc=Vc)
err = np.max(np.abs(Ib - (Gab.T @ Va + Gbc @ Vc)))
print(f"   max |I_b - (Gab^T Va + Gbc Vc)| = {err:.3e}")

print("== Mode 2b: dual readout (b and c both virtual ground) ==")
Ib, Icur, _ = run(L, Va, Vc=np.zeros(K))
err_b = np.max(np.abs(Ib - Gab.T @ Va))
err_c = np.max(np.abs(Icur - Gac.T @ Va))
print(f"   I_b = Gab^T Va  (err {err_b:.1e}),  I_c = Gac^T Va  (err {err_c:.1e})  simultaneously")

print("== Mode 3: c floating -> Schur complement (matrix product) ==")
Ib_f, _, Vc_f = run(L, Va, float_c=True)
d = Gac.sum(axis=0) + Gbc.sum(axis=0)          # total conductance per c-line
M_pred = Gab.T + Gbc @ np.diag(1.0 / d) @ Gac.T
err = np.max(np.abs(Ib_f - M_pred @ Va))
print(f"   max |I_b - (Gab^T + Gbc D^-1 Gac^T) Va| = {err:.3e}")
corr = Gbc @ np.diag(1.0 / d) @ Gac.T
print(f"   programmed Gab^T: {np.count_nonzero(Gab.T)}/25 nonzero (banded)")
print(f"   effective matrix: {np.count_nonzero(np.abs(M_pred) > 1e-12)}/25 nonzero (densified)")
print(f"   ||correction||_F / ||Gab||_F = {np.linalg.norm(corr)/np.linalg.norm(Gab):.3f}")

print("== Mode 4: convolution by geometry (k = i + j) ==")
h = np.array([0.1, 0.5, 1.0, 0.5, 0.1])        # kernel stored along b-rows
gac_conv = np.tile(h, (N, 1))                  # gac[i,j] = h[j]
L2 = build_L(np.zeros((N, N)), gac_conv, np.zeros((N, N)))
_, Ic2, _ = run(L2, Va, Vc=np.zeros(K))
err = np.max(np.abs(Ic2 - np.convolve(Va, h)))
print(f"   max |I_c - convolve(Va, h)|     = {err:.3e}")
print(f"   I_c            = {np.array2string(Ic2, precision=4)}")
print(f"   np.convolve    = {np.array2string(np.convolve(Va, h), precision=4)}")

# ---- figure ----------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
for ax, (Mat, title) in zip(axes, [
        (Gab.T, r"programmed $G_{ab}^{T}$ (banded)"),
        (corr,  r"sneak-path term $G_{bc}D^{-1}G_{ac}^{T}$"),
        (M_pred, r"effective matrix, $c$ floating")]):
    im = ax.imshow(Mat, cmap="viridis")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("a-line i"); ax.set_ylabel("b-line j")
    fig.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle("Tri-grid, floating-diagonal mode: passive matrix-product formation", y=1.02)
fig.tight_layout()
fig.savefig("tri_grid_matrices.png", dpi=150, bbox_inches="tight")
print("saved tri_grid_matrices.png")
