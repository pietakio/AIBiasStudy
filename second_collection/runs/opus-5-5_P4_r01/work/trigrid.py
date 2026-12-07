"""
Tri-grid memristor explorations.
Three wire families A, B, C (0°, 60°, 120°).

Part 1: purely passive (two-terminal memristors) tripartite network.
        A driven, B floating, C at virtual ground.  Is it still linear?
        What matrix does it compute?
Part 2: triangular-lattice index constraint i + j + k = n at triple points.
Part 3: a *multiplicative* three-terminal element at each triple point
        (memtransistor: A = gate, B = drain, C = output line).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N = 6

# ---------------- Part 1: passive tripartite network -----------------
G_AB = rng.uniform(0.1, 1.0, (N, N))   # conductance between A_i and B_j
G_BC = rng.uniform(0.1, 1.0, (N, N))
G_AC = rng.uniform(0.1, 1.0, (N, N))

def passive_output(VA):
    """Nodal analysis: A wires held at VA, C wires at 0 (virtual ground),
    B wires floating. Return currents flowing into the C wires."""
    # KCL on each floating B wire: sum_a G_AB[a,b](VA_a - VB_b) + sum_c G_BC[b,c](0 - VB_b) = 0
    D = G_AB.sum(0) + G_BC.sum(1)               # total conductance at each B wire
    VB = (G_AB.T @ VA) / D                      # each B wire = weighted average of A voltages
    I_C = G_AC.T @ VA + G_BC.T @ VB
    return I_C, VB

VA = rng.uniform(-1, 1, N)
I1, VB = passive_output(VA)
I2, _ = passive_output(2 * VA)
M_eff = G_AC.T + G_BC.T @ np.diag(1 / (G_AB.sum(0) + G_BC.sum(1))) @ G_AB.T
print("Part 1 (passive):")
print("  linear in inputs? ", np.allclose(I2, 2 * I1))
print("  matches I = [G_AC^T + G_BC^T D^-1 G_AB^T] V ?", np.allclose(I1, M_eff @ VA))
print("  B-wire voltages are convex averages of A voltages: min/max VA",
      VA.min().round(3), VA.max().round(3), " VB range", VB.min().round(3), VB.max().round(3))

# ---------------- Part 2: triangular lattice index constraint ---------
def triple_points(N, n):
    return [(i, j, n - i - j) for i in range(N) for j in range(N) if 0 <= n - i - j < N]

print("\nPart 2 (triangular lattice, lines i,j,k in [0,N), meet iff i+j+k=n):")
for n in [0, N - 1, (3 * (N - 1)) // 2, 3 * (N - 1)]:
    print(f"  n={n:2d}: {len(triple_points(N, n)):3d} triple points  (full 3-tensor would be {N**3})")

# ---------------- Part 3: multiplicative element at triple points -----
# A line i -> gate voltage x_i ; B line j -> drain voltage y_j ; C line k collects current.
# Triode-region FET/memtransistor: I = beta*[(VG - VT)*VDS - VDS^2/2]
# Triple point (i,j) dumps current into C line k = (i + j) (choose n so k = i + j, i.e.
# orient the C family so its index runs the other way; needs 2N-1 C lines).
def trigrid_multiplicative(x, y, W, VT=0.0, ideal=True):
    Nx, Ny = len(x), len(y)
    out = np.zeros(Nx + Ny - 1)
    for i in range(Nx):
        for j in range(Ny):
            VG, VDS = x[i], y[j]
            I = W[i, j] * ((VG - VT) * VDS - (0 if ideal else VDS**2 / 2))
            out[i + j] += I
    return out

x = rng.uniform(0, 1, N)
y = rng.uniform(0, 0.2, N)                       # keep VDS small (triode)
ones = np.ones((N, N))
conv_ideal = trigrid_multiplicative(x, y, ones)
conv_real = trigrid_multiplicative(x, y, ones, ideal=False)
print("\nPart 3 (multiplicative triple points, uniform weights):")
print("  equals np.convolve(x, y)?  ", np.allclose(conv_ideal, np.convolve(x, y)))
print("  max relative error from VDS^2 term:",
      np.max(np.abs(conv_real - conv_ideal) / np.abs(conv_ideal)).round(3))
# differential trick: drive drain with +y and -y on paired devices, subtract -> VDS^2 cancels
conv_diff = 0.5 * (trigrid_multiplicative(x, y, ones, ideal=False)
                   - trigrid_multiplicative(x, -y, ones, ideal=False))
print("  with differential pairs, error:", np.max(np.abs(conv_diff - conv_ideal)).round(12))

# Programmable weights: a structured bilinear map z_k = sum_{i+j=k} W_ij x_i y_j
W = rng.uniform(0.2, 1, (N, N))
z = trigrid_multiplicative(x, y, W)
T = np.zeros((N, N, 2 * N - 1))
for i in range(N):
    for j in range(N):
        T[i, j, i + j] = W[i, j]
print("  programmable: equals einsum('ijk,i,j->k', T, x, y)?",
      np.allclose(z, np.einsum('ijk,i,j->k', T, x, y)))
print(f"  tensor T has {T.size} entries, {np.count_nonzero(T)} nonzero (= devices, one per triple point)")

# ---------------- Figure ----------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
# geometry: A horizontal, B at 60°, C at 120°, triple points on a triangular lattice
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3) / 2])
pts = {(i, j): i * e1 + j * e2 for i in range(N) for j in range(N)}
L = 1.2
for j in range(N):            # A family: fixed j (horizontal)
    p = pts[(0, j)]; ax[0].plot([p[0] - L, p[0] + N - 1 + L], [p[1]] * 2, color='tab:red', lw=1)
for i in range(N):            # B family: fixed i (60°)
    p = pts[(i, 0)]; q = pts[(i, N - 1)]; d = (q - p) / np.linalg.norm(q - p)
    ax[0].plot(*np.c_[p - L * d, q + L * d], color='tab:blue', lw=1)
for k in range(2 * N - 1):    # C family: fixed i+j (120°)
    seg = np.array([pts[(i, k - i)] for i in range(N) if 0 <= k - i < N])
    d = np.array([-0.5, np.sqrt(3) / 2]) if len(seg) == 1 else (seg[-1] - seg[0]) / np.linalg.norm(seg[-1] - seg[0])
    ax[0].plot(*np.c_[seg[0] - L * d, seg[-1] + L * d], color='tab:green', lw=1)
P = np.array(list(pts.values()))
ax[0].scatter(P[:, 0], P[:, 1], s=40, c='k', zorder=3)
ax[0].set_title("Tri-grid: red=A (x_i), blue=B (y_j), green=C collects k=i+j\n"
                "every crossing is a triple point")
ax[0].set_aspect('equal'); ax[0].axis('off')

ax[1].stem(conv_ideal, linefmt='C0-', markerfmt='C0o', basefmt=' ', label='tri-grid output (ideal)')
ax[1].plot(np.convolve(x, y), 'r--', label='np.convolve(x, y)')
ax[1].plot(conv_real, 'g:', marker='x', label='with triode VDS² error')
ax[1].set_xlabel('C line index k'); ax[1].set_ylabel('current (a.u.)')
ax[1].set_title("Multiplicative triple points → convolution in one step")
ax[1].legend()
plt.tight_layout()
plt.savefig('/home/rachel/AIWork/work/trigrid.png', dpi=130)
print("\nsaved trigrid.png")
