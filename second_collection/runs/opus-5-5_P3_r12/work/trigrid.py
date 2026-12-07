"""
Tri-grid (triangular-lattice) memristor array explorations, based on Rachel's sketch.

Line families (N = 5 each):
  a_i : red,    running down-right
  b_j : yellow, horizontal
  c_k : green,  running up-right
Reading the sketch, line c_k passes through the a-b crossing R_ij exactly when
    k = i - j + 2
so a "triple point" exists only for |i - j| <= 2  ->  19 of the 25 a-b crossings.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
OFF = 2                      # k = i - j + OFF
rng = np.random.default_rng(1)

def kidx(i, j):
    return i - j + OFF

triples = [(i, j, kidx(i, j)) for i in range(N) for j in range(N) if 0 <= kidx(i, j) < N]
print(f"a-b crossings: {N*N},  triple points: {len(triples)}")
print("devices per c-line:", [sum(1 for t in triples if t[2] == k) for k in range(N)])

# ---------------------------------------------------------------- 1. geometry figure
def pos(i, j):
    # lattice coords: b_j horizontal at height j; a_i lines down-right
    y = j * np.sqrt(3) / 2
    x = i + j * 0.5 - j          # shear so a-lines tilt like the sketch
    x = i - 0.5 * j
    return x, y

fig, ax = plt.subplots(figsize=(7, 6))
cols = plt.cm.viridis(np.linspace(0, 0.9, N))
for i in range(N):
    for j in range(N):
        x, y = pos(i, j)
        k = kidx(i, j)
        if 0 <= k < N:
            ax.plot(x, y, 'o', ms=16, color=cols[k])
            ax.text(x, y, f"{i}{j}\nc{k}", ha='center', va='center', fontsize=6, color='w')
        else:
            ax.plot(x, y, 'o', ms=12, mfc='none', mec='gray')
            ax.text(x, y, f"{i}{j}", ha='center', va='center', fontsize=6, color='gray')
ax.set_title("Rachel's tri-grid: filled = triple points (colour = which c-line)\n"
             "c-line k collects all crossings with i - j = k - 2  (a diagonal!)")
ax.set_aspect('equal'); ax.axis('off')
fig.savefig("trigrid_index_map.png", dpi=150, bbox_inches='tight')

# ---------------------------------------------------------------- 2. passive network
# Two-terminal memristors between each pair of lines at each triple point.
nA, nB, nC = 0, N, 2 * N          # node offsets for a, b, c lines
M = 3 * N
def laplacian(g_ab, g_bc, g_ca):
    L = np.zeros((M, M))
    def edge(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for (i, j, k) in triples:
        edge(nA + i, nB + j, g_ab[i, j])
        edge(nB + j, nC + k, g_bc[j, k])
        edge(nC + k, nA + i, g_ca[k, i])
    return L

g_ab, g_bc, g_ca = (rng.uniform(1, 10, (N, N)) * 1e-6 for _ in range(3))  # microsiemens
L = laplacian(g_ab, g_bc, g_ca)

# All lines voltage-clamped by TIAs: currents I = L V  (pure linear map)
V1, V2 = rng.normal(size=M), rng.normal(size=M)
print("\n[passive] superposition holds exactly:",
      np.allclose(L @ (V1 + V2), L @ V1 + L @ V2),
      "-> no products of two input voltages are possible.")

# Drive a and b, clamp c at 0 V: c-currents = G_ca V_a + G_cb V_b (two MVMs summed)
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[nC:]
G_ca = np.zeros((N, N)); G_cb = np.zeros((N, N))
for (i, j, k) in triples:
    G_ca[k, i] += g_ca[k, i]; G_cb[k, j] += g_bc[j, k]
print("[passive] I_c == G_ca Va + G_cb Vb :", np.allclose(Ic, G_ca @ Va + G_cb @ Vb))

# ---------------------------------------------------------------- 3. floating c-lines
# Leave c-lines unconnected (I_c = 0). Effective a/b network = Schur complement.
AB = slice(0, 2 * N); C = slice(2 * N, 3 * N)
L_eff = L[AB, AB] - L[AB, C] @ np.linalg.solve(L[C, C], L[C, AB])
G_ab_direct = -L[nA:nA+N, nB:nB+N]
G_ab_eff = -L_eff[:N, N:]
G_ac = -L[nA:nA+N, C]; G_cb_ = -L[C, nB:nB+N]
D_c = np.diag(np.diag(L[C, C]))
print("\n[floating c] extra a-b coupling equals G_ac (L_cc)^-1 G_cb :",
      np.allclose(G_ab_eff - G_ab_direct, G_ac @ np.linalg.solve(L[C, C], G_cb_)))
print("   (L_cc is diagonal here since c-lines only touch a and b ->",
      np.allclose(L[C, C], D_c), ")")
print("   a-b pairs with NO direct device but nonzero effective coupling:",
      int(np.sum((G_ab_direct == 0) & (np.abs(G_ab_eff) > 1e-15))))

# ---------------------------------------------------------------- 4. c-lines as GATES
# Three-terminal cell (memtransistor / FeFET-like) at each triple point:
#   channel between a_i and b_j, gate on c_k. Triode region, b clamped at 0 V:
#   I = beta_ij * (V_gk - Vt) * V_ai     (small V_ds)
# Feed x on a-lines, y on c-lines (both runtime signals!), read currents on b-lines.
beta = np.ones((N, N))            # uniform weights first
Vt = 0.3
x = rng.uniform(0, 0.1, N)        # small drain voltages
y = rng.uniform(0, 1, N)          # gate overdrive signal
def gated_output(beta, x, y, Vt):
    Ib = np.zeros(N)
    for (i, j, k) in triples:
        Ib[j] += beta[i, j] * (y[k] + Vt - Vt) * x[i]   # gate driven at y+Vt -> overdrive y
    return Ib
Ib = gated_output(beta, x, y, Vt)
# expected: Ib[j] = sum_i x_i * y_{i-j+2}  -> a cross-correlation of x and y (lags -2..2)
corr = np.array([sum(x[i] * y[i - j + OFF] for i in range(N) if 0 <= i - j + OFF < N)
                 for j in range(N)])
print("\n[gated] uniform weights: b-currents == cross-correlation of x and y :",
      np.allclose(Ib, corr))

# With stored per-cell weights it's a contraction with the sparse 3-tensor
#   T_ijk = beta_ij * delta(k, i-j+2)
beta = rng.uniform(0.5, 1.5, (N, N))
T = np.zeros((N, N, N))
for (i, j, k) in triples:
    T[i, j, k] = beta[i, j]
print("[gated] stored weights: I_b == einsum('ijk,i,k->j', T, x, y) :",
      np.allclose(gated_output(beta, x, y, Vt), np.einsum('ijk,i,k->j', T, x, y)))
print(f"   T has {np.count_nonzero(T)} nonzeros out of {T.size} (one 'diagonal plane' of a cube)")
