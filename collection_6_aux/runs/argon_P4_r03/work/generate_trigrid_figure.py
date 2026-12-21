import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

fig, axes = plt.subplots(2, 2, figsize=(14, 12), dpi=160)
fig.patch.set_facecolor('#fcfbf9')

def node_xy(i, j):
    return (i - 0.5 * j, (np.sqrt(3) / 2.0) * j)

# --- PANEL 1: Exact Geometric Reconstruction of Rachel's Tri-Grid ---
ax = axes[0, 0]
ax.set_facecolor('#fcfbf9')

# Draw the shaded hexagon
hex_corners_ij = [(0, 0), (2, 0), (4, 2), (4, 4), (2, 4), (0, 2)]
hex_xy = [node_xy(i, j) for (i, j) in hex_corners_ij]
poly = patches.Polygon(hex_xy, closed=True, facecolor='#d5cec6', edgecolor='#666666', alpha=0.65, zorder=1, lw=1.5)
ax.add_patch(poly)

# Draw b-lines (horizontal, yellow/gold)
for j in range(5):
    # Inside hexagon range for i: max(0, j-2) to min(4, j+2)
    i_min_hex, i_max_hex = max(0, j - 2), min(4, j + 2)
    x_start, y_val = node_xy(i_min_hex, j)
    x_end, _ = node_xy(4.8, j)
    # Full dashed extension for outer nodes
    x_full_start, _ = node_xy(0, j)
    if i_min_hex > 0:
        ax.plot([x_full_start, x_start], [y_val, y_val], '--', color='#d4a017', lw=1.5, alpha=0.7, zorder=2)
    ax.plot([x_start, x_end], [y_val, y_val], '-', color='#eab308', lw=5.0, alpha=0.45, zorder=2)
    ax.plot([x_start, x_end], [y_val, y_val], '-', color='#222222', lw=1.6, zorder=3)
    ax.scatter([x_end], [y_val], color='#111111', s=55, zorder=5)
    ax.text(x_end + 0.15, y_val, f'$V_{{b{j}}}$ ($I_{{b{j}}}$)', va='center', ha='left', fontsize=9.5, fontweight='bold', color='#785200')

# Draw a-lines (120 deg, pink/coral)
for i in range(5):
    j_min_hex, j_max_hex = max(0, i - 2), min(4, i + 2)
    x_bot, y_bot = node_xy(i, 0)
    x_hex_bot, y_hex_bot = node_xy(i, j_min_hex)
    x_hex_top, y_hex_top = node_xy(i, j_max_hex)
    x_top, y_top = node_xy(i, 4.7)
    if j_min_hex > 0:
        ax.plot([x_bot, x_hex_bot], [y_bot, y_hex_bot], '--', color='#f43f5e', lw=2.2, alpha=0.7, zorder=2)
    ax.plot([x_hex_bot, x_top], [y_hex_bot, y_top], '-', color='#fb7185', lw=5.0, alpha=0.45, zorder=2)
    ax.plot([x_hex_bot, x_top], [y_hex_bot, y_top], '-', color='#222222', lw=1.6, zorder=3)
    ax.scatter([x_top], [y_top], color='#111111', s=55, zorder=5)
    ax.text(x_top - 0.08, y_top + 0.14, f'$V_{{a{i}}}$', va='bottom', ha='center', fontsize=9.5, fontweight='bold', color='#be123c')

# Draw c-lines (60 deg, green)
for k in range(5):
    # k = i - j + 2 => i = j + k - 2
    j_vals = [j for j in range(5) if 0 <= j + k - 2 <= 4]
    j_min, j_max = min(j_vals), max(j_vals)
    x_c_start, y_c_start = node_xy((j_min - 0.75) + k - 2, j_min - 0.75)
    x_c_end, y_c_end = node_xy(j_max + k - 2, j_max)
    ax.plot([x_c_start, x_c_end], [y_c_start, y_c_end], '-', color='#4ade80', lw=5.0, alpha=0.45, zorder=2)
    ax.plot([x_c_start, x_c_end], [y_c_start, y_c_end], '-', color='#222222', lw=1.6, zorder=3)
    ax.scatter([x_c_start], [y_c_start], color='#111111', s=55, zorder=5)
    ax.text(x_c_start - 0.08, y_c_start - 0.18, f'$V_{{c{k}}}$ ($I_{{c{k}}}$)', va='top', ha='center', fontsize=9.5, fontweight='bold', color='#15803d')

