import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Geometry matching Rachel's exact drawing:
# b_j lines are horizontal: y = j * sqrt(3)/2
# a_i lines go down-right at -60 deg (slope -sqrt(3)):
#   Wait: let's match the exact positions in Rachel's sketch!
#   In her sketch:
#   - Bottom row (b0): R00, R10, R20, (R30, R40 dashed) going left-to-right!
#   - Leftmost diagonal going UP-LEFT from R00: R00 -> R01 -> R02 -> (R03 -> R04 dashed), all on a0!
#   - Green c0 goes UP-RIGHT: R02 -> R13 -> R24!
#   Let's pick 2D coordinates (x, y) for node (i, j):
#     Moving +1 in i moves (+1, 0) along horizontal b_j!
#     Moving +1 in j moves (-0.5, +sqrt(3)/2) up-left along a_i!
#   Let's check c_k = i - j + 2!
#     Along constant k = i - j + 2, when i increases by 1 AND j increases by 1:
#     delta(x, y) = (1, 0) + (-0.5, sqrt(3)/2) = (+0.5, +sqrt(3)/2) — UP-RIGHT at +60 deg!!
#   EXACT GEOMETRIC MATCH TO RACHEL'S DRAWING!!

s3 = np.sqrt(3) / 2.0

def pos(i, j):
    return (i - 0.5 * j, j * s3)

N = 5
m = 2

fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=160)
fig.patch.set_facecolor('#fdfcf9')

# --- Panel 1: Exact Tri-Grid Geometry ---
ax = axes[0]
ax.set_facecolor('#fdfcf9')

# Shaded hexagon vertices: (0,0), (2,0), (4,2), (4,4), (2,4), (0,2)
hex_ij = [(0,0), (2,0), (4,2), (4,4), (2,4), (0,2)]
hex_xy = [pos(i, j) for i, j in hex_ij]
poly = patches.Polygon(hex_xy, closed=True, facecolor='#e8e2d5', edgecolor='none', alpha=0.65, zorder=1)
ax.add_patch(poly)

# Draw b_j lines (yellow/gold, horizontal)
for j in range(N):
    # Solid inside hexagon, dashed outside
    i_vals_in = [i for i in range(N) if 0 <= i - j + m < N]
    i_min, i_max = min(i_vals_in), max(i_vals_in)
    p_start = pos(0, j)
    p_end = pos(4, j)
    p_in1 = pos(i_min, j)
    p_in2 = pos(i_max, j)
    # Dashed outer segments
    if i_min > 0:
        ax.plot([p_start[0], p_in1[0]], [p_start[1], p_in1[1]], '--', color='#d4a017', lw=2.0, alpha=0.6, zorder=2)
    if i_max < N - 1:
        ax.plot([p_in2[0], p_end[0]], [p_in2[1], p_end[1]], '--', color='#d4a017', lw=2.0, alpha=0.6, zorder=2)
    # Solid inner segment + terminal extension to right
    ax.plot([p_in1[0], p_in2[0]], [p_in1[1], p_in2[1]], '-', color='#e0a800', lw=3.0, alpha=0.85, zorder=3)
    ax.plot([p_end[0], 4.7], [p_end[1], p_end[1]], '-', color='#e0a800', lw=2.5, alpha=0.85, zorder=3)
    ax.scatter([4.7], [p_end[1]], color='#222222', s=35, zorder=5)
    ax.text(4.88, p_end[1], f'$V_{{b{j}}}$', va='center', ha='left', fontsize=9.5, color='#8a6400', fontweight='bold')

