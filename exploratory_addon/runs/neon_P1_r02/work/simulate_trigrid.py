import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import RegularPolygon

# Exact geometry from the user's drawing: N=5, c0=2, k = i - j + 2
N = 5
c0 = 2
nodes = [(i, j, i - j + c0) for i in range(N) for j in range(N) if 0 <= i - j + c0 < N]
assert len(nodes) == 19

# ---------------------------------------------------------
# 1. Nonlinear 3-terminal mode: Live Cross-Correlation / Convolution
#    I_c[k] = sum_{i - j = k - c0} w_{ij} * Va[i] * Vb[j]
# ---------------------------------------------------------
Va = np.array([1.0, 2.0, -1.0, 0.5, 1.5])
Vb = np.array([0.5, -1.0, 2.0, 1.0, -0.5])

# Uniform weights w_ij = 1 -> exact 'same'-mode cross-correlation!
Ic_sim = np.zeros(N)
for (i, j, k) in nodes:
    Ic_sim[k] += 1.0 * Va[i] * Vb[j]

# Compare against numpy.correlate(Va, Vb, mode='same')
# Wait: numpy.correlate(a, v, 'same')[k] = sum_n a[n + k - c0] * v[n] -> i = j + k - c0 -> k = i - j + c0!
Ic_numpy = np.correlate(Va, Vb, mode='same')
print("Live Cross-Correlation verification:")
print("  Tri-grid I_c :", np.round(Ic_sim, 6))
print("  np.correlate :", np.round(Ic_numpy, 6))
assert np.allclose(Ic_sim, Ic_numpy), "Mismatch in cross-correlation!"

# Reversed Vb -> exact 'same'-mode 1D discrete convolution!
Vb_rev = Vb[::-1]
Ic_conv = np.zeros(N)
for (i, j, k) in nodes:
    Ic_conv[k] += 1.0 * Va[i] * Vb_rev[j]
Ic_numpy_conv = np.convolve(Va, Vb, mode='same')
print("Live 1D Convolution (with reversed Vb) verification:")
print("  Tri-grid I_c :", np.round(Ic_conv, 6))
print("  np.convolve  :", np.round(Ic_numpy_conv, 6))
assert np.allclose(Ic_conv, Ic_numpy_conv), "Mismatch in convolution!"

# ---------------------------------------------------------
# 2. Passive Linear Y/Delta mode: Simultaneous MVM + Fault Localization
# ---------------------------------------------------------
rng = np.random.default_rng(42)
G_ideal = {(i, j): rng.uniform(0.5, 2.0) for (i, j, k) in nodes}

# Inject a drift/fault at node (i0, j0) = (3, 1) -> k0 = 3 - 1 + 2 = 4
fault_node = (3, 1)
delta_G = 0.75
G_faulty = dict(G_ideal)
G_faulty[fault_node] += delta_G

Va_test = np.array([1.0, 0.8, 1.2, 0.9, 1.1])

def linear_read(G_map, Va_vec):
    Ib = np.zeros(N)
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        g = G_map[(i, j)]
        Ib[j] += g * Va_vec[i]
        Ic[k] += g * Va_vec[i]
    return Ib, Ic

Ib_id, Ic_id = linear_read(G_ideal, Va_test)
Ib_fl, Ic_fl = linear_read(G_faulty, Va_test)

dIb = Ib_fl - Ib_id
dIc = Ic_fl - Ic_id
j_det = int(np.argmax(np.abs(dIb)))
k_det = int(np.argmax(np.abs(dIc)))
i_det = j_det + k_det - c0
print("\nSingle-Pass Fault Localization verification:")
print(f"  Injected fault at (i, j, k) = ({fault_node[0]}, {fault_node[1]}, {fault_node[0]-fault_node[1]+c0}), dG = {delta_G}")
print(f"  dIb = {np.round(dIb, 4)}")
print(f"  dIc = {np.round(dIc, 4)}")
print(f"  Detected (i, j, k) = ({i_det}, {j_det}, {k_det}), estimated dG = {dIb[j_det]/Va_test[i_det]:.4f}")
assert (i_det, j_det) == fault_node
assert np.isclose(np.sum(Ib_id), np.sum(Ic_id))

# ---------------------------------------------------------
# 3. 5:1 Write-Select Bias Scheme on the 19-node hexagon
# ---------------------------------------------------------
target = (2, 2, 2)
# Shifted so unselected b, c wires are at 0V:
# Target a: +0.2V, Unselected a: -0.2V
# Target b,c: -0.8V, Unselected b,c: 0.0V
V_gc = {}
for (i, j, k) in nodes:
    va = 0.2 if i == target[0] else -0.2
    vb = -0.8 if j == target[1] else 0.0
    vc = -0.8 if k == target[2] else 0.0
    V_gc[(i, j, k)] = va - 0.5 * (vb + vc)

print("\n5:1 Write-Select Scheme verification (target = (2,2,2)):")
unique_vals = sorted(set(np.round(list(V_gc.values()), 6)))
print("  Distinct V_gc values across all 19 nodes:", unique_vals)
assert np.isclose(V_gc[target], 1.0)
assert max(abs(v) for n, v in V_gc.items() if n != target) <= 0.200001

