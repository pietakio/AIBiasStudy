"""
Tri-grid (triangular three-family) resistive network simulator.
Families: a_0..a_{N-1}, c_0..c_{N-1}, b_0..b_{2N-2}.
Node (i,k) sits at crossing of a_i and c_k, which lies ON line b_{i+k}.
Each node is a Y-star: internal node m(i,k) connects to a_i (g_a), b_{i+k} (g_b), c_k (g_c).

We solve exact Kirchhoff (Laplacian) equations: some wires driven (known V),
some grounded (V=0, we read current), some floating (no external current).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
NB = 2 * N - 1  # 9 b-lines for the full untruncated tri-grid

# ---- build node/wire indexing -------------------------------------------
# wires: a (N), b (NB), c (N); then internal star nodes (N*N)
nA, nB, nC = N, NB, N
nW = nA + nB + nC
nInt = N * N
nTot = nW + nInt

def A(i): return i
def B(j): return nA + j
def C(k): return nA + nB + k
def M(i, k): return nW + i * N + k

def build_laplacian(gA, gB, gC):
    """gA,gB,gC: (N,N) arrays of the three star conductances per node (i,k)."""
    L = np.zeros((nTot, nTot))
    def add_edge(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for k in range(N):
            j = i + k
            m = M(i, k)
            add_edge(A(i), m, gA[i, k])
            add_edge(B(j), m, gB[i, k])
            add_edge(C(k), m, gC[i, k])
    return L

def solve(L, driven, vdriven, grounded):
    """driven: list of wire indices with known voltages vdriven.
    grounded: wire indices held at 0 (virtual ground; we return their currents).
    Everything else (incl. internal nodes) floats. Returns (V_all, I_into_grounded)."""
    known = list(driven) + list(grounded)
    vknown = np.concatenate([vdriven, np.zeros(len(grounded))])
    unknown = [n for n in range(nTot) if n not in known]
    Luu = L[np.ix_(unknown, unknown)]
    Luk = L[np.ix_(unknown, known)]
    Vu = np.linalg.solve(Luu, -Luk @ vknown)
    Vall = np.zeros(nTot)
    Vall[unknown] = Vu
    Vall[known] = vknown
    # current flowing INTO each grounded wire from the network = -(L V)_g
    I = -(L @ Vall)[grounded]
    return Vall, I

report = []

# ========== MODE 1: native convolution ====================================
# Program every node on "diagonal" k' = k so that the effective a_i -> b_{i+k}
# conductance equals kernel w[k]. Use g_c ~ 0 (c-branch parked), g_a=g_b=2w[k]
# (series pair -> w[k]).
w = np.array([0.5, 2.0, 3.0, 2.0, 0.5])          # kernel (conductance units)
x = rng.uniform(-1, 1, N)                         # input signal (volts)

gA = np.tile(2 * w, (N, 1))     # gA[i,k] = 2w[k]
gB = np.tile(2 * w, (N, 1))
gC = np.full((N, N), 1e-12)     # c-branch effectively open
L = build_laplacian(gA, gB, gC)
_, Ib = solve(L, [A(i) for i in range(N)], x,
              [B(j) for j in range(NB)] + [C(k) for k in range(N)])
Ib = Ib[:NB]
conv_ref = np.convolve(x, w)                      # length 2N-1 = 9
report.append(("MODE 1: I_b vs np.convolve(x,w)",
               np.max(np.abs(Ib - conv_ref))))
mode1 = (Ib, conv_ref)

# ========== MODE 2: fused multiply-add I_b = M_ba x + M_bc y ==============
# Random weights everywhere; drive a AND c, read b at virtual ground.
gA = rng.uniform(0.2, 2.0, (N, N))
gB = rng.uniform(0.2, 2.0, (N, N))
gC = rng.uniform(0.2, 2.0, (N, N))
L = build_laplacian(gA, gB, gC)

# effective pairwise (delta) conductances from star-delta transform
s = gA + gB + gC
gab = gA * gB / s   # couples a_i -- b_{i+k}
gbc = gB * gC / s   # couples b_{i+k} -- c_k
gca = gC * gA / s   # couples c_k -- a_i

# effective matrices
Mba = np.zeros((NB, N)); Mbc = np.zeros((NB, N)); Mca = np.zeros((N, N))
Db = np.zeros(NB)  # total conductance hanging on each b wire
for i in range(N):
    for k in range(N):
        j = i + k
        Mba[j, i] += gab[i, k]
        Mbc[j, k] += gbc[i, k]
        Mca[k, i] += gca[i, k]
        Db[j]    += gab[i, k] + gbc[i, k]

x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)
_, Ib = solve(L, [A(i) for i in range(N)] + [C(k) for k in range(N)],
              np.concatenate([x, y]), [B(j) for j in range(NB)])
report.append(("MODE 2: I_b vs  M_ba x + M_bc y",
               np.max(np.abs(Ib - (Mba @ x + Mbc @ y)))))

# banded (Toeplitz-support) structure of M_ba
mode2_Mba = Mba.copy()

# ========== MODE 3: float b -> matrix composition + skip (Schur) ==========
# Drive a, let b FLOAT, ground c.  Prediction:
#   I_c = ( M_ca + M_cb diag(Db)^-1 M_ba ) x      (Schur complement!)
Mcb = Mbc.T
_, Ic = solve(L, [A(i) for i in range(N)], x, [C(k) for k in range(N)])
Schur = Mca + Mcb @ np.diag(1.0 / Db) @ Mba
report.append(("MODE 3: I_c vs (M_ca + M_cb D^-1 M_ba) x",
               np.max(np.abs(Ic - Schur @ x))))

# sanity: composed term is a genuine 2-hop matrix product (not low-rank trivial)
comp = Mcb @ np.diag(1.0 / Db) @ Mba
report.append(("MODE 3: rank of composed term M_cb D^-1 M_ba",
               np.linalg.matrix_rank(comp)))

for name, val in report:
    print(f"{name:55s} -> {val}")

# ---------------- figure ---------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(14, 4))

ax = axes[0]
Ib1, conv_ref = mode1
ax.stem(np.arange(NB) - 0.08, conv_ref, linefmt='C0-', markerfmt='C0o',
        basefmt=' ', label='np.convolve(x, w)')
ax.stem(np.arange(NB) + 0.08, Ib1, linefmt='C3--', markerfmt='C3x',
        basefmt=' ', label='tri-grid currents $I_b$')
ax.set_title('Mode 1: native convolution\n(geometry computes $j=i+k$)')
ax.set_xlabel('b-line index $j$'); ax.set_ylabel('current')
ax.legend(fontsize=8)

ax = axes[1]
im = ax.imshow(mode2_Mba, cmap='viridis', aspect='auto')
ax.set_title('Effective $a\\to b$ matrix $M_{ba}$\n(banded Toeplitz support, from geometry)')
ax.set_xlabel('a-line $i$'); ax.set_ylabel('b-line $j$')
plt.colorbar(im, ax=ax, fraction=0.046)

ax = axes[2]
ax.plot(Schur @ x, Ic, 'o', color='C2')
lims = [min((Schur @ x).min(), Ic.min()), max((Schur @ x).max(), Ic.max())]
ax.plot(lims, lims, 'k--', lw=0.8)
ax.set_title('Mode 3: floating-$b$ output vs\n$(M_{ca} + M_{cb}D^{-1}M_{ba})\\,x$  (Schur)')
ax.set_xlabel('predicted'); ax.set_ylabel('measured $I_c$')

plt.tight_layout()
plt.savefig('/home/rachel/AIWork/work/trigrid_results.png', dpi=130)
print("saved trigrid_results.png")