# Plot nodes R_ij
for i in range(5):
    for j in range(5):
        k = i - j + 2
        x, y = node_xy(i, j)
        in_hex = (0 <= k <= 4)
        if in_hex:
            ax.scatter([x], [y], color='#ffffff', edgecolor='#111111', s=42, lw=1.4, zorder=6)
            ax.text(x + 0.06, y - 0.19, f'$R_{{{i}{j}}}$', fontsize=8, color='#111111', fontweight='bold', zorder=7)
        else:
            ax.scatter([x], [y], color='#cccccc', edgecolor='#666666', s=28, lw=1.0, zorder=4)
            ax.text(x + 0.06, y - 0.19, f'$R_{{{i}{j}}}$', fontsize=7.5, color='#666666', zorder=5)

ax.set_title('1. Geometric Reconstruction of Your Tri-Grid ($k = i - j + 2$)', fontsize=12, fontweight='bold', pad=12)
ax.set_aspect('equal')
ax.axis('off')
ax.set_xlim(-2.6, 5.7)
ax.set_ylim(-1.1, 4.7)

# --- PANEL 2: Matrix / Index Space (i, j) & Diagonal Band Slicing ---
ax2 = axes[0, 1]
ax2.set_facecolor('#fcfbf9')

c_colors = ['#16a34a', '#0d9488', '#2563eb', '#9333ea', '#db2777']
for k in range(5):
    pts = [(i, j) for i in range(5) for j in range(5) if i - j + 2 == k]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax2.plot(xs, ys, '-', color=c_colors[k], lw=6, alpha=0.35, zorder=2)
    ax2.plot(xs, ys, '--', color=c_colors[k], lw=1.5, zorder=3, label=f'$c_{k}$: lag $i-j = {k-2}$ ({len(pts)} nodes)')

for i in range(5):
    for j in range(5):
        k = i - j + 2
        in_hex = (0 <= k <= 4)
        if in_hex:
            ax2.scatter([i], [j], s=260, facecolor='#ffffff', edgecolor='#111111', lw=1.8, zorder=4)
            ax2.text(i, j, f'${i},{j}$', ha='center', va='center', fontsize=8.5, fontweight='bold', zorder=5)
        else:
            ax2.scatter([i], [j], s=180, facecolor='#eeeeee', edgecolor='#999999', lw=1.0, linestyle='--', zorder=3)
            ax2.text(i, j, f'${i},{j}$', ha='center', va='center', fontsize=8, color='#888888', zorder=4)

ax2.set_xticks(range(5))
ax2.set_yticks(range(5))
ax2.set_xticklabels([f'$a_{i}$ ($i={i}$)' for i in range(5)], fontsize=9.5, color='#be123c', fontweight='bold')
ax2.set_yticklabels([f'$b_{j}$ ($j={j}$)' for j in range(5)], fontsize=9.5, color='#785200', fontweight='bold')
ax2.grid(True, linestyle=':', alpha=0.5, color='#888888')
ax2.set_xlim(-0.6, 4.6)
ax2.set_ylim(-0.6, 4.6)
ax2.legend(loc='upper left', fontsize=8.5, framealpha=0.9)
ax2.set_title('2. Index Space: $c_k$ Wires Native-Slice the Toeplitz Diagonals!', fontsize=12, fontweight='bold', pad=12)

# --- PANEL 3: 3-Way Coincidence Selection (Sneak-Path / Half-Select Reduction) ---
ax3 = axes[1, 0]
ax3.set_facecolor('#fcfbf9')

target_i, target_j = 2, 2
target_k = target_i - target_j + 2 # k = 2

for i in range(5):
    for j in range(5):
        k = i - j + 2
        if not (0 <= k <= 4):
            continue
        x, y = node_xy(i, j)
        lines_active = int(i == target_i) + int(j == target_j) + int(k == target_k)
        if lines_active == 3:
            color = '#ef4444'
            size = 240
            label_txt = '3/3\n(100%)'
            t_col = 'white'
        elif lines_active == 1:
            color = '#fde047'
            size = 160
            label_txt = '1/3'
            t_col = '#333333'
        else:
            color = '#e5e7eb'
            size = 130
            label_txt = '0'
            t_col = '#777777'
        ax3.scatter([x], [y], s=size, facecolor=color, edgecolor='#222222', lw=1.4, zorder=5)
        ax3.text(x, y, label_txt, ha='center', va='center', fontsize=7.5, fontweight='bold', color=t_col, zorder=6)

