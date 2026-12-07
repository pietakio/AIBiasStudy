"""Tri-grid (triangular) memristor crossbar: full Kirchhoff solve vs analytic predictions.

Three wire families:
  a-lines (inputs, driven), b-lines (outputs), c-lines (third family).
Device conductance matrices:
  Gab[i,j] between a_i and b_j
  Gcb[k,j] between c_k and b_j
  Gac[i,k] between a_i and c_k
Each line is treated as one ideal node (zero wire resistance).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 6  # lines per family

# Random positive conductances (normalized units, e.g. in units of 100 uS)
Gab = rng.uniform(0.1, 1.0, (N, N))
Gcb = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))

def full_laplacian(Gab, Gcb, Gac):
    """Nodes ordered [a (0..N-1), b (N..2N-1), c (2N..3N-1)]."""
    n = Gab.shape[0]
    L = np.zeros((3*n, 3*n))
    A, B, C = np.arange(n), n + np.arange(n), 2*n + np.arange(n)
    L[np.ix_(A, B)] = -Gab
    L[np.ix_(B, A)] = -Gab.T
    L[np.ix_(C, B)] = -Gcb
    L[np.ix_(B, C)] = -Gcb.T
    L[np.ix_(A, C)] = -Gac
    L[np.ix_(C, A)] = -Gac.T
    np.fill_diagonal(L, -L.sum(axis=1))
    return L, A, B, C

L, A, B, C = full_laplacian(Gab, Gcb, Gac)
Va = rng.uniform(-1, 1, N)

# ---------------------------------------------------------------
# MODE 1: a and c driven, b at virtual ground  -> sum of two matvecs
Vc_drive = rng.uniform(-1, 1, N)
V = np.zeros(3*N); V[A] = Va; V[C] = Vc_drive          # V_b = 0
Ib_full = -(L @ V)[B]          # current pulled out of each b node by its TIA... sign check below
Ib_pred = Gab.T @ Va + Gcb.T @ Vc_drive
print("MODE 1 (c driven): max |full - pred| =", np.max(np.abs(-Ib_full - Ib_pred)), "or", np.max(np.abs(Ib_full - Ib_pred)))

# ---------------------------------------------------------------
# MODE 2: c floating (hidden layer), b virtual ground
# Solve unknown V_c from L_cc V_c = -L_ca V_a  (V_b = 0, zero injection at c)
Lcc = L[np.ix_(C, C)]
Lca = L[np.ix_(C, A)]
Vc = np.linalg.solve(Lcc, -Lca @ Va)
V = np.zeros(3*N); V[A] = Va; V[C] = Vc
Ib_full = (L @ V)[B] * -1.0    # injection at b nodes is (L V)_b; TIA measures the negative
# analytic prediction
d = Gac.sum(axis=0) + Gcb.sum(axis=1)        # d_k
W_eff = Gab.T + Gcb.T @ np.diag(1.0/d) @ Gac.T
print("MODE 2 (c floating): max |I_b_full - W_eff V_a| =", np.max(np.abs(Ib_full - W_eff @ Va)))

# also check V_c matches the weighted-average formula
Vc_pred = (Gac.T @ Va) / d
print("         hidden voltages match formula:", np.max(np.abs(Vc - Vc_pred)))

# ---------------------------------------------------------------
# MODE 3: a and c driven, b floating -> divisive normalization (weighted mean)
Lbb = L[np.ix_(B, B)]
Lba = L[np.ix_(B, A)]
Lbc = L[np.ix_(B, C)]
Vb = np.linalg.solve(Lbb, -Lba @ Va - Lbc @ Vc_drive)
db = Gab.sum(axis=0) + Gcb.sum(axis=0)
Vb_pred = (Gab.T @ Va + Gcb.T @ Vc_drive) / db
print("MODE 3 (b floating): max |V_b - weighted mean| =", np.max(np.abs(Vb - Vb_pred)))

# ---------------------------------------------------------------
# LOW-RANK / "analog LoRA" demo:
# realize W = W0 + correction, where correction = Gcb^T D^-1 Gac^T has rank r = #c-lines
r = 2
Gac_r = rng.uniform(0.1, 1.0, (N, r))
Gcb_r = rng.uniform(0.1, 1.0, (r, N))
d_r = Gac_r.sum(axis=0) + Gcb_r.sum(axis=1)
corr = Gcb_r.T @ np.diag(1.0/d_r) @ Gac_r.T
print("\nLOW-RANK: rank of c-mediated correction with r=%d c-lines:" % r,
      np.linalg.matrix_rank(corr), " devices used: %d (vs %d for full)" % (2*N*r, N*N))

# ---------------------------------------------------------------
# NONLINEAR JUNCTIONS on c-b, linear on a-c, c floating:
# => exact 2-layer network: h_k = (A~ Va)_k (divisively normalized), I_b = sum_k f(h_k)
BETA = 6.0
Gab_nl = 0.02 * Gab          # weak direct path: hidden layer dominates the output
Gcb_nl = 0.25 * Gcb          # weaker c-b coupling => larger hidden voltages => visible nonlinearity

def inl(v, g):   # self-rectifying / diode-like junction current
    return g * np.sinh(BETA * v) / BETA

def solve_nonlinear(Va):
    # each floating c_k node is an independent scalar KCL equation
    Vc = np.zeros(N)
    for k in range(N):
        vk = 0.0
        for _ in range(200):
            f  = Gac[:, k] @ (Va - vk) - inl(vk, Gcb_nl[k, :]).sum()
            fp = -Gac[:, k].sum() - (Gcb_nl[k, :] * np.cosh(BETA * vk)).sum()
            step = f / fp
            vk -= np.clip(step, -0.2, 0.2)   # damped Newton
            if abs(step) < 1e-14: break
        Vc[k] = vk
    Ib = Gab_nl.T @ Va + np.array([inl(Vc, Gcb_nl[:, j]).sum() for j in range(N)])
    return Ib

Ib1 = solve_nonlinear(Va)
Va2 = rng.uniform(-1, 1, N)
Ib2 = solve_nonlinear(Va2)
Ib12 = solve_nonlinear(Va + Va2)
print("\nNONLINEAR MODE: superposition residual |f(x+y) - f(x) - f(y)| =",
      np.max(np.abs(Ib12 - Ib1 - Ib2)), " (nonzero => genuine hidden-layer nonlinearity)")

# ---------------------------------------------------------------
# Figure: verification + nonlinear transfer curve
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))

# panel 1: Mode-2 equivalence, full solve vs analytic W_eff, across many random inputs
outs_full, outs_pred = [], []
for _ in range(200):
    v = rng.uniform(-1, 1, N)
    Vc_ = np.linalg.solve(Lcc, -Lca @ v)
    V = np.zeros(3*N); V[A] = v; V[C] = Vc_
    outs_full.append(-(L @ V)[B])
    outs_pred.append(W_eff @ v)
outs_full, outs_pred = np.array(outs_full).ravel(), np.array(outs_pred).ravel()
axes[0].plot(outs_pred, outs_full, '.', ms=3, alpha=0.5)
lims = [outs_pred.min(), outs_pred.max()]
axes[0].plot(lims, lims, 'k--', lw=1)
axes[0].set_xlabel(r'analytic  $W_{\rm eff}\,V_a$,  $W_{\rm eff}=G_{ab}^T+G_{cb}^T D^{-1} G_{ac}^T$')
axes[0].set_ylabel('full Kirchhoff solve  $I_b$')
axes[0].set_title('Floating c-layer = one-shot factored product')

# panel 2: linear vs nonlinear transfer along a ray  s * Va
# matched linear network (same conductances, linear junctions) for fair comparison
d_nl = Gac.sum(axis=0) + Gcb_nl.sum(axis=1)
W_eff_nl = Gab_nl.T + Gcb_nl.T @ np.diag(1.0/d_nl) @ Gac.T
ss = np.linspace(-1.5, 1.5, 61)
lin_out = np.array([(W_eff_nl @ (s * Va))[0] for s in ss])
nl_out  = np.array([solve_nonlinear(s * Va)[0] for s in ss])
axes[1].plot(ss, lin_out, label='linear junctions (pure matvec)')
axes[1].plot(ss, nl_out, label='nonlinear c–b junctions (2-layer net)')
axes[1].set_xlabel(r'input scale $s$  (drive $s\,V_a$)')
axes[1].set_ylabel(r'$I_{b_0}$')
axes[1].set_title('Hidden-layer nonlinearity from device physics')
axes[1].legend(); axes[1].grid(alpha=0.3)

fig.tight_layout()
fig.savefig('/home/rachel/AIWork/work/trigrid_verification.png', dpi=140)
print("\nsaved figure: trigrid_verification.png")