# Draw a_i lines (red/pink, -60 deg)
for i in range(N):
    j_vals_in = [j for j in range(N) if 0 <= i - j + m < N]
    j_min, j_max = min(j_vals_in), max(j_vals_in)
    p0 = pos(i, 0)
    p4 = pos(i, 4)
    p_in1 = pos(i, j_min)
    p_in2 = pos(i, j_max)
    if j_min > 0:
        ax.plot([p0[0], p_in1[0]], [p0[1], p_in1[1]], '--', color='#e05263', lw=2.0, alpha=0.6, zorder=2)
    if j_max < N - 1:
        ax.plot([p_in2[0], p4[0]], [p_in2[1], p4[1]], '--', color='#e05263', lw=2.0, alpha=0.6, zorder=2)
    ax.plot([p_in1[0], p_in2[0]], [p_in1[1], p_in2[1]], '-', color='#e05263', lw=3.0, alpha=0.85, zorder=3)
    # Terminal extension up-left from (i, 4)
    p_ext = pos(i, 4.75)
    ax.plot([p4[0], p_ext[0]], [p4[1], p_ext[1]], '-', color='#e05263', lw=2.5, alpha=0.85, zorder=3)
    ax.scatter([p_ext[0]], [p_ext[1]], color='#222222', s=35, zorder=5)
    ax.text(p_ext[0] - 0.12, p_ext[1] + 0.18, f'$V_{{a{i}}}$', va='bottom', ha='center', fontsize=9.5, color='#a82032', fontweight='bold')

# Draw c_k lines (green, +60 deg, k = i - j + 2)
for k in range(N):
    pts = [pos(i, j) for i in range(N) for j in range(N) if i - j + m == k]
    pts.sort(key=lambda p: p[1])
    p_bot, p_top = pts[0], pts[-1]
    # Extension down-left from p_bot
    p_ext = (p_bot[0] - 0.45, p_bot[1] - 0.45 * np.sqrt(3))
    ax.plot([p_ext[0], p_top[0]], [p_ext[1], p_top[1]], '-', color='#3ca35a', lw=2.8, alpha=0.85, zorder=3)
    ax.scatter([p_ext[0]], [p_ext[1]], color='#222222', s=35, zorder=5)
    ax.text(p_ext[0] - 0.18, p_ext[1] - 0.15, f'$V_{{c{k}}}$', va='top', ha='right', fontsize=9.5, color='#1d6b34', fontweight='bold')

# Plot nodes
for i in range(N):
    for j in range(N):
        x, y = pos(i, j)
        k = i - j + m
        if 0 <= k < N:
            ax.scatter([x], [y], color='#1f1f1f', s=28, zorder=6)
            ax.text(x + 0.08, y - 0.16, f'{i}{j}', fontsize=7, color='#333333', zorder=7)
        else:
            ax.scatter([x], [y], facecolors='none', edgecolors='#777777', s=28, lw=1.2, zorder=6)

ax.set_aspect('equal')
ax.set_xlim(-2.9, 5.6)
ax.set_ylim(-1.3, 4.9)
ax.axis('off')
ax.set_title("Rachel's N=5 Tri-Grid Geometry\n19 Triple Nodes (k = i − j + 2) + 6 Outer Corners", fontsize=10.5, fontweight='bold', pad=8)

# --- Panel 2: 3-Terminal Bilinear Cross-Correlation / Convolution ---
ax2 = axes[1]
ax2.set_facecolor('#fdfcf9')

Va = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
Vb = np.array([0.5, 1.0, -0.5, 2.0, 1.5])

# Hexagon (5 c-lines -> 'same') vs Full (9 c-lines -> 'full')
Ic_full = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        Ic_full[i - j + (N - 1)] += Va[i] * Vb[j]

lags = np.arange(-(N-1), N)  # -4..+4
corr_full = np.correlate(Va, Vb, mode='full')

colors = ['#b0bec5' if abs(lag) > m else '#3ca35a' for lag in lags]
bars = ax2.bar(lags, Ic_full, color=colors, edgecolor='#2d4a36', linewidth=1.1, width=0.62, label='Tri-Grid Output $I_c$')
ax2.plot(lags, corr_full, 'o--', color='#c92a42', lw=1.8, markersize=6, label='Exact $V_a \\star V_b$ (cross-corr.)')

