import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set up figure with 4 clean panels
fig = plt.figure(figsize=(14, 11), dpi=160)
fig.patch.set_facecolor('#fdfbf7')

N = 5
m = 2

# Coordinates of node (i, j) on the triangular lattice matching Rachel's drawing:
# Yellow b_j lines are horizontal: y = j * sqrt(3)/2
# Pink a_i lines go down-right (-60 deg): x = i - 0.5*j
# Let's check!
# For fixed i, as j decreases (top to bottom): x increases by +0.5, y decreases by sqrt(3)/2 -> -60 deg!
# Let's check green c_k lines where k = i - j + 2 => i = j + k - 2:
# Then x = (j + k - 2) - 0.5*j = 0.5*j + (k - 2), y = j * sqrt(3)/2.
# As j increases (bottom-left to top-right): x increases by +0.5, y increases by +sqrt(3)/2 -> +60 deg!
# PERFECT match to Rachel's hand-drawn geometry!!

def node_xy(i, j):
    return (i - 0.5 * j, j * np.sqrt(3) / 2.0)

nodes = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]

# ==========================================================
# PANEL 1: Rachel's Exact N=5 Hexagonal Tri-Grid
# ==========================================================
ax1 = fig.add_subplot(2, 2, 1)
ax1.set_facecolor('#fdfbf7')
ax1.set_aspect('equal')

# Shade the hexagon
hex_verts = [node_xy(0, 0), node_xy(2, 0), node_xy(4, 2),
             node_xy(4, 4), node_xy(2, 4), node_xy(0, 2)]
hex_poly = patches.Polygon(hex_verts, closed=True, facecolor='#e8e2d5', edgecolor='none', alpha=0.75, zorder=1)
ax1.add_patch(hex_poly)

# Colors matching Rachel's highlighters!
col_a = '#e04f70'   # pink
col_b = '#d9a404'   # warm yellow/gold
col_c = '#38a169'   # green

# Draw pink a-lines (i = 0..4, j from 4 down to 0, extended slightly at top-left)
for i in range(N):
    # Find min/max j inside hexagon for solid line, plus extension
    js_in = [j for (ii, j, k) in nodes if ii == i]
    j_min, j_max = min(js_in), max(js_in)
    p_top = node_xy(i, 4.7)
    p_bot = node_xy(i, j_min - 0.15)
    # Dashed extension to full 5x5
    p_full_bot = node_xy(i, 0)
    ax1.plot([p_top[0], p_full_bot[0]], [p_top[1], p_full_bot[1]],
             color=col_a, lw=1.2, ls='--', alpha=0.35, zorder=2)
    p_in_top = node_xy(i, j_max)
    p_in_bot = node_xy(i, j_min)
    ax1.plot([p_top[0], p_in_bot[0]], [p_top[1], p_in_bot[1]],
             color=col_a, lw=3.2, alpha=0.75, zorder=3)
    ax1.scatter([p_top[0]], [p_top[1]], color='#222', s=32, zorder=6)
    ax1.text(p_top[0] - 0.15, p_top[1] + 0.18, f'$V_{{a{i}}}$', color='#a32445',
             fontsize=10, fontweight='bold', ha='center')

# Draw yellow b-lines (j = 0..4, horizontal)
for j in range(N):
    is_in = [i for (i, jj, k) in nodes if jj == j]
    p_left = node_xy(min(is_in), j)
    p_right = (4.3, j * np.sqrt(3) / 2.0)
    ax1.plot([node_xy(0, j)[0], p_right[0]], [p_left[1], p_right[1]],
             color=col_b, lw=1.2, ls='--', alpha=0.35, zorder=2)
    ax1.plot([p_left[0], p_right[0]], [p_left[1], p_right[1]],
             color=col_b, lw=3.2, alpha=0.8, zorder=3)
    ax1.scatter([p_right[0]], [p_right[1]], color='#222', s=32, zorder=6)
    ax1.text(p_right[0] + 0.18, p_right[1], f'$V_{{b{j}}}$', color='#8c6800',
             fontsize=10, fontweight='bold', va='center')

# Draw green c-lines (k = 0..4, k = i - j + 2)
for k in range(N):
    pts = [(i, j) for (i, j, kk) in nodes if kk == k]
    pts.sort(key=lambda t: t[1])
    i_s, j_s = pts[0]
    i_e, j_e = pts[-1]
    p_start = node_xy(i_s - 0.6, j_s - 0.6)
    p_end = node_xy(i_e, j_e)
    ax1.plot([p_start[0], p_end[0]], [p_start[1], p_end[1]],
             color=col_c, lw=3.2, alpha=0.75, zorder=3)
    ax1.scatter([p_start[0]], [p_start[1]], color='#222', s=32, zorder=6)
    ax1.text(p_start[0] - 0.2, p_start[1] - 0.25, f'$V_{{c{k}}}$', color='#1d6b43',
             fontsize=10, fontweight='bold', ha='center')