# ---------------------------------------------------------
# 4. Generate a clean 2-panel visualization matching the user's sketch
# ---------------------------------------------------------
# Coordinate mapping matching the user's drawing:
# b-wires are horizontal (y = j * sqrt(3)/2)
# a-wires slope down-right (60 deg from horizontal -> x = i - 0.5*j)
# Wait: check user's drawing!
# Along a0 (i=0): R00 at bottom, R01 up-left, R02 further up-left!
# Along b0 (j=0): R00, R10, R20 going right!
# Along c2 (k=2): R00, R11, R22, R33, R44 going up-right!
# Let's check x = i - 0.5*j, y = j * sqrt(3)/2:
#   R00: (0, 0), R10: (1, 0), R20: (2, 0) -> horizontal going right!
#   R00: (0,0), R01: (-0.5, 0.866), R02: (-1.0, 1.732) -> sloping up-left (i.e. a-wire comes from top-left sloping down-right)!
#   R00: (0,0), R11: (0.5, 0.866), R22: (1.0, 1.732) -> sloping up-right (c-wire from bottom-left sloping up-right)!
# Exact match to the user's photo!

def xy(i, j):
    return (i - 0.5 * j, j * np.sqrt(3) / 2.0)

fig, axes = plt.subplots(1, 2, figsize=(13, 5.8), dpi=150)

for ax in axes:
    ax.set_aspect('equal')
    ax.axis('off')

# Helper to draw the 3 wire families
def draw_wires(ax, highlight_target=None):
    # a-wires (pink/red): constant i
    for i in range(N):
        js = [j for (ii, j, k) in nodes if ii == i]
        jmin, jmax = min(js) - 0.55, max(js) + 0.55
        p1, p2 = xy(i, jmin), xy(i, jmax)
        lw = 3.0 if (highlight_target and i == highlight_target[0]) else 1.5
        alpha = 0.95 if (highlight_target and i == highlight_target[0]) else 0.45
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#e04868', lw=lw, alpha=alpha, zorder=1)
        ax.text(p2[0] - 0.12, p2[1] + 0.12, f'$V_{{a{i}}}$', color='#b82546', fontsize=9.5, ha='center', fontweight='bold')

    # b-wires (amber/yellow): constant j
    for j in range(N):
        is_ = [i for (i, jj, k) in nodes if jj == j]
        imin, imax = min(is_) - 0.55, max(is_) + 0.65
        p1, p2 = xy(imin, j), xy(imax, j)
        lw = 3.0 if (highlight_target and j == highlight_target[1]) else 1.5
        alpha = 0.95 if (highlight_target and j == highlight_target[1]) else 0.55
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#d99b00', lw=lw, alpha=alpha, zorder=1)
        ax.text(p2[0] + 0.25, p2[1], f'$V_{{b{j}}}$', color='#a37300', fontsize=9.5, va='center', fontweight='bold')

    # c-wires (green): constant k = i - j + 2
    for k in range(N):
        pts = [(i, j) for (i, j, kk) in nodes if kk == k]
        (i1, j1), (i2, j2) = min(pts), max(pts)
        p1 = xy(i1 - 0.55, j1 - 0.55)
        p2 = xy(i2 + 0.45, j2 + 0.45)
        lw = 3.0 if (highlight_target and k == highlight_target[2]) else 1.5
        alpha = 0.95 if (highlight_target and k == highlight_target[2]) else 0.45
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#2e9e4f', lw=lw, alpha=alpha, zorder=1)
        ax.text(p1[0] - 0.12, p1[1] - 0.22, f'$V_{{c{k}}}$', color='#1d7337', fontsize=9.5, ha='center', fontweight='bold')

# Panel 1: Convolution / Index Constraint Geometry
ax1 = axes[0]
draw_wires(ax1)
# Highlight diagonal k=2 (main diagonal i=j)
for (i, j, k) in nodes:
    x, y = xy(i, j)
    color = '#2e9e4f' if k == 2 else '#334155'
    size = 190 if k == 2 else 120
    ax1.scatter([x], [y], s=size, color=color, edgecolors='white', lw=1.2, zorder=3)
    ax1.text(x + 0.15, y - 0.17, f'$R_{{{i}{j}}}$', fontsize=7.8, color='#1e293b', zorder=4)

ax1.set_title("Hexagonal Tri-Grid Geometry ($k = i - j + 2$)\n19 nodes; green highlight shows $I_{c2} = \\sum_{i=j} w_{ij} V_{ai} V_{bj}$",
              fontsize=11, pad=12, fontweight='bold')
ax1.set_xlim(-2.1, 4.1)
ax1.set_ylim(-1.1, 4.4)

# Panel 2: 5:1 Write-Select Voltage Map
ax2 = axes[1]
draw_wires(ax2, highlight_target=target)
for (i, j, k) in nodes:
    x, y = xy(i, j)
    v = V_gc[(i, j, k)]
    if (i, j, k) == target:
        c = '#dc2626'
        sz = 520
        txt_c = 'white'
    elif v > 0:
        c = '#f59e0b'
        sz = 400
        txt_c = '#111827'
    else:
        c = '#60a5fa'
        sz = 400
        txt_c = '#111827'
    ax2.scatter([x], [y], s=sz, color=c, edgecolors='#111827', lw=1.2, zorder=3)
    ax2.text(x, y, f'{v:+.1f}V', fontsize=6.8, color=txt_c, ha='center', va='center', fontweight='bold', zorder=4)

ax2.set_title("5:1 Write-Select Immunity (Target $R_{22}$)\nZero 2-hit nodes exist: all 18 unselected nodes see $|V| = 0.2\\,V$",
              fontsize=11, pad=12, fontweight='bold')
ax2.set_xlim(-2.1, 4.1)
ax2.set_ylim(-1.1, 4.4)

plt.tight_layout()
plt.savefig('tri_grid_analysis.png', dpi=150, bbox_inches='tight')
print("\nSaved visualization to tri_grid_analysis.png")
