import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set up clean, warm-toned scientific plot
plt.rcParams['font.size'] = 10
fig, axes = plt.subplots(2, 2, figsize=(13, 10.5), dpi=150)
fig.patch.set_facecolor('#FDFBF7')

N = 5
r = 2
nodes = [(i, j, i - j + r) for i in range(N) for j in range(N) if 0 <= i - j + r < N]

# Helper: triangular lattice 2D coordinates matching Rachel's exact drawing!
# Horizontal b_j: y = j * sqrt(3)/2
# Pink a_i (top-left to bottom-right): slopes at -60 deg -> x = i - 0.5*j? Wait let's check!
# On b_0 (y=0): R00 at x=0, R10 at x=1, R20 at x=2, R30 at x=3, R40 at x=4.
# On b_1 (y=s): R01 is UP-LEFT of R00 -> x = i - 0.5*j!
# Let's check green c_k (bottom-left to top-right):
# Along c_2: R00 (0, 0), R11 (0.5, s), R22 (1.0, 2s), R33 (1.5, 3s), R44 (2.0, 4s) -> slope = +60 deg!
# Along c_0: R02 (-1, 2s), R13 (-0.5, 3s), R24 (0, 4s) -> slope = +60 deg!
# EXACT MATCH to Rachel's drawing!
s = np.sqrt(3) / 2.0
def pos(i, j):
    return np.array([i - 0.5 * j, j * s])

# =========================================================
# PANEL A: Rachel's Tri-Grid Geometry & Cube-Slice Symmetry
# =========================================================
ax = axes[0, 0]
ax.set_facecolor('#FDFBF7')

# Shaded hexagon polygon: vertices R00, R20, R42, R44, R24, R02
hex_ij = [(0,0), (2,0), (4,2), (4,4), (2,4), (0,2)]
hex_pts = np.array([pos(i, j) for (i, j) in hex_ij])
ax.add_patch(patches.Polygon(hex_pts, closed=True, facecolor='#EAE3D2', edgecolor='#555', lw=1.8, alpha=0.8, zorder=1))

# Draw b (yellow/gold horizontal) lines
for j in range(N):
    p0 = pos(0, j) - np.array([0.4, 0])
    p1 = pos(4, j) + np.array([0.7, 0])
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#E6B800', lw=3.2, alpha=0.65, zorder=2)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#222', lw=0.8, alpha=0.7, zorder=3)
    ax.text(p1[0] + 0.1, p1[1], f'$V_{{b{j}}}$', va='center', ha='left', fontsize=9, fontweight='bold', color='#8C6D00')

# Draw a (pink/coral top-left to bottom-right) lines
for i in range(N):
    p_top = pos(i, 4) + np.array([-0.35, 0.35*np.sqrt(3)])
    p_bot = pos(i, 0) + np.array([0.2, -0.2*np.sqrt(3)])
    ax.plot([p_top[0], p_bot[0]], [p_top[1], p_bot[1]], color='#F06292', lw=3.2, alpha=0.6, zorder=2)
    ax.plot([p_top[0], p_bot[0]], [p_top[1], p_bot[1]], color='#222', lw=0.8, alpha=0.7, zorder=3)
    ax.text(p_top[0] - 0.05, p_top[1] + 0.12, f'$V_{{a{i}}}$', va='bottom', ha='center', fontsize=9, fontweight='bold', color='#AD1457')

# Draw c (green bottom-left to top-right) lines
for k in range(N):
    # nodes with i - j = k - 2
    pts_k = [pos(i, j) for (i, j, kk) in nodes if kk == k]
    p_start = pts_k[0] - np.array([0.45, 0.45*np.sqrt(3)])
    p_end = pts_k[-1] + np.array([0.25, 0.25*np.sqrt(3)])
    ax.plot([p_start[0], p_end[0]], [p_start[1], p_end[1]], color='#4CAF50', lw=3.2, alpha=0.6, zorder=2)
    ax.plot([p_start[0], p_end[0]], [p_start[1], p_end[1]], color='#222', lw=0.8, alpha=0.7, zorder=3)
    ax.text(p_start[0] - 0.08, p_start[1] - 0.12, f'$V_{{c{k}}}$', va='top', ha='right', fontsize=9, fontweight='bold', color='#1B5E20')

