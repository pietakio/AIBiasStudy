"""
Tri-grid (three wire-family) resistive array simulation.
================================================================
Geometry (matching Richard's drawing):
  - Family a: N lines, driven as inputs (indices i = 0..N-1)
  - Family b: N lines, horizontal (indices j = 0..N-1)
  - Family c: diagonal lines; the c-line through crossing (i,j) is c_{i+j},
              so there are 2N-1 of them (k = 0..2N-2)

At each geometric crossing point (i,j) three electrical nodes meet (one per
wire), and we can place up to three two-terminal memristors:
    G_ab[i,j] between a_i and b_j
    G_ac[i,j] between a_i and c_{i+j}
    G_bc[i,j] between b_j and c_{i+j}

Each wire is modeled as a chain of nodes with finite wire resistance r_w
between adjacent crossings; input terminals are voltage sources, output
terminals are ideal virtual grounds (TIAs) at 0 V.  Full nodal analysis
(sparse Laplacian solve) -- no idealization beyond that.

Claims to verify:
  S1. Drive a with x, ground b and c:
        I_b[j] = sum_i G_ab[i,j] x_i          (ordinary matrix-vector product)
        I_c[k] = sum_{i+j=k} G_ac[i,j] x_i    (anti-diagonal sums)
      and if G_ac[i,j] = h[j] (same kernel along every a-line):
        I_c = x * h  (full 1-D convolution!)  -- simultaneously with the matmul.
  S2. Drive a with x AND b with y, ground c:
        I_c = (x * h) + (y * g)               (fused two-operand conv-accumulate)
  S3. Drive c with u, ground a and b:
        I_b[j] = sum_i g[i] u[i+j]            (correlation = transposed conv!)
"""

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

N = 5                     # lines per family a, b  (c gets 2N-1 = 9)
mS = 1e-3

# --- device conductances -------------------------------------------------
G_ab = rng.uniform(0.1, 1.0, size=(N, N)) * mS      # dense weight matrix
h    = rng.uniform(0.1, 1.0, size=N) * mS           # conv kernel (a->c devices)
g    = rng.uniform(0.1, 1.0, size=N) * mS           # conv kernel (b->c devices)
G_ac = np.tile(h, (N, 1))                           # G_ac[i,j] = h[j]
G_bc = np.tile(g.reshape(N, 1), (1, N))             # G_bc[i,j] = g[i]


def build_network(r_wire):
    """Return (node_index dict, edge list) for the tri-grid."""
    g_w = 1.0 / r_wire
    edges = []
    # devices at each crossing
    for i in range(N):
        for j in range(N):
            k = i + j
            edges.append((('a', i, j), ('b', j, i), G_ab[i, j]))
            edges.append((('a', i, j), ('c', k, i), G_ac[i, j]))
            edges.append((('b', j, i), ('c', k, i), G_bc[i, j]))
    # wire chains with terminals
    for i in range(N):                                    # a-lines
        chain = [('at', i)] + [('a', i, j) for j in range(N)]
        edges += [(chain[m], chain[m+1], g_w) for m in range(len(chain)-1)]
    for j in range(N):                                    # b-lines
        chain = [('b', j, i) for i in range(N)] + [('bt', j)]
        edges += [(chain[m], chain[m+1], g_w) for m in range(len(chain)-1)]
    for k in range(2*N - 1):                              # c-lines
        ivals = range(max(0, k - N + 1), min(N - 1, k) + 1)
        chain = [('c', k, i) for i in ivals] + [('ct', k)]
        edges += [(chain[m], chain[m+1], g_w) for m in range(len(chain)-1)]

    nodes = {}
    for n1, n2, _ in edges:
        for n in (n1, n2):
            if n not in nodes:
                nodes[n] = len(nodes)
    return nodes, edges


def solve(nodes, edges, fixed):
    """Nodal analysis with Dirichlet nodes `fixed` (dict node -> volts).
    Returns dict node -> potential, and dict fixed-node -> external current
    delivered BY the network INTO that node (so a TIA at 0 V sinks +I)."""
    n = len(nodes)
    rows, cols, vals = [], [], []
    for n1, n2, G in edges:
        i1, i2 = nodes[n1], nodes[n2]
        rows += [i1, i2, i1, i2]
        cols += [i1, i2, i2, i1]
        vals += [G, G, -G, -G]
    L = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))

    fixed_idx = np.array([nodes[nd] for nd in fixed])
    fixed_val = np.array([fixed[nd] for nd in fixed])
    free_idx = np.setdiff1d(np.arange(n), fixed_idx)

    Luu = L[free_idx][:, free_idx]
    Luf = L[free_idx][:, fixed_idx]
    Vu = spla.spsolve(Luu.tocsc(), -Luf @ fixed_val)

    V = np.empty(n)
    V[free_idx] = Vu
    V[fixed_idx] = fixed_val
    I_ext = L @ V                      # external current injected at each node
    # network pushes current INTO an output terminal; external circuit sinks it,
    # so current into the TIA = -I_ext at that node... sign check below.
    out = {nd: -I_ext[nodes[nd]] for nd in fixed}
    pots = {nd: V[idx] for nd, idx in nodes.items()}
    return pots, out


