"""
Tri-grid (triangular 3-wire crossbar) circuit analysis.

Geometry: a-lines i=0..N-1, c-lines j=0..N-1 cross at junctions (i,j).
b-line k passes through all junctions with i+j = k  (k = 0..2N-2).

Mode of operation: a-lines driven at voltages x_i, all b- and c-lines held
at virtual ground (0 V) by transimpedance amps; we read the currents
flowing into each b and c line.

Part 1 -- pairwise devices at each junction (G_ab, G_ac, also G_bc present).
Part 2 -- convolution via per-line programming of G_ab.
Part 3 -- star (Y) junctions with a floating internal node: full nodal solve,
          compared against the predicted factorization G_eff = ga*gb/(ga+gb+gc).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1  # number of diagonals / b-lines

# ---------------------------------------------------------------- Part 1
# Pairwise devices. Wires ideal. a-lines at x, b & c at 0 V.
# Circuit current into a grounded wire = sum over attached devices of G*V_far.
x = rng.uniform(-1, 1, N)
G_ab = rng.uniform(0.1, 1.0, (N, N))   # device between a_i and b_{i+j} at junction (i,j)
G_ac = rng.uniform(0.1, 1.0, (N, N))   # device between a_i and c_j
G_bc = rng.uniform(0.1, 1.0, (N, N))   # device between b_{i+j} and c_j

# Direct circuit evaluation (device by device, Ohm's law, KCL at each TIA input)
I_b = np.zeros(K)
I_c = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i + j
        I_b[k] += G_ab[i, j] * (x[i] - 0.0)      # a->b device current into b_k
        I_c[j] += G_ac[i, j] * (x[i] - 0.0)      # a->c device current into c_j
        # G_bc devices: both ends at 0 V -> zero current (idle, no crosstalk)

# Predictions
I_c_pred = G_ac.T @ x                             # ordinary crossbar MVM
I_b_pred = np.array([sum(G_ab[i, k - i] * x[i]
                         for i in range(N) if 0 <= k - i < N) for k in range(K)])

print("Part 1: dual simultaneous MVM, b & c outputs decoupled")
print("  c-output == G_ac^T x        :", np.allclose(I_c, I_c_pred))
print("  b-output == diagonal sums   :", np.allclose(I_b, I_b_pred))

# ---------------------------------------------------------------- Part 2
# Convolution: program every device on c-line j to h_j  =>  G_ab[i,j] = h[j]
h = rng.uniform(-0.5, 1.0, N)
G_conv = np.tile(h, (N, 1))                       # one write value per c-line
I_b2 = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_b2[i + j] += G_conv[i, j] * x[i]
conv_ref = np.convolve(x, h)
print("\nPart 2: convolution read off the b-lines (geometry = Toeplitz)")
print("  I_b == np.convolve(x, h)    :", np.allclose(I_b2, conv_ref))
print("  stride-2 (b-lines on even diagonals only):", np.round(I_b2[::2], 4))
print("  np.convolve(x,h)[::2]                    :", np.round(conv_ref[::2], 4))

# ---------------------------------------------------------------- Part 3
# Star junctions: legs ga, gb, gc from the three wires to a floating node m_ij.
# Full nodal analysis for the internal nodes, then currents into b and c wires.
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

# KCL at each internal node: (ga+gb+gc) v_ij = ga*x_i + gb*0 + gc*0
v = (ga * x[:, None]) / (ga + gb + gc)            # exact nodal solve (nodes decouple)
I_b3 = np.zeros(K); I_c3 = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b3[i + j] += gb[i, j] * v[i, j]
        I_c3[j]     += gc[i, j] * v[i, j]

# Predicted factorized effective matrices
G_eff_ab = ga * gb / (ga + gb + gc)
G_eff_ac = ga * gc / (ga + gb + gc)
I_b3_pred = np.array([sum(G_eff_ab[i, k - i] * x[i]
                          for i in range(N) if 0 <= k - i < N) for k in range(K)])
I_c3_pred = G_eff_ac.T @ x
print("\nPart 3: star-junction tri-grid (3-terminal cells)")
print("  b-currents match ga*gb/(ga+gb+gc) model :", np.allclose(I_b3, I_b3_pred))
print("  c-currents match ga*gc/(ga+gb+gc) model :", np.allclose(I_c3, I_c3_pred))
# Shared-factor coupling: perturb one a-leg, both effective matrices move
ga2 = ga.copy(); ga2[2, 3] *= 1.5
d_ab = np.abs(ga2 * gb / (ga2 + gb + gc) - G_eff_ab).sum()
d_ac = np.abs(ga2 * gc / (ga2 + gb + gc) - G_eff_ac).sum()
print(f"  perturb single leg ga[2,3]: |dG_ab|={d_ab:.4f}, |dG_ac|={d_ac:.4f} "
      "(one write moves BOTH matrices -> factorized weights)")

# ---------------------------------------------------------------- Plot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
kk = np.arange(K)
ax[0].bar(kk - 0.18, I_b2, 0.36, label="analog $I_b$ (tri-grid circuit)")
ax[0].bar(kk + 0.18, conv_ref, 0.36, label="np.convolve(x, h)")
ax[0].set_xlabel("b-line index $k$"); ax[0].set_ylabel("current / value")
ax[0].set_title("Convolution read directly off the $b$-wires")
ax[0].legend(); ax[0].grid(alpha=0.3)

jj = np.arange(N)
ax[1].bar(jj - 0.18, I_c3, 0.36, label="analog $I_c$ (star junctions)")
ax[1].bar(jj + 0.18, I_c3_pred, 0.36, label=r"$(g_a g_c/\Sigma g)^T x$")
ax[1].set_xlabel("c-line index $j$"); ax[1].set_ylabel("current")
ax[1].set_title("Star-junction factorization law verified")
ax[1].legend(); ax[1].grid(alpha=0.3)
fig.suptitle("Tri-grid memristor crossbar: simulated properties", y=1.02)
fig.tight_layout()
fig.savefig("tri_grid_results.png", dpi=150, bbox_inches="tight")
print("\nSaved plot -> tri_grid_results.png")