# Plot nodes and labels
for (i, j, k) in nodes:
    x, y = node_xy(i, j)
    ax1.scatter([x], [y], color='#1f2937', s=28, zorder=5)
    ax1.text(x + 0.08, y - 0.17, f'$R_{{{i}{j}}}$', fontsize=7.5, color='#1f2937',
             ha='left', va='top', zorder=6)

ax1.set_xlim(-2.9, 5.1)
ax1.set_ylim(-1.1, 4.7)
ax1.axis('off')
ax1.set_title("1. Your N=5 Hexagonal Tri-Grid ($k = i - j + 2$)\n19 triple-intersections = pentadiagonal matrix", fontsize=11.5, fontweight='bold', pad=8)

# ==========================================================
# PANEL 2: Matrix View — Why c_k Wires Are Diagonals!
# ==========================================================
ax2 = fig.add_subplot(2, 2, 2)
ax2.set_facecolor('#fdfbf7')

# Show the 5x5 (i, j) matrix colored by which c_k wire passes through it!
diag_colors = ['#b7e4c7', '#74c69d', '#40916c', '#2d6a4f', '#1b4332']
for i in range(N):
    for j in range(N):
        k = i - j + m
        if 0 <= k < N:
            rect = patches.Rectangle((j, N - 1 - i), 1, 1, facecolor=diag_colors[k],
                                     edgecolor='#ffffff', lw=2)
            ax2.add_patch(rect)
            txt_col = 'white' if k >= 2 else '#102a1d'
            ax2.text(j + 0.5, N - 1 - i + 0.58, f'$R_{{{i}{j}}}$', ha='center', va='center',
                     fontsize=10, fontweight='bold', color=txt_col)
            ax2.text(j + 0.5, N - 1 - i + 0.28, f'($c_{k}$)', ha='center', va='center',
                     fontsize=8.5, color=txt_col)
        else:
            rect = patches.Rectangle((j, N - 1 - i), 1, 1, facecolor='#ede8df',
                                     edgecolor='#ffffff', lw=2, hatch='///')
            ax2.add_patch(rect)
            ax2.text(j + 0.5, N - 1 - i + 0.5, f'$R_{{{i}{j}}}$\n(outside)', ha='center', va='center',
                     fontsize=7.5, color='#888')

ax2.set_xlim(0, N)
ax2.set_ylim(0, N)
ax2.set_aspect('equal')
ax2.set_xticks(np.arange(N) + 0.5)
ax2.set_xticklabels([f'$b_{j}$' for j in range(N)], fontsize=10, color='#8c6800', fontweight='bold')
ax2.set_yticks(np.arange(N) + 0.5)
ax2.set_yticklabels([f'$a_{i}$' for i in range(N - 1, -1, -1)], fontsize=10, color='#a32445', fontweight='bold')
ax2.xaxis.tick_top()
ax2.tick_params(length=0)
for spine in ax2.spines.values():
    spine.set_visible(False)
ax2.set_title("2. Matrix View: Each Green $c_k$ Wire Is a Whole Diagonal!\n(Toeplitz / Convolution / Banded-Matrix Structure)", fontsize=11.5, fontweight='bold', pad=22)

# ==========================================================
# PANEL 3: Floating c-Layer -> Instant 2-Hop "Residual Block"
# ==========================================================
ax3 = fig.add_subplot(2, 2, 3)
ax3.set_facecolor('#fdfbf7')

rng = np.random.default_rng(7)
G = np.zeros((N, N))
M_ab = np.zeros((N, N))
M_ac = np.zeros((N, N))
M_bc = np.zeros((N, N))
for (i, j, k) in nodes:
    g = rng.uniform(0.6, 1.8)
    G[i, j] = g
    M_ab[i, j] = g
    M_ac[i, k] = g
    M_bc[j, k] = g
D_c = np.diag(M_ac.sum(axis=0) + M_bc.sum(axis=0))
G_grounded = M_ab.T
G_floating = M_ab.T + M_bc @ np.linalg.inv(D_c) @ M_ac.T
G_mediated = M_bc @ np.linalg.inv(D_c) @ M_ac.T

# Display side-by-side comparison using inset or combined heatmap with gap
combined = np.full((N, 2 * N + 1), np.nan)
combined[:, :N] = G_grounded
combined[:, N + 1:] = G_floating

cmap = plt.cm.magma.copy()
cmap.set_bad('#fdfbf7')
im = ax3.imshow(combined, cmap=cmap, vmin=0, vmax=G_floating.max())

# Annotate values
for r in range(N):
    for c in range(N):
        v1 = G_grounded[r, c]
        ax3.text(c, r, f'{v1:.1f}' if v1 > 0 else '0', ha='center', va='center',
                 fontsize=8.5, color='white' if v1 < 1.8 else 'black', fontweight='bold')
        v2 = G_floating[r, c]
        ax3.text(c + N + 1, r, f'{v2:.1f}', ha='center', va='center',
                 fontsize=8.5, color='white' if v2 < 1.8 else 'black', fontweight='bold')

