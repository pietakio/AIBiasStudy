"""
Tri-grid (triangular) memristor array — full nodal-analysis simulation.

Geometry (matching Rachel's sketch):
  - a-lines (pink):   Va_0..Va_{N-1}, one diagonal family
  - b-lines (yellow): Vb_0..Vb_{N-1}, horizontal family
  - c-lines (green):  Vc_0..Vc_{2N-2}, the other diagonal family
  - A device sits at each lattice node (i,j); it lies on rails a_i, b_j, c_{i+j}.
  - Device model: a "star" of three conductances (ga, gb, gc) from each rail
    to a common internal node (the simplest memristive triple junction).

We solve the exact Kirchhoff problem with a Laplacian / Schur-complement solve,
no shortcuts, and compare against analytic predictions.
"""
import numpy as np

rng = np.random.default_rng(42)

N = 5                      # lines per family (like the sketch: 5 pink, 5 yellow)
NC = 2 * N - 1             # c-lines needed to cover all diagonals: 9

# ---------- circuit builder ----------
def node_ids():
    """Electrical node numbering: centers, then a-rails, b-rails, c-rails."""
    centers = {(i, j): i * N + j for i in range(N) for j in range(N)}
    base = N * N
    a = {i: base + i for i in range(N)}
    b = {j: base + N + j for j in range(N)}
    c = {k: base + 2 * N + k for k in range(NC)}
    total = base + 2 * N + NC
    return centers, a, b, c, total

def build_branches(ga, gb, gc):
    """Branch list: (node1, node2, conductance)."""
    centers, a, b, c, total = node_ids()
    br = []
    for i in range(N):
        for j in range(N):
            m = centers[(i, j)]
            if ga[i, j] > 0: br.append((m, a[i], ga[i, j]))
            if gb[i, j] > 0: br.append((m, b[j], gb[i, j]))
            if gc[i, j] > 0: br.append((m, c[i + j], gc[i, j]))
    return br, (centers, a, b, c, total)

def solve(ga, gb, gc, fixed):
    """
    fixed: dict {node_id: voltage}. All other nodes float (incl. device centers).
    Returns (voltages v for all nodes, current_into_rail(node_id) function).
    Current convention: current flowing FROM the array INTO the external
    terminal at a fixed rail (what an ammeter at virtual ground reads, sign +
    for current arriving).
    """
    br, (centers, a, b, c, total) = build_branches(ga, gb, gc)
    L = np.zeros((total, total))
    for n1, n2, g in br:
        L[n1, n1] += g; L[n2, n2] += g
        L[n1, n2] -= g; L[n2, n1] -= g
    fixed_ids = np.array(sorted(fixed.keys()))
    vF = np.array([fixed[i] for i in fixed_ids])
    free_ids = np.array([i for i in range(total) if i not in fixed])
    # Solve L_UU vU = -L_UF vF
    LUU = L[np.ix_(free_ids, free_ids)]
    LUF = L[np.ix_(free_ids, fixed_ids)]
    vU = np.linalg.solve(LUU, -LUF @ vF)
    v = np.zeros(total)
    v[free_ids] = vU
    v[fixed_ids] = vF
    def current_into(rail_id):
        return sum(g * (v[n1 if n2 == rail_id else n2] - v[rail_id])
                   for n1, n2, g in br if rail_id in (n1, n2))
    return v, current_into, (centers, a, b, c)

centers, A, B, C, TOT = node_ids()

# =====================================================================
# DEMO 1 — single-operand convolution: drive x on a-rails, read z on c-rails
#          device programming: series(ga,gc) = h_j  (kernel h), gb = 0
#          Prediction: z_k = sum_{i+j=k} h_j x_i = np.convolve(h, x)[k]
# =====================================================================
print("=" * 70)
print("DEMO 1: one-shot convolution  z = h * x")
x = rng.uniform(0.1, 1.0, N)             # input voltages (V)
h = rng.uniform(0.2, 1.0, N)             # kernel, stored as conductances (mS)
ga = np.zeros((N, N)); gb = np.zeros((N, N)); gc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        ga[i, j] = 2 * h[j]              # series combo = h_j
        gc[i, j] = 2 * h[j]
fixed = {A[i]: x[i] for i in range(N)}
fixed.update({C[k]: 0.0 for k in range(NC)})   # virtual ground readout
fixed.update({B[j]: 0.0 for j in range(N)})    # b-rails grounded (gb=0 anyway)
v, I, _ = solve(ga, gb, gc, fixed)
z = np.array([I(C[k]) for k in range(NC)])
z_theory = np.convolve(h, x)
print("circuit z_k :", np.round(z, 6))
print("convolve    :", np.round(z_theory, 6))
print("max |error| :", np.max(np.abs(z - z_theory)))
d1 = dict(z=z, z_theory=z_theory, x=x, h=h)

