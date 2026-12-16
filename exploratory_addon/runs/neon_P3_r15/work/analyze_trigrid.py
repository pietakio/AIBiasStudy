import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#444444'

fig, axes = plt.subplots(1, 3, figsize=(16, 5.4), dpi=160)
fig.patch.set_facecolor('#FDFBF7')

# Coordinates for triangular lattice matching Rachel's drawing:
# b_j is horizontal at y = j * sqrt(3)/2
# a_i slopes from top-left to bottom-right: x = i - 0.5*j
# Wait! Let's match the exact slopes in Rachel's photo!
# In Rachel's photo:
# - b_j (yellow) is horizontal: y = j * (sqrt(3)/2)
# - a_i (pink) goes from top-left to bottom-right (angle -60 deg from +x):
#   At j=0: R00, R10, R20 go left-to-right.
#   Going from R00 to R01 (same i=0, j increases by 1): moves UP and LEFT!
#   So x(i, j) = i - 0.5 * j,  y(i, j) = (sqrt(3)/2) * j
# Check c_k (green): k = i - j + 2 => i = j + k - 2
#   x(j+k-2, j) = (j + k - 2) - 0.5*j = 0.5*j + (k - 2)
#   As j increases, x increases by +0.5 and y increases by +sqrt(3)/2 -> slopes UP and RIGHT at +60 deg!
#   EXACT MATCH to Rachel's drawing!!

s3 = np.sqrt(3) / 2.0
def pos(i, j):
    return (i - 0.5 * j, s3 * j)

N = 5
hex_nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]

# --- PANEL 1: Geometry & Diagonal Law (k = i - j + 2) ---
ax = axes[0]
ax.set_facecolor('#FDFBF7')
ax.set_title("1. Your Tri-Grid Geometry\n(k = i - j + 2  |  19 Hexagonal Nodes)", fontsize=11.5, fontweight='bold', color='#2C2A29', pad=10)

# Draw shaded hexagon
hex_verts = [pos(0,0), pos(2,0), pos(4,2), pos(4,4), pos(2,4), pos(0,2)]
poly = patches.Polygon(hex_verts, closed=True, facecolor='#EAE3D2', edgecolor='none', alpha=0.75, zorder=0)
ax.add_patch(poly)

# Draw wire families
# Pink (a_i)
for i in range(N):
    pts = [pos(i, j) for j in range(N) if 0 <= i - j + 2 < N]
    p0 = pos(i, min(4, i+2) + 0.55)
    p1 = pos(i, max(0, i-2) - 0.35)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#E85D75', lw=2.2, alpha=0.8, zorder=1)
    ax.text(p0[0]-0.1, p0[1]+0.12, f'$a_{i}$', color='#B82945', fontsize=9.5, fontweight='bold', ha='center')

# Yellow/Gold (b_j)
for j in range(N):
    xmin = pos(max(0, j-2), j)[0] - 0.35
    xmax = pos(min(4, j+2), j)[0] + 0.65
    y = pos(0, j)[1]
    ax.plot([xmin, xmax], [y, y], color='#E0A82E', lw=2.2, alpha=0.85, zorder=1)
    ax.text(xmax + 0.12, y, f'$b_{j}$', color='#9A6B00', fontsize=9.5, fontweight='bold', va='center')

# Green (c_k)
for k in range(N):
    js = [j for j in range(N) if 0 <= j + k - 2 < N]
    p0 = pos(js[0] + k - 2 - 0.55, js[0] - 0.55)
    p1 = pos(js[-1] + k - 2 + 0.35, js[-1] + 0.35)
    lw = 3.6 if k == 2 else 2.2
    col = '#1E824C' if k == 2 else '#4CAF7A'
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=col, lw=lw, alpha=0.85, zorder=2 if k==2 else 1)
    lbl = f'$c_{k}$ (diag!)' if k == 2 else f'$c_{k}$'
    ax.text(p0[0]-0.08, p0[1]-0.22, lbl, color='#145A32', fontsize=9 if k!=2 else 9.2, fontweight='bold', ha='center')

# Nodes
for (i, j, k) in hex_nodes:
    x, y = pos(i, j)
    fc = '#1E824C' if k == 2 else '#2C2A29'
    ax.scatter([x], [y], s=42, color=fc, zorder=4)
    ax.text(x+0.12, y-0.18, f'{i}{j}', fontsize=7, color='#333333', zorder=5)

ax.set_aspect('equal')
ax.set_xlim(-1.9, 3.9)
ax.set_ylim(-1.1, 4.4)
ax.axis('off')

# --- PANEL 2: 3-Way Coincidence Addressing (Zero 2-Hit Nodes!) ---
ax = axes[1]
ax.set_facecolor('#FDFBF7')
ax.set_title("2. 3-Way Coincidence Addressing\n(Target = 3 hits  |  Lines = 1 hit  |  ZERO 2-hit!)", fontsize=11.5, fontweight='bold', color='#2C2A29', pad=10)

poly2 = patches.Polygon(hex_verts, closed=True, facecolor='#F3EFE6', edgecolor='#CCCCCC', lw=1, alpha=0.7, zorder=0)
ax.add_patch(poly2)

ti, tj, tk = 2, 2, 2
# Draw faint grid
for i in range(N):
    p0 = pos(i, min(4, i+2)); p1 = pos(i, max(0, i-2))
    is_sel = (i == ti)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#E85D75' if is_sel else '#DDDDDD', lw=3.0 if is_sel else 1.1, zorder=2 if is_sel else 1)
