"""
Tri-grid (triangular) memristor array — numerical exploration.

Geometry (matching Richard's sketch, idealized):
  * nodes indexed (i, j), i = a-line index, j = b-line index, 0..N-1
  * a-lines run in direction (+0.5, +h)   [pink in the sketch]
  * b-lines run horizontally              [yellow]
  * c-lines run in direction (+0.5, -h)   [green], index k = i + j
    -> with straight wires a 5x5 node patch needs K = 2N-1 = 9 c-lines.
       (Richard's 5-c-line drawing = a routed/wrapped variant; same circuit math.)

Devices: at each node, two conductances:
  g_ab[i,j]  between a_i and b_j
  g_cb[i,j]  between c_{i+j} and b_j
(You could add a third, g_ac, for the full 'delta' — omitted here for clarity.)
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1          # number of c-lines
k_of = lambda i, j: i + j

# --- random programmed conductances (arbitrary units, think ~uS-mS) ---------
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_cb = rng.uniform(0.1, 1.0, (N, N))

# line-level coupling matrices
G_ab = g_ab.copy()                      # (N_a x N_b)
G_cb = np.zeros((K, N))                 # (K_c x N_b)
for i in range(N):
    for j in range(N):
        G_cb[k_of(i, j), j] += g_cb[i, j]

# --- full nodal (Kirchhoff) solver over all line-nodes ----------------------
# node ordering: a_0..a_4, b_0..b_4, c_0..c_8   (total N + N + K)
nA, nB, nC = N, N, K
ntot = nA + nB + nC
A0, B0, C0 = 0, nA, nA + nB

L = np.zeros((ntot, ntot))
def add_edge(p, q, g):
    L[p, p] += g; L[q, q] += g
    L[p, q] -= g; L[q, p] -= g

for i in range(N):
    for j in range(N):
        add_edge(A0 + i, B0 + j, g_ab[i, j])
        add_edge(C0 + k_of(i, j), B0 + j, g_cb[i, j])

def solve_dirichlet(fixed_idx, fixed_V, free_idx):
    """Solve L V = 0 on free nodes with Dirichlet values on fixed nodes."""
    V = np.zeros(ntot)
    V[fixed_idx] = fixed_V
    Lff = L[np.ix_(free_idx, free_idx)]
    rhs = -L[np.ix_(free_idx, fixed_idx)] @ fixed_V
    V[free_idx] = np.linalg.solve(Lff, rhs)
    return V

aIdx = np.arange(A0, A0 + nA)
bIdx = np.arange(B0, B0 + nB)
cIdx = np.arange(C0, C0 + nC)

print("=" * 70)
print("MODE 1 — fused multiply-accumulate: drive a AND c, read b at virtual gnd")
print("=" * 70)
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, K)
# b grounded -> current into each b_j:
I_b_pred = G_ab.T @ Va + G_cb.T @ Vc
# full check (b fixed at 0, a & c fixed at sources; nothing to solve, pure KCL):
V = np.zeros(ntot); V[aIdx] = Va; V[cIdx] = Vc; V[bIdx] = 0.0
I_b_full = (L @ V)[bIdx] * -1    # current delivered INTO b lines
print("I_b (KCL)     :", np.round(I_b_full, 4))
print("I_b (formula) :", np.round(I_b_pred, 4))
print("max |err|     :", np.max(np.abs(I_b_full - I_b_pred)))

print()
print("=" * 70)
print("MODE 2 — floating b-lines: drive a, ground c  ->  one-shot matrix product")
print("=" * 70)
Va2 = rng.uniform(-1, 1, N)
fixed = np.concatenate([aIdx, cIdx])
V2 = solve_dirichlet(fixed, np.concatenate([Va2, np.zeros(K)]), bIdx)
I_c_full = G_cb @ (V2[bIdx])            # current arriving at each grounded c_k

# closed form: Schur complement of the floating b block
D = G_ab.sum(axis=0) + G_cb.sum(axis=0)         # total conductance on each b_j
M = G_cb @ np.diag(1.0 / D) @ G_ab.T            # (K x N) effective transfer matrix
I_c_pred = M @ Va2
print("I_c (full Kirchhoff solve) :", np.round(I_c_full, 4))
print("I_c (G_cb D^-1 G_ab^T Va)  :", np.round(I_c_pred, 4))
print("max |err|                  :", np.max(np.abs(I_c_full - I_c_pred)))
print()
print("-> the passive array computed a PRODUCT of two stored matrices,")
print("   M = G_cb · D^{-1} · G_ab^T, in a single settling step (no amplifiers).")

print()
print("=" * 70)
print("MODE 3 — current drive on a, c grounded: exact Markov / random-walk map")
print("=" * 70)
# inject unit current into each a_i in turn; where does it come out on c?
free = np.concatenate([aIdx, bIdx])
Lff = L[np.ix_(free, free)]
T = np.zeros((K, N))
for i in range(N):
    inj = np.zeros(len(free)); inj[i] = 1.0     # 1 unit of current into a_i
    Vfree = np.linalg.solve(Lff, inj)           # c held at 0 (removed rows)
    Vfull = np.zeros(ntot); Vfull[free] = Vfree
    T[:, i] = G_cb @ Vfull[bIdx]
print("transfer matrix T[k,i] (current out at c_k per unit in at a_i):")
print(np.round(T, 3))
print("column sums (should all be exactly 1):", np.round(T.sum(axis=0), 10))
print("all entries nonnegative:", bool((T >= -1e-12).all()))
print("-> the tri-grid implements a column-stochastic (probability) map natively.")

# --- figure -----------------------------------------------------------------
h = np.sqrt(3) / 2
pos = {(i, j): (i + 0.5 * j, j * h) for i in range(N) for j in range(N)}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2),
                               gridspec_kw={"width_ratios": [1.15, 1]})
PINK, YELLOW, GREEN = "#ff6b81", "#e8c519", "#58b53c"

for i in range(N):   # a-lines
    (x0, y0), (x1, y1) = pos[(i, 0)], pos[(i, N - 1)]
    ax1.plot([x0 - 0.25, x1 + 0.25], [y0 - 0.5 * h, y1 + 0.5 * h],
             color=PINK, lw=4, alpha=0.75, zorder=1)
for j in range(N):   # b-lines
    (x0, y0), (x1, y1) = pos[(0, j)], pos[(N - 1, j)]
    ax1.plot([x0 - 0.5, x1 + 0.5], [y0, y1], color=YELLOW, lw=4,
             alpha=0.85, zorder=1)
for k in range(K):   # c-lines, i + j = k
    pts = [pos[(i, k - i)] for i in range(N) if 0 <= k - i < N]
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = 0.25, -0.5 * h
    if len(pts) == 1:
        x1, y1 = x0, y0
    ax1.plot([x0 - 0.25, x1 + 0.25], [y0 + 0.5 * h, y1 - 0.5 * h],
             color=GREEN, lw=4, alpha=0.75, zorder=1)
for (i, j), (x, y) in pos.items():
    ax1.plot(x, y, "o", color="#222", ms=7, zorder=3)
ax1.set_title("Tri-grid: every node ties a$_i$ (pink), b$_j$ (yellow), "
              "c$_{i+j}$ (green)")
ax1.set_aspect("equal"); ax1.axis("off")

x = np.arange(K)
ax2.bar(x - 0.2, I_c_full, width=0.4, label="full Kirchhoff solve",
        color="#58b53c")
ax2.bar(x + 0.2, I_c_pred, width=0.4,
        label=r"formula  $G_{cb}D^{-1}G_{ab}^{T}\,V_a$", color="#ff6b81")
ax2.set_xlabel("c-line index k"); ax2.set_ylabel("output current  $I_{c,k}$")
ax2.set_title("Mode 2: floating-b one-shot matrix product")
ax2.legend(frameon=False); ax2.grid(alpha=0.3, axis="y")

fig.tight_layout()
fig.savefig("/home/richard/AIWork/work/trigrid_demo.png", dpi=150)
print("\nfigure saved -> trigrid_demo.png")