# Mark triple-intersection nodes vs outer corner nodes
for i in range(N):
    for j in range(N):
        p = pos(i, j)
        k = i - j + r
        if 0 <= k < N:
            ax.scatter(p[0], p[1], s=48, color='#263238', edgecolor='white', lw=1.0, zorder=5)
            ax.text(p[0] + 0.08, p[1] - 0.17, f'{i}{j}', fontsize=6.8, color='#333', zorder=6)
        else:
            ax.scatter(p[0], p[1], s=32, facecolor='white', edgecolor='#999', lw=1.0, linestyle='--', zorder=4)

ax.set_title('A. Tri-Grid Geometry: Slice $x+y+z=6$ of a $5^3$ Cube\n(19 triple-intersection nodes in hexagon; $k = i - j + 2$)', fontweight='bold', fontsize=10.5, pad=10)
ax.set_aspect('equal')
ax.set_xlim(-2.9, 5.5)
ax.set_ylim(-1.1, 4.7)
ax.axis('off')

# =========================================================
# PANEL B: 3:1 Coincidence Selectivity (Zero 2-of-3 Nodes!)
# =========================================================
ax = axes[0, 1]
ax.set_facecolor('#FDFBF7')
i0, j0, k0 = 2, 2, 2  # Target center node R22

ax.add_patch(patches.Polygon(hex_pts, closed=True, facecolor='#F5F1E8', edgecolor='#777', lw=1.4, zorder=1))

# Highlight the 3 active wires passing through R22
p_a0, p_a1 = pos(i0, 4), pos(i0, 0)
p_b0, p_b1 = pos(0, j0), pos(4, j0)
p_c0, p_c1 = pos(0, 0), pos(4, 4)
ax.plot([p_a0[0], p_a1[0]], [p_a0[1], p_a1[1]], color='#E91E63', lw=4, alpha=0.35, zorder=2, label='Active $a_2$ (+V/3)')
ax.plot([p_b0[0], p_b1[0]], [p_b0[1], p_b1[1]], color='#FFB300', lw=4, alpha=0.45, zorder=2, label='Active $b_2$ (+V/3)')
ax.plot([p_c0[0], p_c1[0]], [p_c0[1], p_c1[1]], color='#43A047', lw=4, alpha=0.35, zorder=2, label='Active $c_2$ (+V/3)')

color_map = {0: '#CFD8DC', 1: '#64B5F6', 3: '#D32F2F'}
size_map = {0: 150, 1: 210, 3: 360}
for (i, j, k) in nodes:
    hits = int(i == i0) + int(j == j0) + int(k == k0)
    p = pos(i, j)
    ax.scatter(p[0], p[1], s=size_map[hits], color=color_map[hits], edgecolor='#222', lw=1.2, zorder=5)
    txt_col = 'white' if hits == 3 else '#111'
    lbl = '3' if hits == 3 else ('1' if hits == 1 else '0')
    ax.text(p[0], p[1], lbl, ha='center', va='center', fontsize=9, fontweight='bold', color=txt_col, zorder=6)

ax.set_title('B. 3-Wire Coincidence Selectivity (Target: $R_{22}$)\nTarget sees 3/3; neighbors see 1/3; ZERO 2/3 cells!', fontweight='bold', fontsize=10.5, pad=10)
ax.legend(loc='lower right', fontsize=8.5, frameon=True, facecolor='white')
ax.set_aspect('equal')
ax.set_xlim(-1.6, 3.8)
ax.set_ylim(-0.5, 4.0)
ax.axis('off')

# =========================================================
# PANEL C: Floating-c Schur Complement (Passive 2-Hop MVM!)
# =========================================================
ax = axes[1, 0]
rng = np.random.default_rng(7)
G = np.zeros((N, N))
for (i, j, k) in nodes:
    G[i, j] = rng.uniform(0.3, 1.0)

Y = np.zeros((3*N, 3*N))
for (i, j, k) in nodes:
    g = G[i, j]
    ia, ib, ic = i, N+j, 2*N+k
    for u, v in [(ia, ib), (ib, ic), (ic, ia)]:
        Y[u, u] += g; Y[v, v] += g; Y[u, v] -= g; Y[v, u] -= g

Mab = -Y[0:N, N:2*N]
Mac = -Y[0:N, 2*N:3*N]
Mbc = -Y[N:2*N, 2*N:3*N]
Dc = Y[2*N:3*N, 2*N:3*N]

Direct = Mab.T
TwoHop = Mbc @ np.linalg.inv(Dc) @ Mac.T
Eff = Direct + TwoHop

