import numpy as np
import sympy as sp

# Verify the exact geometry and circuit equations of Rachel's N=5 tri-grid
N = 5
m = (N - 1) // 2  # m = 2

# Triple intersections inside the shaded hexagon:
# a_i (i in 0..4), b_j (j in 0..4), c_k (k in 0..4) with k = i - j + 2
nodes = []
for i in range(N):
    for j in range(N):
        k = i - j + m
        if 0 <= k < N:
            nodes.append((i, j, k))

print(f"Total triple intersections in N={N} hexagon: {len(nodes)}")
print("Nodes (i, j, k) grouped by j (horizontal yellow b-lines):")
for j in range(N):
    row = [(i, j, k) for (i, jj, k) in nodes if jj == j]
    print(f"  b_{j}: " + ", ".join([f"R_{i}{j}(c_{k})" for (i, _, k) in row]))

# ---------------------------------------------------------
# 1. Build the exact 3N x 3N nodal conductance matrix Y
#    for a symmetric Y-junction (3 identical memristors 3*G_ij
#    meeting at internal floating node u_ij -> equivalent to
#    Delta with pairwise conductances G_ij between a_i, b_j, c_k).
# ---------------------------------------------------------
rng = np.random.default_rng(42)
G = np.zeros((N, N))
for (i, j, k) in nodes:
    G[i, j] = rng.uniform(0.5, 2.0)

# Pairwise off-diagonal blocks M_ab, M_ac, M_bc
M_ab = np.zeros((N, N))
M_ac = np.zeros((N, N))
M_bc = np.zeros((N, N))

for (i, j, k) in nodes:
    g = G[i, j]
    M_ab[i, j] = g
    M_ac[i, k] = g
    M_bc[j, k] = g

D_a = np.diag(M_ab.sum(axis=1) + M_ac.sum(axis=1))
D_b = np.diag(M_ab.sum(axis=0) + M_bc.sum(axis=1))
D_c = np.diag(M_ac.sum(axis=0) + M_bc.sum(axis=0))

Y = np.block([
    [D_a,   -M_ab,  -M_ac],
    [-M_ab.T, D_b,  -M_bc],
    [-M_ac.T, -M_bc.T, D_c]
])

# Check symmetry and zero row sums (KCL / Laplacian property)
print("\nY symmetric?", np.allclose(Y, Y.T))
print("Y row sums all zero (KCL)?", np.allclose(Y.sum(axis=1), 0))

# Verify Y-junction internal-node elimination explicitly!
# If at each node (i,j,k) we have conductances ga, gb, gc to internal node u:
# By KCL at u: u = (ga*Va + gb*Vb + gc*Vc)/(ga+gb+gc).
# Effective pairwise conductance between a and b is ga*gb/(ga+gb+gc).
# When ga = gb = gc = 3*g, pairwise = 9*g^2 / (9*g) = g. Exact match!
ga, gb, gc = sp.symbols('g_a g_b g_c', positive=True)
Va, Vb, Vc = sp.symbols('V_a V_b V_c')
u = (ga*Va + gb*Vb + gc*Vc) / (ga + gb + gc)
Ia = sp.simplify(ga * (Va - u))
Ib = sp.simplify(gb * (Vb - u))
Ic = sp.simplify(gc * (Vc - u))
print("\nSymbolic Y-junction currents:")
print("  Ia =", Ia)
print("  Ib =", Ib)
print("  Ic =", Ic)
print("  Ia + Ib + Ic =", sp.simplify(Ia + Ib + Ic))

# ---------------------------------------------------------
# 2. Check Mode A: Drive Va, virtual ground Vb=0, Vc=0
# ---------------------------------------------------------
Va_vec = rng.uniform(-1, 1, N)
V_all = np.concatenate([Va_vec, np.zeros(N), np.zeros(N)])
I_all = Y @ V_all
Ia_out, Ib_out, Ic_out = I_all[:N], I_all[N:2*N], I_all[2*N:]

# Check against direct formulas:
# -Ib_j = sum_i G_ij Va_i  (standard MVM with banded G^T)
# -Ic_k = sum_{i-j=k-m} G_ij Va_i  (diagonal / sheared MVM!)
Ib_check = -G.T @ Va_vec
Ic_check = np.zeros(N)
for (i, j, k) in nodes:
    Ic_check[k] -= G[i, j] * Va_vec[i]

print("\nMode A (Drive a, ground b & c):")
print("  Ib matches -G^T Va?", np.allclose(Ib_out, Ib_check))
print("  Ic matches diagonal-sheared MVM?", np.allclose(Ic_out, Ic_check))

# ---------------------------------------------------------
# 3. Check Mode B: Drive Va, virtual ground Vb=0, FLOAT c (Ic = 0)!
# ---------------------------------------------------------
# Solve D_c Vc = M_ac^T Va  => Vc = D_c^{-1} M_ac^T Va
Vc_float = np.linalg.solve(D_c, M_ac.T @ Va_vec)
V_modeB = np.concatenate([Va_vec, np.zeros(N), Vc_float])
I_modeB = Y @ V_modeB
Ib_modeB = I_modeB[N:2*N]
Ic_modeB = I_modeB[2*N:]

