"""
Tri-grid memristor array simulation
-----------------------------------
Geometry (from Rachel's sketch):
  - Family A (pink):   lines a_i, i = 0..N-1, driven with voltages V_a
  - Family B (yellow): lines b_j, j = 0..N-1
  - Family C (green):  lines c_k, k = i + j  => k = 0..2N-2
  In a triangular grid every junction is a TRIPLE point (a_i, b_j, c_{i+j}).

Junction model: a "Y" (star) of three memristive conductances
  g_a, g_b, g_c  meeting at a floating center node.
Star-delta says the effective pairwise couplings are
  G_ab = g_a g_b / S,  G_bc = g_b g_c / S,  G_ca = g_c g_a / S,  S = g_a+g_b+g_c
and the map (g_a,g_b,g_c) <-> (G_ab,G_bc,G_ca) is a BIJECTION on positives:
  g_a = P/G_bc, g_b = P/G_ca, g_c = P/G_ab,  P = G_ab G_bc + G_bc G_ca + G_ca G_ab

We verify everything with a full Kirchhoff solve (no star-delta assumed).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5                      # lines per family A, B (matches the sketch)
NC = 2 * N - 1             # C-lines needed to cover the rhombus of junctions

# ---------------------------------------------------------------- solver ---
def solve_grid(g, Va, Vb, Vc, float_C=False):
    """
    Full Kirchhoff solve of the tri-grid.
    g[i,j] = (g_a, g_b, g_c) at junction (i, j, k=i+j).
    Va, Vb: driven wire voltages (arrays length N). Vc: length NC.
    If float_C: C wires are left floating (Vc ignored), their voltages solved.
    Returns (Ia, Ib, Ic, Vc_sol): currents *into* each wire's terminal
    (current sourced by the wire into the grid), and solved C voltages.
    """
    nJ = N * N
    nU = nJ + (NC if float_C else 0)          # unknowns: centers (+ C wires)
    L = np.zeros((nU, nU)); rhs = np.zeros(nU)
    idx = lambda i, j: i * N + j
    for i in range(N):
        for j in range(N):
            k = i + j
            ga, gb, gc = g[i, j]
            m = idx(i, j); S = ga + gb + gc
            L[m, m] = S
            rhs[m] = ga * Va[i] + gb * Vb[j]
            if float_C:
                c = nJ + k
                L[m, c] -= gc
                L[c, m] -= gc
                L[c, c] += gc                  # KCL on floating C wire
            else:
                rhs[m] += gc * Vc[k]
    v = np.linalg.solve(L, rhs)
    vcent = v[:nJ].reshape(N, N)
    Vc_sol = v[nJ:] if float_C else np.asarray(Vc, float)
    Ia = np.array([sum(g[i, j, 0] * (Va[i] - vcent[i, j]) for j in range(N)) for i in range(N)])
    Ib = np.array([sum(g[i, j, 1] * (Vb[j] - vcent[i, j]) for i in range(N)) for j in range(N)])
    Ic = np.zeros(NC)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += g[i, j, 2] * (Vc_sol[i + j] - vcent[i, j])
    return Ia, Ib, Ic, Vc_sol

def measure_matrix(g, drive, read, float_C=False):
    """Effective matrix M so that I_read = M @ V_drive (others grounded)."""
    nd = N if drive in "ab" else NC
    cols = []
    for t in range(nd):
        Va = np.zeros(N); Vb = np.zeros(N); Vc = np.zeros(NC)
        {"a": Va, "b": Vb, "c": Vc}[drive][t] = 1.0
        Ia, Ib, Ic, _ = solve_grid(g, Va, Vb, Vc, float_C=float_C)
        cols.append({"a": Ia, "b": Ib, "c": Ic}[read])
    return -np.column_stack(cols)   # minus: current flowing OUT at virtual ground

# ---------------------------------------------- 1) three matrices in one ---
print("=" * 72)
print("TEST 1: 'Three crossbars folded into one' — program THREE arbitrary")
print("matrices M_ab, M_bc, M_ca at once via delta->star at each junction")
print("=" * 72)
# arbitrary positive targets, one triple per junction
T_ab = rng.uniform(0.1, 1.0, (N, N))     # coupling a_i -> b_j
T_bc = rng.uniform(0.1, 1.0, (N, N))     # coupling b_j -> c_{i+j}
T_ca = rng.uniform(0.1, 1.0, (N, N))     # coupling c_{i+j} -> a_i
g = np.zeros((N, N, 3))
for i in range(N):
    for j in range(N):
        Gab, Gbc, Gca = T_ab[i, j], T_bc[i, j], T_ca[i, j]
        P = Gab * Gbc + Gbc * Gca + Gca * Gab
        g[i, j] = (P / Gbc, P / Gca, P / Gab)   # delta -> star

M_ab = measure_matrix(g, "a", "b")               # (N x N): rows j, cols i
err_ab = np.max(np.abs(M_ab - T_ab.T))
M_ac = measure_matrix(g, "a", "c")               # (NC x N)
T_ac = np.zeros((NC, N))
for i in range(N):
    for j in range(N):
        T_ac[i + j, i] += T_ca[i, j]
err_ac = np.max(np.abs(M_ac - T_ac))
M_bc = measure_matrix(g, "b", "c")
T_bc_full = np.zeros((NC, N))
for i in range(N):
    for j in range(N):
        T_bc_full[i + j, j] += T_bc[i, j]
err_bc = np.max(np.abs(M_bc - T_bc_full))
print(f"max |realized - target|  A->B: {err_ab:.2e}   A->C: {err_ac:.2e}   B->C: {err_bc:.2e}")
print("=> one physical array simultaneously realizes 3 independent matrices\n")

# ------------------------------------------- 2) simultaneous dual matvec ---
print("=" * 72)
print("TEST 2: ONE drive, TWO matvecs at once (read B and C simultaneously)")
print("=" * 72)
x = rng.normal(size=N)
Ia, Ib, Ic, _ = solve_grid(g, x, np.zeros(N), np.zeros(NC))
print(f"||I_b - M_ab x|| = {np.linalg.norm(-Ib - M_ab @ x):.2e}")
print(f"||I_c - M_ac x|| = {np.linalg.norm(-Ic - M_ac @ x):.2e}")
print("=> same input vector multiplied by two different matrices, same instant\n")

# ------------------------------------------- 3) fused add: two drives -----
print("=" * 72)
print("TEST 3: TWO drives, one read: I_c = M_ac x + M_bc y (fused multiply-add)")
print("=" * 72)
y = rng.normal(size=N)
_, _, Ic2, _ = solve_grid(g, x, y, np.zeros(NC))
print(f"||I_c - (M_ac x + M_bc y)|| = {np.linalg.norm(-Ic2 - (M_ac @ x + M_bc @ y)):.2e}\n")

# ------------------------------- 4) native convolution / Hankel structure --
print("=" * 72)
print("TEST 4: geometry makes CONVOLUTION native: i+j+k = const is exactly")
print("the index rule of convolution. Program weights per GREEN line only.")
print("=" * 72)
w = rng.uniform(0.2, 1.0, NC)            # one weight per c-line (N-ish values!)
g2 = np.zeros((N, N, 3))
for i in range(N):
    for j in range(N):
        Gab = w[i + j]                   # junction coupling set by its c-line
        P = Gab * 0.5 + 0.5 * 0.5 + 0.5 * Gab
        g2[i, j] = (P / 0.5, P / 0.5, P / Gab)
Ia, Ib, _, _ = solve_grid(g2, x, np.zeros(N), np.zeros(NC))
conv = np.array([sum(w[i + j] * x[i] for i in range(N)) for j in range(N)])
print(f"||I_b - Hankel(w) x|| = {np.linalg.norm(-Ib - conv):.2e}")
print("=> N x N convolution/correlation from only 2N-1 programmed values\n")

# --------------------------- 5) mode switching: float the C family --------
print("=" * 72)
print("TEST 5: float the C wires (no reprogramming!) -> C becomes a shared")
print("hidden bus; the effective A->B matrix CHANGES by terminal config alone")
print("=" * 72)
M_ab_float = measure_matrix(g, "a", "b", float_C=True)
D = M_ab_float - M_ab
print(f"||M_float - M_grounded||_F / ||M_grounded||_F = "
      f"{np.linalg.norm(D)/np.linalg.norm(M_ab):.3f}")
# the correction routed through NC floating wires has rank <= NC
print(f"rank of correction: {np.linalg.matrix_rank(D, tol=1e-9)}  (<= {NC} C-wires)")
print("=> two different matrices from the same devices, chosen at readout time")