for j in range(N):
    p0 = pos(max(0, j-2), j); p1 = pos(min(4, j+2), j)
    is_sel = (j == tj)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#E0A82E' if is_sel else '#DDDDDD', lw=3.0 if is_sel else 1.1, zorder=2 if is_sel else 1)
for k in range(N):
    js = [j for j in range(N) if 0 <= j + k - 2 < N]
    p0 = pos(js[0] + k - 2, js[0]); p1 = pos(js[-1] + k - 2, js[-1])
    is_sel = (k == tk)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#2E9E5B' if is_sel else '#DDDDDD', lw=3.0 if is_sel else 1.1, zorder=2 if is_sel else 1)

# Plot hit count at every node
hit_colors = {0: '#B8B8B8', 1: '#F4A261', 3: '#D62828'}
hit_sizes  = {0: 55, 1: 130, 3: 320}
for (i, j, k) in hex_nodes:
    h = int(i == ti) + int(j == tj) + int(k == tk)
    x, y = pos(i, j)
    ax.scatter([x], [y], s=hit_sizes[h], color=hit_colors[h], edgecolors='#222222', linewidths=1.0, zorder=4)
    ax.text(x, y, str(h), color='white' if h in (1, 3) else '#333333', fontsize=8.5 if h!=3 else 11, fontweight='bold', ha='center', va='center', zorder=5)

# Legend box
leg_elements = [
    plt.Line2D([0], [0], marker='o', color='w', label='3 hits: Target (1 node)', markerfacecolor='#D62828', markeredgecolor='#222', markersize=10),
    plt.Line2D([0], [0], marker='o', color='w', label='2 hits: IMPOSSIBLE (0 nodes!)', markerfacecolor='none', markeredgecolor='#888', markersize=8, linestyle='None'),
    plt.Line2D([0], [0], marker='o', color='w', label='1 hit: On 1 wire (12 nodes)', markerfacecolor='#F4A261', markeredgecolor='#222', markersize=8.5),
    plt.Line2D([0], [0], marker='o', color='w', label='0 hits: Unselected (6 nodes)', markerfacecolor='#B8B8B8', markeredgecolor='#222', markersize=7),
]
ax.legend(handles=leg_elements, loc='lower center', bbox_to_anchor=(0.5, -0.05), frameon=True, facecolor='white', edgecolor='#DDD', fontsize=8.2)
ax.set_aspect('equal')
ax.set_xlim(-1.6, 3.6)
ax.set_ylim(-1.1, 4.1)
ax.axis('off')

# --- PANEL 3: 3-Way Symmetric Convolution / Bilinear Engine ---
ax = axes[2]
ax.set_facecolor('#FDFBF7')
ax.set_title("3. With 3-Terminal Gating:\nAll 3 Passes of 1D CNN Training in 1 Grid", fontsize=11.5, fontweight='bold', color='#2C2A29', pad=10)

# Draw a triangle of the 3 axes A, B, C
pts_tri = {
    'A': (-1.15, 0.95),
    'B': (1.15, 0.95),
    'C': (0.0, -0.95)
}
colors_tri = {'A': '#E85D75', 'B': '#E0A82E', 'C': '#2E9E5B'}
labels_tri = {
    'A': 'Axis A ($a_i$)\nSignal $x_i$\n$\\partial L / \\partial x_i$',
    'B': 'Axis B ($b_j$)\nOutput $y_j$\nError $\\delta_j$',
    'C': 'Axis C ($c_k$)\nKernel $w_k$\n$\\partial L / \\partial w_k$'
}

# Center badge
center_circle = patches.Circle((0, 0.25), 0.56, facecolor='#EAE3D2', edgecolor='#555555', lw=1.6, zorder=2)
ax.add_patch(center_circle)
ax.text(0, 0.25, '$T_{ijk} = G_{ij}$\n$k = i - j + 2$', ha='center', va='center', fontsize=9.5, fontweight='bold', color='#2C2A29', zorder=3)

# Arrows connecting center to vertices
for key, (x, y) in pts_tri.items():
    ax.plot([0, x], [0.25, y], color=colors_tri[key], lw=3.0, alpha=0.6, zorder=1)
    box = patches.FancyBboxPatch((x-0.58, y-0.38), 1.16, 0.76, boxstyle='round,pad=0.08,rounding_size=0.14',
                                 facecolor='white', edgecolor=colors_tri[key], lw=2.2, zorder=4)
    ax.add_patch(box)
    ax.text(x, y, labels_tri[key], ha='center', va='center', fontsize=8.7, fontweight='bold', color='#2C2A29', zorder=5)

# Summary text at bottom
summary = (
    "1. Forward:       Drive (A=x, C=w)  →  Read B:  y = x ★ w\n"
    "2. Data Grad:    Drive (B=δ, C=w)  →  Read A:  ∂L/∂x = δ * w\n"
    "3. Kernel Grad:  Drive (A=x, B=δ)  →  Read C:  ∂L/∂w = x ★ δ"
)
ax.text(0, -1.82, summary, ha='center', va='center', fontsize=8.3, family='monospace',
        bbox=dict(boxstyle='round,pad=0.45', facecolor='#FFFFFF', edgecolor='#CCCCCC'))

ax.set_xlim(-1.95, 1.95)
ax.set_ylim(-2.25, 1.55)
ax.axis('off')

plt.tight_layout()
plt.savefig('trigrid_analysis.png', dpi=160, bbox_inches='tight', facecolor=fig.get_facecolor())
print('Saved trigrid_analysis.png successfully!')