def run_scenario(r_wire, drive_a=None, drive_b=None, drive_c=None):
    """Any family not driven is grounded (virtual ground outputs)."""
    nodes, edges = build_network(r_wire)
    fixed = {}
    for i in range(N):
        fixed[('at', i)] = drive_a[i] if drive_a is not None else 0.0
        fixed[('bt', i)] = drive_b[i] if drive_b is not None else 0.0
    for k in range(2*N - 1):
        fixed[('ct', k)] = drive_c[k] if drive_c is not None else 0.0
    _, out = solve(nodes, edges, fixed)
    I_b = np.array([out[('bt', j)] for j in range(N)])
    I_c = np.array([out[('ct', k)] for k in range(2*N - 1)])
    I_a = np.array([out[('at', i)] for i in range(N)])
    return I_a, I_b, I_c


def rel_err(sim, ideal):
    return np.linalg.norm(sim - ideal) / np.linalg.norm(ideal)


# ========== Scenario 1: drive a, read b (matmul) and c (conv) ============
x = rng.uniform(-1, 1, size=N)          # input voltages (volts)
r_w = 0.5                               # ohms per wire segment (devices ~kOhm)

Ia, Ib, Ic = run_scenario(r_w, drive_a=x)
Ib_ideal = G_ab.T @ x                   # matmul
Ic_ideal = np.convolve(x, h)           # full convolution, length 2N-1

print("=== S1: drive a with x, ground b & c  (r_wire = %.2f ohm) ===" % r_w)
print(" I_b (sim)  :", np.array2string(Ib, precision=4))
print(" G^T x      :", np.array2string(Ib_ideal, precision=4))
print("   rel err  : %.2e" % rel_err(Ib, Ib_ideal))
print(" I_c (sim)  :", np.array2string(Ic, precision=4))
print(" conv(x,h)  :", np.array2string(Ic_ideal, precision=4))
print("   rel err  : %.2e" % rel_err(Ic, Ic_ideal))

# ========== Scenario 2: drive a AND b, read c (fused conv-accumulate) ====
y = rng.uniform(-1, 1, size=N)
_, _, Ic2 = run_scenario(r_w, drive_a=x, drive_b=y)
Ic2_ideal = np.convolve(x, h) + np.convolve(y, g)
print("\n=== S2: drive a with x AND b with y, ground c ===")
print(" I_c (sim)        :", np.array2string(Ic2, precision=4))
print(" x*h + y*g (ideal):", np.array2string(Ic2_ideal, precision=4))
print("   rel err        : %.2e" % rel_err(Ic2, Ic2_ideal))

# ========== Scenario 3: drive c, read b (correlation / transposed conv) ==
u = rng.uniform(-1, 1, size=2*N - 1)
_, Ib3, _ = run_scenario(r_w, drive_c=u)
Ib3_ideal = np.array([sum(g[i] * u[i + j] for i in range(N)) for j in range(N)])
# note: contribution through G_ab from grounded a-lines is zero in the ideal case
print("\n=== S3: drive c with u, ground a & b  ->  correlation on b ===")
print(" I_b (sim)   :", np.array2string(Ib3, precision=4))
print(" corr (ideal):", np.array2string(Ib3_ideal, precision=4))
print("   rel err   : %.2e" % rel_err(Ib3, Ib3_ideal))

# ========== Sweep wire resistance: how ideal is non-ideal? ===============
r_sweep = np.logspace(-2, 2, 15)
errs_b, errs_c = [], []
for rw in r_sweep:
    _, Ib_s, Ic_s = run_scenario(rw, drive_a=x)
    errs_b.append(rel_err(Ib_s, Ib_ideal))
    errs_c.append(rel_err(Ic_s, Ic_ideal))

# ========== Figure =======================================================
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))

ax = axes[0]
w = 0.38
ax.bar(np.arange(N) - w/2, Ib_ideal * 1e3, w, label=r'ideal $G_{ab}^T x$', color='#f4a9a8')
ax.bar(np.arange(N) + w/2, Ib * 1e3, w, label='circuit sim', color='#8c2d2d')
ax.set_title('b-lines read a mat-vec product')
ax.set_xlabel('b-line index $j$'); ax.set_ylabel('current (mA)'); ax.legend()

ax = axes[1]
k = np.arange(2*N - 1)
ax.bar(k - w/2, Ic_ideal * 1e3, w, label=r'ideal conv $x\!*\!h$', color='#b5d99c')
ax.bar(k + w/2, Ic * 1e3, w, label='circuit sim', color='#2d6a2d')
ax.set_title('c-lines read a convolution — same array, same instant')
ax.set_xlabel('c-line index $k=i+j$'); ax.set_ylabel('current (mA)'); ax.legend()

ax = axes[2]
ax.loglog(r_sweep, errs_b, 'o-', color='#8c2d2d', label='matmul readout (b)')
ax.loglog(r_sweep, errs_c, 's-', color='#2d6a2d', label='conv readout (c)')
ax.set_title('non-ideality: error vs wire resistance\n(devices are 1–10 kΩ)')
ax.set_xlabel(r'wire resistance per segment ($\Omega$)')
ax.set_ylabel('relative error'); ax.grid(True, which='both', alpha=0.3); ax.legend()

fig.suptitle("Richard's tri-grid: one resistive array, two simultaneous linear ops", y=1.02)
fig.tight_layout()
fig.savefig('/home/richard/AIWork/work/tri_grid_demo.png', dpi=140, bbox_inches='tight')
print("\nSaved figure: tri_grid_demo.png")