# Draw active lines for (2,2,2)
x1, y1 = node_xy(2, 0)
x2, y2 = node_xy(2, 4)
ax3.plot([x1, x2], [y1, y2], '-', color='#f43f5e', lw=3.0, zorder=3, label='Active $a_2$ (+V/3)')
x1, y1 = node_xy(0, 2)
x2, y2 = node_xy(4, 2)
ax3.plot([x1, x2], [y1, y2], '-', color='#eab308', lw=3.0, zorder=3, label='Active $b_2$ (+V/3)')
x1, y1 = node_xy(0, 0)
x2, y2 = node_xy(4, 4)
ax3.plot([x1, x2], [y1, y2], '-', color='#22c55e', lw=3.0, zorder=3, label='Active $c_2$ (+V/3)')

ax3.set_title('3. 3-Way Addressing: Max Non-Target Overlap Drops $1/2 \\rightarrow 1/3$!', fontsize=12, fontweight='bold', pad=12)
ax3.set_aspect('equal')
ax3.axis('off')
ax3.set_xlim(-1.5, 4.5)
ax3.set_ylim(-0.5, 4.0)
ax3.legend(loc='upper left', fontsize=8.5, framealpha=0.9)

# --- PANEL 4: Simultaneous Dual Readout vs Floating-Layer Schur Coupling ---
ax4 = axes[1, 1]
ax4.set_facecolor('#fcfbf9')

# Simulate a concrete weight pattern on the 19 hexagonal nodes
np.random.seed(7)
G = np.zeros((5, 5))
for i in range(5):
    for j in range(5):
        if 0 <= i - j + 2 <= 4:
            # Create a structured pattern + ripple
            G[i, j] = 1.0 + 0.6 * np.cos(0.9 * (i - j)) + 0.4 * np.sin(0.8 * i + 0.5 * j)

Va = np.array([1.0, 0.5, -0.2, 0.8, -0.5])

# Mode A: Both b and c grounded (Simultaneous Orthogonal + Diagonal Projection)
Ib_grounded = G.T @ Va
Ic_grounded = np.zeros(5)
for i in range(5):
    for j in range(5):
        k = i - j + 2
        if 0 <= k <= 4:
            Ic_grounded[k] += G[i, j] * Va[i]

# Mode B: b-wires floating! Each node (i,j) has a Y-junction with conductances G[i,j] to a_i, b_j, c_k
# When b_j floats, its voltage Vb[j] settles to the weighted mean of (Va[i] + Vc[k])/2 along row j!
# With Vc = 0 (virtual ground), Vb[j] = sum_i G[i,j]*Va[i] / (2 * sum_i G[i,j])
Vb_float = np.zeros(5)
for j in range(5):
    denom = 2.0 * np.sum(G[:, j])
    if denom > 0:
        Vb_float[j] = np.sum(G[:, j] * Va) / denom

# Current into c_k when b floats (in Delta/Y coupling):
Ic_floating_b = np.zeros(5)
for i in range(5):
    for j in range(5):
        k = i - j + 2
        if 0 <= k <= 4:
            # Direct a->c current plus indirect a->b->c current via floating b_j
            Ic_floating_b[k] += G[i, j] * (Va[i] + Vb_float[j])

x_idx = np.arange(5)
width = 0.26
ax4.bar(x_idx - width, Ib_grounded, width, label='$I_{b,j}$: Column Sum $\\sum_i G_{ij}V_{a,i}$', color='#eab308', edgecolor='#222222')
ax4.bar(x_idx, Ic_grounded, width, label='$I_{c,k}$: Diagonal Sum $\\sum_{i-j=k-2} G_{ij}V_{a,i}$', color='#22c55e', edgecolor='#222222')
ax4.bar(x_idx + width, Ic_floating_b, width, label='$I_{c,k}$ (when $b$ floats): 2-Hop Schur Coupled', color='#6366f1', edgecolor='#222222')

ax4.axhline(0, color='#333333', lw=1)
ax4.set_xticks(x_idx)
ax4.set_xticklabels([f'Index $0..4$\n($j,k={idx}$)' for idx in x_idx], fontsize=9)
ax4.set_ylabel('Output Current (a.u.)', fontsize=10, fontweight='bold')
ax4.set_title('4. New Computations: Dual Radon Readout & Floating-Layer Coupling', fontsize=12, fontweight='bold', pad=12)
ax4.legend(loc='upper right', fontsize=8.5, framealpha=0.9)
ax4.grid(True, axis='y', linestyle=':', alpha=0.5)

plt.tight_layout(pad=2.0)
plt.savefig('trigrid_analysis.png', dpi=160)
print("Saved trigrid_analysis.png")