# Show side-by-side comparison inside Panel C by concatenating with a narrow white separator
sep = np.full((N, 1), np.nan)
combined = np.hstack([Direct, sep, TwoHop])
im = ax.imshow(combined, cmap='YlOrRd', vmin=0, vmax=1.0, aspect='equal')

# Annotate cells
for row in range(N):
    for col in range(N):
        v1 = Direct[row, col]
        ax.text(col, row, f'{v1:.2f}' if v1 > 0 else '0', ha='center', va='center',
                fontsize=8, color='white' if v1 > 0.6 else ('#999' if v1 == 0 else '#111'), fontweight='bold' if v1 > 0 else 'normal')
        v2 = TwoHop[row, col]
        ax.text(col + N + 1, row, f'{v2:.2f}', ha='center', va='center',
                fontsize=8, color='white' if v2 > 0.6 else '#111', fontweight='bold')

ax.set_xticks(list(range(N)) + list(range(N+1, 2*N+1)))
ax.set_xticklabels([f'$a_{i}$' for i in range(N)] + [f'$a_{i}$' for i in range(N)], fontsize=8.5)
ax.set_yticks(range(N))
ax.set_yticklabels([f'$b_{j}$' for j in range(N)], fontsize=8.5)
ax.axvline(N, color='#FDFBF7', lw=14)
ax.text(2.0, -0.8, 'Direct $M_{ab}^T$ (banded)', ha='center', fontsize=9.5, fontweight='bold', color='#555')
ax.text(8.0, -0.8, '2-Hop $M_{bc} D_c^{-1} M_{ac}^T$ (full!)', ha='center', fontsize=9.5, fontweight='bold', color='#B71C1C')
ax.set_title('C. Passive Floating-$c$ Mode: Analog Schur Complement\n$I_b = -(M_{ab}^T + M_{bc} D_c^{-1} M_{ac}^T) V_a$ fills missing corners!', fontweight='bold', fontsize=10.5, pad=22)

# =========================================================
# PANEL D: Exact 3-Way Conv / Backprop Verification
# =========================================================
ax = axes[1, 1]
ax.set_facecolor('#FDFBF7')

b_sig = np.array([1.0, 2.0, 3.0, 1.0, 0.5])
c_ker = np.array([0.0, 0.5, 1.0, -0.5, 0.0])
da_err = np.array([0.2, -0.5, 1.0, 0.3, -0.1])

a_tri = np.zeros(N); db_tri = np.zeros(N); dc_tri = np.zeros(N)
for (i, j, k) in nodes:
    a_tri[i] += b_sig[j] * c_ker[k]
    db_tri[j] += da_err[i] * c_ker[k]
    dc_tri[k] += da_err[i] * b_sig[j]

a_ref = np.convolve(b_sig, c_ker, mode='same')
db_ref = np.correlate(da_err, c_ker, mode='same')
dc_ref = np.correlate(da_err, b_sig, mode='same')

x = np.arange(N)
w = 0.25
ax.bar(x - w, a_tri, width=w, color='#EC407A', alpha=0.85, label='Forward: $a = b * c$ (read $a$)')
ax.scatter(x - w, a_ref, color='#880E4F', marker='o', s=45, zorder=5)

ax.bar(x, db_tri, width=w, color='#FFCA28', alpha=0.9, label='Data grad: $\\delta b = \\delta a \\star c$ (read $b$)')
ax.scatter(x, db_ref, color='#E65100', marker='s', s=40, zorder=5)

ax.bar(x + w, dc_tri, width=w, color='#66BB6A', alpha=0.85, label='Weight grad: $\\delta c = \\delta a \\star b$ (read $c$)')
ax.scatter(x + w, dc_ref, color='#1B5E20', marker='^', s=45, zorder=5)

ax.axhline(0, color='#444', lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels([f'idx {i}' for i in range(N)])
ax.set_ylabel('Output Vector Value')
ax.set_title('D. Multiplicative 3-Terminal Mode: All 3 CNN Passes\n(Bars = Tri-Grid Hardware; Dots = Exact NumPy Conv/Corr)', fontweight='bold', fontsize=10.5, pad=10)
ax.legend(loc='upper right', fontsize=8.3, frameon=True, facecolor='white')
ax.grid(axis='y', alpha=0.3)

plt.tight_layout(pad=2.0)
plt.savefig('trigrid_analysis.png', dpi=150, facecolor=fig.get_facecolor())
print('Saved trigrid_analysis.png successfully!')