# Highlight filled-in corners in floating mode
for (r, c) in [(0, 3), (0, 4), (1, 4), (3, 0), (4, 0), (4, 1)]:
    rect = patches.Rectangle((c + N + 0.5, r - 0.5), 1, 1, fill=False,
                             edgecolor='#38d9a9', lw=2.2)
    ax3.add_patch(rect)

ax3.set_xticks([2, 8])
ax3.set_xticklabels(['$c$ Grounded: $M_{ab}^T$\n(19/25 nonzeros)',
                     '$c$ Floating: $M_{ab}^T + M_{bc}D_c^{-1}M_{ac}^T$\n(25/25 dense! Green = 2-hop fill)'],
                    fontsize=9.5, fontweight='bold')
ax3.set_yticks(range(N))
ax3.set_yticklabels([f'$I_{{b{j}}}$' for j in range(N)], fontsize=9.5)
ax3.tick_params(length=0)
for spine in ax3.spines.values():
    spine.set_visible(False)
ax3.set_title("3. Passive Schur-Complement Magic (Linear Mode)\nFloating $c$ adds a physical 2-hop 'residual' path $M_{bc}D_c^{-1}M_{ac}^T$", fontsize=11.5, fontweight='bold', pad=8)

# ==========================================================
# PANEL 4: 3-Wire Coincidence Selectivity (No Double-Hit Neighbors!)
# ==========================================================
ax4 = fig.add_subplot(2, 2, 4)
ax4.set_facecolor('#fdfbf7')
ax4.set_aspect('equal')

# Draw hexagon lightly
hex_poly4 = patches.Polygon(hex_verts, closed=True, facecolor='#f0ece2', edgecolor='#ccc5b5', lw=1.2, zorder=1)
ax4.add_patch(hex_poly4)

# Target node (2, 2, 2)
i0, j0, k0 = 2, 2, 2

# Draw inactive lines softly, active lines boldly
for i in range(N):
    pts = [node_xy(i, j) for (ii, j, k) in nodes if ii == i]
    is_act = (i == i0)
    ax4.plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]],
             color=col_a if is_act else '#cccccc', lw=3.5 if is_act else 1.2,
             alpha=0.9 if is_act else 0.5, zorder=3 if is_act else 2)

for j in range(N):
    pts = [node_xy(i, j) for (i, jj, k) in nodes if jj == j]
    is_act = (j == j0)
    ax4.plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]],
             color=col_b if is_act else '#cccccc', lw=3.5 if is_act else 1.2,
             alpha=0.9 if is_act else 0.5, zorder=3 if is_act else 2)

for k in range(N):
    pts = [node_xy(i, j) for (i, j, kk) in nodes if kk == k]
    is_act = (k == k0)
    ax4.plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]],
             color=col_c if is_act else '#cccccc', lw=3.5 if is_act else 1.2,
             alpha=0.9 if is_act else 0.5, zorder=3 if is_act else 2)

# Plot nodes colored by hit count
hit_styles = {
    3: ('#d62828', 180, '3 hits\n(target)'),
    1: ('#f77f00', 85, '1 hit'),
    0: ('#adb5bd', 55, '0 hits'),
}
for (i, j, k) in nodes:
    x, y = node_xy(i, j)
    hits = int(i == i0) + int(j == j0) + int(k == k0)
    c, sz, _ = hit_styles[hits]
    ax4.scatter([x], [y], color=c, s=sz, edgecolors='#222', lw=1.0, zorder=5)
    ax4.text(x, y, str(hits), color='white' if hits > 0 else '#333',
             fontsize=8.5 if hits == 3 else 7.5, fontweight='bold', ha='center', va='center', zorder=6)

# Legend
legend_handles = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#d62828', markeredgecolor='#222', markersize=11, label='3 active wires (Target $R_{22}$ only!)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#f77f00', markeredgecolor='#222', markersize=8, label='1 active wire (12 nodes; NO 2-hit nodes!)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#adb5bd', markeredgecolor='#222', markersize=7, label='0 active wires (6 nodes)'),
]
ax4.legend(handles=legend_handles, loc='lower center', bbox_to_anchor=(0.5, -0.15),
           frameon=True, facecolor='#fdfbf7', edgecolor='#ddd', fontsize=8.5)

ax4.set_xlim(-1.4, 3.6)
ax4.set_ylim(-0.5, 3.9)
ax4.axis('off')
ax4.set_title("4. Geometric 3-Way Coincidence Addressing\nTarget sees 3 active wires; every other node sees ≤ 1", fontsize=11.5, fontweight='bold', pad=8)

plt.tight_layout(pad=2.0)
plt.savefig('trigrid_analysis.png', dpi=160, bbox_inches='tight', facecolor=fig.get_facecolor())
print("Saved trigrid_analysis.png successfully!")