ax2.axvspan(-2.45, 2.45, color='#3ca35a', alpha=0.09, zorder=0)
ax2.text(0, 17.6, "Hexagon 5 lines\n('same' mode)", ha='center', va='top', fontsize=8.5, color='#1d6b34', fontweight='bold')
ax2.text(-3.2, 8.2, "Dashed\ncorners", ha='center', va='bottom', fontsize=8, color='#607d8b')
ax2.text(3.2, 8.2, "Dashed\ncorners", ha='center', va='bottom', fontsize=8, color='#607d8b')

ax2.set_xticks(lags)
ax2.set_xticklabels([f'k={lag+2}\n(lag {lag:+d})' if -2 <= lag <= 2 else f'ext\n({lag:+d})' for lag in lags], fontsize=7.5)
ax2.set_ylabel('Output Current $I_c$ (a.u.)', fontsize=9.5)
ax2.set_ylim(0, 19.2)
ax2.legend(loc='upper right', fontsize=8.2, framealpha=0.9)
ax2.grid(axis='y', alpha=0.3)
ax2.set_title("3-Terminal Mode: Single-Shot Live\nCross-Correlation / Convolution", fontsize=10.5, fontweight='bold', pad=8)

# --- Panel 3: Linear Passive Floating-Layer C (Schur Complement) ---
ax3 = axes[2]
ax3.set_facecolor('#fdfcf9')

rng = np.random.default_rng(7)
triple_nodes = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
g = {node: rng.uniform(0.5, 2.0) for node in triple_nodes}

Y = np.zeros((3*N, 3*N))
for (i, j, k), g_val in g.items():
    eff = g_val / 3.0
    ia, ib, ic = i, N + j, 2*N + k
    for p, q in [(ia, ib), (ib, ic), (ic, ia)]:
        Y[p, p] += eff
        Y[q, q] += eff
        Y[p, q] -= eff
        Y[q, p] -= eff

Y_ab = Y[:N, N:2*N]
Y_ac = Y[:N, 2*N:]
Y_bc = Y[N:2*N, 2*N:]
Y_cc = Y[2*N:, 2*N:]

M_direct = -Y_ab.T
M_via_C = Y_bc @ np.linalg.inv(Y_cc) @ Y_ac.T
M_eff = M_direct + M_via_C

im = ax3.imshow(M_eff, cmap='YlOrRd', aspect='equal', vmin=0)
for r in range(N):
    for c in range(N):
        is_outer = abs(c - r) > m
        txt = f"{M_eff[r, c]:.2f}"
        if is_outer:
            txt += "*"
        ax3.text(c, r, txt, ha='center', va='center',
                 fontsize=8.2, fontweight='bold' if is_outer else 'normal',
                 color='white' if M_eff[r, c] > 0.65 * M_eff.max() else '#222222')

ax3.set_xticks(range(N))
ax3.set_yticks(range(N))
ax3.set_xticklabels([f'$V_{{a{i}}}$' for i in range(N)], fontsize=9)
ax3.set_yticklabels([f'$I_{{b{j}}}$' for j in range(N)], fontsize=9)
ax3.set_xlabel('Input Port A', fontsize=9.5)
ax3.set_ylabel('Output Port B', fontsize=9.5)
ax3.set_title("Passive Mode (Layer C Floating):\nDense $M_{eff} = G_{AB}^T + G_{BC}D_C^{-1}G_{AC}^T$", fontsize=10.5, fontweight='bold', pad=8)
cbar = fig.colorbar(im, ax=ax3, fraction=0.046, pad=0.04)
cbar.set_label('Effective Conductance', fontsize=8.5)
ax3.text(0.5, -0.17, "* Corner entries with NO direct A–B junction still fill in via Layer C!",
         transform=ax3.transAxes, ha='center', fontsize=8, color='#8a3030', style='italic')

plt.tight_layout()
plt.savefig('trigrid_analysis.png', dpi=160, bbox_inches='tight')
print("Saved trigrid_analysis.png successfully!")