# Effective matrix from Va to (-Ib):
G_eff_float = M_ab.T + M_bc @ np.linalg.inv(D_c) @ M_ac.T
print("\nMode B (Drive a, ground b, FLOAT c):")
print("  Ic == 0?", np.allclose(Ic_modeB, 0))
print("  -Ib == (M_ab^T + M_bc D_c^{-1} M_ac^T) Va?", np.allclose(-Ib_modeB, G_eff_float @ Va_vec))
print("  Sparsity of G^T (grounded c) - nonzeros:", np.count_nonzero(np.abs(M_ab.T) > 1e-12), "/ 25")
print("  Sparsity of G_eff (floating c) - nonzeros:", np.count_nonzero(np.abs(G_eff_float) > 1e-12), "/ 25")
print("  Notice! Floating c FILLS IN the missing corners of the 5x5 matrix!")
print("  G_eff_float:\n", np.round(G_eff_float, 3))

# ---------------------------------------------------------
# 4. Check Mode C: 3-Terminal Multiplicative / Gated Node
#    (e.g., memtransistor / OECT / FeFET / 3-terminal synapse)
#    Current from a_i to b_j modulated by c_k: I_ij = G_ij * Va_i * Vc_k
# ---------------------------------------------------------
# Test live cross-correlation / convolution!
Vc_vec = np.array([1.0, 2.0, -1.0, 0.5, 3.0])
G_ones = np.zeros((N, N))
for (i, j, k) in nodes:
    G_ones[i, j] = 1.0

# Current on b_j when G_ij = 1 (uniform):
# Ib_j = sum_{i: 0<=i-j+m<N} Va_i * Vc_{i-j+m}
Ib_corr = np.zeros(N)
for (i, j, k) in nodes:
    Ib_corr[j] += G_ones[i, j] * Va_vec[i] * Vc_vec[k]

# Compare with numpy correlate (mode='same')
# Wait: np.correlate(a, v, 'same')[j] = sum_i a[i] * v[i - j + m] (up to reversal)
np_corr = np.correlate(Va_vec, Vc_vec[::-1], mode='same')
# Wait let's check exact index convention of np.correlate:
# np.correlate(a, v, 'full')[n] = sum_k a[k + n - (len(v)-1)] * v[k]
# Let's check direct formula:
direct_corr = np.array([sum(Va_vec[i] * Vc_vec[i - j + m] for i in range(N) if 0 <= i - j + m < N) for j in range(N)])
# Compare with np.convolve(Va_vec, Vc_vec[::-1], mode='same')!
# convolve(a, w)[j] = sum_i a[i] * w[j - i + m]; if w[r] = Vc[N-1-r], then w[j-i+m] = Vc[N-1 - (j-i+m)] = Vc[2m - j + i - m] = Vc[i - j + m]!
np_conv_check = np.convolve(Va_vec, Vc_vec[::-1], mode='same')
print("\nMode C (3-terminal multiplicative node):")
print("  Ib_corr matches np.convolve(Va, Vc[::-1], 'same')?", np.allclose(Ib_corr, np_conv_check))

# And if Va and Vb are inputs, reading Ic:
# Ic_k = sum_{i - j = k - m} Va_i * Vb_j = sum_i Va_i * Vb_{i - (k-m)}
# If Vb is indexed in reverse (j' = N-1-j), then i + j' = k + m -> EXACT CONVOLUTION Va * Vb_rev!
Vb_vec = np.array([0.5, -1.0, 2.0, 1.5, -0.5])
Ic_conv = np.zeros(N)
for (i, j, k) in nodes:
    Ic_conv[k] += Va_vec[i] * Vb_vec[N - 1 - j]
print("  Ic_conv (with reversed Vb) matches np.convolve(Va, Vb, 'same')?",
      np.allclose(Ic_conv, np.convolve(Va_vec, Vb_vec, mode='same')))

# ---------------------------------------------------------
# 5. Check Mode D: Voltage Selectivity / Sneak-path Analysis
#    Compare 2D crossbar vs 3-layer coincidence
# ---------------------------------------------------------
# In 3-layer grid, pick target node (i0, j0, k0) = (2, 2, 2).
# Count how many of the 3 active wires (a_2, b_2, c_2) touch each node (i,j,k):
i0, j0, k0 = 2, 2, 2
counts = {}
for (i, j, k) in nodes:
    hits = int(i == i0) + int(j == j0) + int(k == k0)
    counts[hits] = counts.get(hits, 0) + 1
print("\nMode D (3-wire coincidence at center node (2,2,2)):")
print("  Number of active wires touching each node -> count of nodes:", counts)
print("  Target node sees 3 active wires; NO other node sees 2! Max unselected = 1!")
