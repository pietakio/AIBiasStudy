"""
Analysis of a tripartite ("tri-grid") resistive crossbar:
three wire families a, b, c with memristive junctions between each pair.

Experiment 1: drive family a, hold family b at virtual ground (read currents),
              leave family c FLOATING. Claim: the floating layer performs a
              Schur-complement elimination, so the measured currents are

                  I_b = (G_ab^T + G_bc D_c^{-1} G_ac^T) V_a

              i.e. the network computes a MATRIX PRODUCT of two programmable
              matrices in a single physical settling step.

Experiment 2: add a "dummy" conductance from each c-line to ground so every
              c-line has the same total conductance g_tot. Then with G_ab = 0:

                  I_b = (1/g_tot) * G_bc G_ac^T V_a      (exact scaled product)

Experiment 3: three-way star junction (one node joining a_i, b_j, c_k through
              three memristors). Star-delta: effective a-b coupling is
              g_a g_b / (g_a + g_b + g_c)  -> the third memristor acts as a
              programmable divisive GATE on the a->b weight.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5  # lines per family, like the drawing

# ---------------------------------------------------------------- helpers
def solve_circuit(Gab, Gac, Gbc, Va, Vb=None, c_dummy_to_ground=None):
    """Full nodal (Laplacian) solve of the tripartite network.
    a-lines driven at Va, b-lines held at Vb (default 0 = virtual ground),
    c-lines floating. Returns (I_b measured at the virtual grounds, V_c)."""
    if Vb is None:
        Vb = np.zeros(n)
    adj = np.block([
        [np.zeros((n, n)), Gab,              Gac],
        [Gab.T,            np.zeros((n, n)), Gbc],
        [Gac.T,            Gbc.T,            np.zeros((n, n))],
    ])
    L = np.diag(adj.sum(1)) - adj
    if c_dummy_to_ground is not None:           # extra conductance c_k -> GND
        L[2*n:, 2*n:] += np.diag(c_dummy_to_ground)

    V = np.zeros(3 * n)
    V[:n] = Va
    V[n:2*n] = Vb
    free = np.arange(2*n, 3*n)                   # floating c nodes
    fixed = np.arange(0, 2*n)
    Vc = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
    V[free] = Vc
    # current delivered by the network into each b virtual ground:
    I_b = (adj @ V)[n:2*n] - adj.sum(1)[n:2*n] * V[n:2*n]
    return I_b, Vc

# ------------------------------------------------- Experiment 1: Schur product
Gab = rng.uniform(0.05, 1.0, (n, n))
Gac = rng.uniform(0.05, 1.0, (n, n))
Gbc = rng.uniform(0.05, 1.0, (n, n))
Va  = rng.uniform(-1, 1, n)

I_b, _ = solve_circuit(Gab, Gac, Gbc, Va)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))            # total conductance on each c line
I_pred = Gab.T @ Va + Gbc @ np.linalg.solve(Dc, Gac.T @ Va)

print("=== Exp 1: floating c-layer = Schur complement ===")
print("circuit  I_b :", np.array2string(I_b, precision=5))
print("formula  I_b :", np.array2string(I_pred, precision=5))
print("max |error|  :", np.abs(I_b - I_pred).max())

# ------------------------------- Experiment 2: exact matrix-matrix product
Gab0 = np.zeros((n, n))                          # no direct a-b devices
g_tot = (Gac.sum(0) + Gbc.sum(0)).max() * 1.1    # common total conductance
dummy = g_tot - (Gac.sum(0) + Gbc.sum(0))        # top-up each c line to g_tot

I_b2, _ = solve_circuit(Gab0, Gac, Gbc, Va, c_dummy_to_ground=dummy)
I_pred2 = (Gbc @ Gac.T @ Va) / g_tot

print("\n=== Exp 2: normalized tri-grid computes (1/g_tot) * Gbc Gac^T Va ===")
print("circuit  I_b :", np.array2string(I_b2, precision=5))
print("Gbc@Gac^T@Va/g:", np.array2string(I_pred2, precision=5))
print("max |error|  :", np.abs(I_b2 - I_pred2).max())

# ------------------------------- Experiment 3: star junction = divisive gate
print("\n=== Exp 3: 3-way star junction, c-memristor gates the a->b weight ===")
ga, gb = 0.8, 0.6
print(" g_c    I_b(circuit)   g_a*g_b/(g_a+g_b+g_c)")
gate_vals, Ib_vals = [], []
for gc in [0.0, 0.2, 0.5, 1.0, 2.0, 5.0]:
    # 1 internal node, terminals: Va=1, Vb=0, Vc=0
    Vn = (ga * 1.0) / (ga + gb + gc)             # KCL at the star point
    Ib_star = gb * Vn
    print(f" {gc:4.1f}   {Ib_star:12.6f}   {ga*gb/(ga+gb+gc):12.6f}")
    gate_vals.append(gc); Ib_vals.append(Ib_star)

# ---------------------------------------------------------------- figures
# (1) verification scatter
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
lims = [min(I_pred2.min(), I_b2.min()) * 1.15, max(I_pred2.max(), I_b2.max()) * 1.15]
ax[0].plot(lims, lims, 'k--', lw=1, label='y = x')
ax[0].scatter(I_pred2, I_b2, c='crimson', zorder=3)
ax[0].set_xlabel(r'target  $(1/g_{tot})\,G_{bc}G_{ac}^{T}V_a$')
ax[0].set_ylabel(r'measured circuit current $I_b$')
ax[0].set_title('Tri-grid computes a matrix product\n(floating c-layer, one settling step)')
ax[0].legend(); ax[0].grid(alpha=0.3)

ax[1].plot(gate_vals, Ib_vals, 'o-', color='seagreen')
ax[1].set_xlabel(r'gate conductance $g_c$ at star junction')
ax[1].set_ylabel(r'$I_b$ for $V_a=1$')
ax[1].set_title(r'Star junction: $I_b = \frac{g_a g_b}{g_a+g_b+g_c}V_a$'
                '\n(third wire divisively gates the weight)')
ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig('/home/rachel/AIWork/work/tri_grid/verification.png', dpi=150)

# (2) concept sketch of the triangular grid, colored like the drawing
fig2, ax2 = plt.subplots(figsize=(7.5, 6.5))
s60 = np.sin(np.pi / 3)
P = lambda i, j: (i + 0.5 * j, j * s60)          # lattice point on a_i, b_j
ext = 1.6                                        # how far lines extend past grid
for i in range(n):                               # a-lines: constant i (60 deg)
    x0, y0 = P(i, -ext); x1, y1 = P(i, n - 1 + ext)
    ax2.plot([x0, x1], [y0, y1], color='crimson', lw=2.2, alpha=0.85)
    ax2.annotate(f'$V_{{a{i}}}$', P(i, n - 1 + ext), color='crimson',
                 ha='center', va='bottom', fontsize=11)
for j in range(n):                               # b-lines: horizontal rows
    x0, y0 = P(-ext, j); x1, y1 = P(n - 1 + ext, j)
    ax2.plot([x0, x1], [y0, y1], color='goldenrod', lw=2.2, alpha=0.9)
    ax2.annotate(f'$I_{{b{j}}}\\rightarrow$', (x1, y1), color='darkgoldenrod',
                 ha='left', va='center', fontsize=11)
for k in range(2 * n - 1):                       # c-lines: i + j = k diagonals
    lo, hi = max(0, k - (n - 1)), min(k, n - 1)
    x0, y0 = P(lo - ext * .6, k - lo + ext * .6)
    x1, y1 = P(hi + ext * .6, k - hi - ext * .6)
    ax2.plot([x0, x1], [y0, y1], color='forestgreen', lw=2.2, alpha=0.75)
for i in range(n):
    for j in range(n):
        ax2.plot(*P(i, j), 'ko', ms=6, zorder=5)
ax2.annotate('floating $c$-lines (green):\nmatrix-product layer / gates',
             P(-1.3, 2.0), color='forestgreen', fontsize=10, ha='right')
ax2.set_title('Tri-grid crossbar: inputs $V_a$ (red), readout $I_b$ (yellow),\n'
              'third family $c$ (green) floating or driven')
ax2.set_aspect('equal'); ax2.axis('off')
fig2.tight_layout()
fig2.savefig('/home/rachel/AIWork/work/tri_grid/tri_grid_concept.png', dpi=150)
print("\nSaved figures: verification.png, tri_grid_concept.png")