# =====================================================================
# DEMO 2 — dual-stream: drive x on a AND y on b simultaneously, read c.
#          Want z = h*x + m*y in a single shot.
#          Star weights: wA = gc*ga/S = h_j ,  wB = gc*gb/S = m_i,  S=ga+gb+gc
#          Solve per node with gc = c0 (needs c0 > h_j + m_i).
# =====================================================================
print("=" * 70)
print("DEMO 2: simultaneous dual convolution  z = h*x + m*y")
y = rng.uniform(0.1, 1.0, N)
m = rng.uniform(0.2, 1.0, N)
c0 = 1.2 * (h.max() + m.max()) + 0.5
ga2 = np.zeros((N, N)); gb2 = np.zeros((N, N)); gc2 = np.full((N, N), c0)
for i in range(N):
    for j in range(N):
        S = c0 ** 2 / (c0 - h[j] - m[i])
        ga2[i, j] = h[j] * S / c0
        gb2[i, j] = m[i] * S / c0
fixed = {A[i]: x[i] for i in range(N)}
fixed.update({B[j]: y[j] for j in range(N)})
fixed.update({C[k]: 0.0 for k in range(NC)})
v, I, _ = solve(ga2, gb2, gc2, fixed)
z2 = np.array([I(C[k]) for k in range(NC)])
z2_theory = np.convolve(h, x) + np.convolve(m, y)
print("circuit z_k :", np.round(z2, 6))
print("h*x + m*y   :", np.round(z2_theory, 6))
print("max |error| :", np.max(np.abs(z2 - z2_theory)))
d2 = dict(z=z2, z_theory=z2_theory)

# =====================================================================
# DEMO 3 — mode rotation: SAME device states as demo 2, but now drive the
#          c-rails with a signal w and read currents on the a-rails.
#          Prediction: Ia_i = sum_j (ga*gb/S) y_j  +  sum_j (ga*gc/S) w_{i+j}
#          The second term is a CORRELATION (index i+j, not i-j):
#          same hardware, different port assignment => different operator.
# =====================================================================
print("=" * 70)
print("DEMO 3: mode rotation — drive b & c, read a (same devices as demo 2)")
w = rng.uniform(-0.5, 0.5, NC)
fixed = {B[j]: y[j] for j in range(N)}
fixed.update({C[k]: w[k] for k in range(NC)})
fixed.update({A[i]: 0.0 for i in range(N)})    # a-rails now the virtual grounds
v, I, _ = solve(ga2, gb2, gc2, fixed)
Ia = np.array([I(A[i]) for i in range(N)])
S2 = ga2 + gb2 + gc2
Ia_theory = np.array([
    sum(ga2[i, j] * gb2[i, j] / S2[i, j] * y[j] for j in range(N)) +
    sum(ga2[i, j] * gc2[i, j] / S2[i, j] * w[i + j] for j in range(N))
    for i in range(N)])
print("circuit Ia  :", np.round(Ia, 6))
print("theory      :", np.round(Ia_theory, 6))
print("max |error| :", np.max(np.abs(Ia - Ia_theory)))

# =====================================================================
# DEMO 4 — the third rail as a *lateral coupling bus*:
#          effective a->b transfer matrix M (Ib = M Va) with the c-rails
#          (i) held at virtual ground   vs  (ii) left FLOATING.
#          Floating c-lines tie together all nodes on a diagonal, smearing
#          the coupling along anti-diagonals: built-in neighborhood mixing.
# =====================================================================
print("=" * 70)
print("DEMO 4: effective A->B matrix, c grounded vs c floating")
ga4 = rng.uniform(0.2, 1.0, (N, N))
gb4 = rng.uniform(0.2, 1.0, (N, N))
gc4 = np.full((N, N), 0.8)

def transfer_matrix(float_c):
    M = np.zeros((N, N))
    for col in range(N):
        fixed = {A[i]: (1.0 if i == col else 0.0) for i in range(N)}
        fixed.update({B[j]: 0.0 for j in range(N)})
        if not float_c:
            fixed.update({C[k]: 0.0 for k in range(NC)})
        v, I, _ = solve(ga4, gb4, gc4, fixed)
        for j in range(N):
            M[j, col] = I(B[j])
    return M

Mg = transfer_matrix(float_c=False)
Mf = transfer_matrix(float_c=True)
np.set_printoptions(precision=3, suppress=True)
print("c grounded (diagonal-per-node coupling only):\n", Mg)
print("c floating (lateral mixing along diagonals appears):\n", Mf)
print("off-pattern leakage grounded vs floating:",
      np.round(np.abs(Mg).sum() - np.trace(np.abs(Mg)), 4), "vs",
      np.round(np.abs(Mf).sum() - np.trace(np.abs(Mf)), 4))

np.savez("/home/rachel/AIWork/work/trigrid_results.npz",
         **{f"d1_{k}": vv for k, vv in d1.items()},
         **{f"d2_{k}": vv for k, vv in d2.items()},
         Mg=Mg, Mf=Mf)
print("\nAll demos done.")
