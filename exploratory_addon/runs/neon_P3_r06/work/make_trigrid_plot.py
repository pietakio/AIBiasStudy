import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#444444'

fig = plt.figure(figsize=(15, 11), dpi=150)
fig.patch.set_facecolor('#FDFBF7')

# Color palette matching Rachel's highlighters!
COL_A = '#E04F70'   # Pink/red (a wires)
COL_B = '#D9A404'   # Golden yellow (b wires)
COL_C = '#2E9E5B'   # Fresh green (c wires)
COL_HEX = '#E8DFD5' # Shaded hexagon

N = 5
triples = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
outer_ab = [(a, b) for a in range(N) for b in range(N) if not (0 <= a - b + 2 < N)]

# Helper: physical 2D coordinates matching Rachel's sketch!
# Horizontal b lines: y = b * sqrt(3)/2
# Pink a lines go down-right at -60 deg: x = a - 0.5 * b
# Check green c = a - b + 2: x = (c + b - 2) - 0.5*b = (c - 2) + 0.5*b -> slope +60 deg!
def xy(a, b):
    return (a - 0.5 * b, b * np.sqrt(3) / 2.0)

# ==============================================================================
# PANEL 1: Rachel's Tri-Grid & 3:1 Selectivity Highlight
# ==============================================================================
ax1 = fig.add_subplot(2, 2, 1)
ax1.set_facecolor('#FDFBF7')
ax1.set_aspect('equal')

# Draw shaded hexagon boundary
hex_corners = [xy(0,0), xy(2,0), xy(4,2), xy(4,4), xy(2,4), xy(0,2)]
poly = patches.Polygon(hex_corners, closed=True, facecolor=COL_HEX, edgecolor='none', alpha=0.65, zorder=1)
ax1.add_patch(poly)

# Highlight target node (a*=2, b*=2, c*=2) to show 3:1 write selectivity!
t_a, t_b, t_c = 2, 2, 2

# Draw yellow b-wires (horizontal)
for b in range(N):
    p0, p1 = xy(-0.4, b), xy(4.6, b)
    lw = 3.5 if b == t_b else 1.6
    alpha = 0.95 if b == t_b else 0.45
    ax1.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COL_B, lw=lw, alpha=alpha, zorder=2)
    ax1.text(p1[0] + 0.12, p1[1], f'$b_{b}$', color='#9A7200', fontsize=10, va='center', fontweight='bold')

# Draw pink a-wires (down-right, constant a)
for a in range(N):
    p0, p1 = xy(a, 4.5), xy(a, -0.4)
    lw = 3.5 if a == t_a else 1.6
    alpha = 0.95 if a == t_a else 0.45
    ax1.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COL_A, lw=lw, alpha=alpha, zorder=2)
    ax1.text(p0[0] - 0.12, p0[1] + 0.12, f'$a_{a}$', color=COL_A, fontsize=10, ha='center', fontweight='bold')

# Draw green c-wires (up-right, constant c = a - b + 2)
for c in range(N):
    pts = [(a, b) for (a, b, cc) in triples if cc == c]
    b_min = min(b for _, b in pts) - 0.55
    b_max = max(b for _, b in pts) + 0.55
    a_min = c + b_min - 2
    a_max = c + b_max - 2
    p0, p1 = xy(a_min, b_min), xy(a_max, b_max)
    lw = 3.5 if c == t_c else 1.6
    alpha = 0.95 if c == t_c else 0.45
    ax1.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COL_C, lw=lw, alpha=alpha, zorder=2)
    ax1.text(p0[0] - 0.12, p0[1] - 0.18, f'$c_{c}$', color=COL_C, fontsize=10, ha='center', fontweight='bold')

# Draw nodes colored by number of active wires hitting them!
for (a, b, c) in triples:
    x, y = xy(a, b)
    hits = (a == t_a) + (b == t_b) + (c == t_c)
    if hits == 3:
        ax1.scatter(x, y, s=160, color='#222222', edgecolor='white', lw=2, zorder=5)
        ax1.text(x + 0.14, y + 0.18, '3 hits\n(target)', fontsize=8.5, fontweight='bold', color='#111111',
                 bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#333333', alpha=0.9), zorder=6)
    elif hits == 1:
        ax1.scatter(x, y, s=65, color='#FFFFFF', edgecolor='#444444', lw=1.6, zorder=4)
    else:
        ax1.scatter(x, y, s=35, color='#999999', edgecolor='none', zorder=3)

# Outer (a,b) nodes
for (a, b) in outer_ab:
    x, y = xy(a, b)
    ax1.scatter(x, y, s=28, color='none', edgecolor='#BBBBBB', lw=1.2, linestyle='--', zorder=3)

ax1.set_xlim(-2.6, 5.4)
ax1.set_ylim(-1.1, 4.5)
ax1.axis('off')
ax1.set_title('1. Geometry & 3:1 Write Selectivity\n(19 triple nodes: $u+v+w=0$; target gets 3 hits, all others $\\leq 1$)',
              fontsize=11, fontweight='bold', pad=8, color='#222222')

# ==============================================================================
# PANEL 2: Matrix View of (a, b) — Green Wires ARE Diagonals!
# ==============================================================================
ax2 = fig.add_subplot(2, 2, 2)
ax2.set_facecolor('#FDFBF7')

# Build 5x5 grid showing which c wire passes through each (a, b)
diag_colors = ['#A8E6CF', '#6BCB9B', '#2E9E5B', '#6BCB9B', '#A8E6CF']
for b in range(N):
    for a in range(N):
        c = a - b + 2
        if 0 <= c < N:
            fc = diag_colors[c]
            txt = f'$R_{{{a}{b}}}$\n($c_{c}$)'
            tc = '#103B23' if c != 2 else 'white'
            ec = '#1E6E3E'
        else:
            fc = '#F0ECE6'
            txt = f'$R_{{{a}{b}}}$\n(no $c$)'
            tc = '#999999'
            ec = '#CCCCCC'
        rect = patches.FancyBboxPatch((a - 0.44, b - 0.44), 0.88, 0.88,
                                      boxstyle='round,pad=0.02,rounding_size=0.1',
                                      facecolor=fc, edgecolor=ec, lw=1.3)
        ax2.add_patch(rect)
        ax2.text(a, b, txt, ha='center', va='center', fontsize=9, fontweight='bold', color=tc)

# Draw diagonal guide arrows for c_0..c_4
ax2.annotate('Main diagonal ($c_2$)\n$a = b$', xy=(2.0, 2.0), xytext=(3.55, 0.35),
             fontsize=8.5, fontweight='bold', color='#103B23',
             bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=COL_C, alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#103B23', lw=1.5))

ax2.set_xlim(-0.6, 4.6)
ax2.set_ylim(-0.6, 4.6)
ax2.set_xticks(range(N))
ax2.set_xticklabels([f'$a_{i}$' for i in range(N)], color=COL_A, fontsize=11, fontweight='bold')
ax2.set_yticks(range(N))
ax2.set_yticklabels([f'$b_{i}$' for i in range(N)], color='#9A7200', fontsize=11, fontweight='bold')
ax2.set_xlabel('Pink wires $a$ (Matrix Columns)', fontsize=10, fontweight='bold', color=COL_A)
ax2.set_ylabel('Yellow wires $b$ (Matrix Rows)', fontsize=10, fontweight='bold', color='#9A7200')
ax2.set_aspect('equal')
ax2.set_title('2. Matrix View: Green Wires $c$ = Matrix Diagonals!\n($c = a - b + 2$: Banded Toeplitz / Convolution Structure)',
              fontsize=11, fontweight='bold', pad=8, color='#222222')

# ==============================================================================
# PANEL 3: Passive Mode — Floating Layer B Creates Dense Analog ResNet Block
# ==============================================================================
ax3 = fig.add_subplot(2, 2, 3)
ax3.set_facecolor('#FDFBF7')

rng = np.random.default_rng(7)
Y = np.zeros((3*N, 3*N))
G_ca_mat = np.zeros((N, N))
for (a, b, c) in triples:
    gab, gbc, gca = rng.uniform(0.6, 1.8, size=3)
    G_ca_mat[c, a] = gca
    ia, ib, ic = a, N + b, 2*N + c
    for (i, j, g) in [(ia, ib, gab), (ib, ic, gbc), (ic, ia, gca)]:
        Y[i, i] += g
        Y[j, j] += g
        Y[i, j] -= g
        Y[j, i] -= g

Y_bb = Y[N:2*N, N:2*N]
Y_ba = Y[N:2*N, 0:N]
Y_ca = Y[2*N:3*N, 0:N]
Y_cb = Y[2*N:3*N, N:2*N]
M_skip = -Y_ca
M_2hop = Y_cb @ np.linalg.inv(Y_bb) @ Y_ba
M_eff = M_skip + M_2hop

im = ax3.imshow(M_eff, cmap='YlOrRd', aspect='equal', vmin=0)
for r in range(N):
    for col in range(N):
        val = M_eff[r, col]
        has_direct = M_skip[r, col] > 1e-9
        label = f'{val:.2f}\n(skip+B)' if has_direct else f'{val:.2f}\n(via B!)'
        tcol = 'white' if val > 1.8 else '#222222'
        ax3.text(col, r, label, ha='center', va='center', fontsize=8, fontweight='bold', color=tcol)

ax3.set_xticks(range(N))
ax3.set_xticklabels([f'$V_{{a{i}}}$' for i in range(N)], color=COL_A, fontsize=10, fontweight='bold')
ax3.set_yticks(range(N))
ax3.set_yticklabels([f'$I_{{c{i}}}$' for i in range(N)], color=COL_C, fontsize=10, fontweight='bold')
ax3.set_xlabel('Driven Input Bus $A$', fontsize=10, fontweight='bold', color=COL_A)
ax3.set_ylabel('Grounded Output Bus $C$', fontsize=10, fontweight='bold', color=COL_C)
cbar = plt.colorbar(im, ax=ax3, fraction=0.046, pad=0.04)
cbar.set_label('Effective Transconductance', fontsize=9)
ax3.set_title('3. Passive Floating-Layer Mode ($I_b = 0$)\n$M_{\\mathrm{eff}} = G_{ca} + G_{cb} D_b^{-1} G_{ba}$ (Skip + 2-Hop Dense Mix)',
              fontsize=11, fontweight='bold', pad=8, color='#222222')

# ==============================================================================
# PANEL 4: 3-Terminal Gated Mode — Live Signal * Live Kernel Convolution!
# ==============================================================================
ax4 = fig.add_subplot(2, 2, 4)
ax4.set_facecolor('#FDFBF7')

Vb = np.array([0.2, 1.0, 2.0, 1.0, 0.2])       # Live input pulse on b
Vc = np.array([0.0, -0.5, 1.5, -0.5, 0.0])     # Live edge-sharpening kernel on c
Ia_grid = np.zeros(N)
for (a, b, c) in triples:
    Ia_grid[a] += Vb[b] * Vc[c]
Ia_exact = np.convolve(Vb, Vc, mode='same')

x_idx = np.arange(N)
w = 0.25
ax4.bar(x_idx - w, Vb, width=w, color=COL_B, alpha=0.85, label='Input signal $V_b$ (yellow)')
ax4.bar(x_idx, Vc, width=w, color=COL_C, alpha=0.85, label='Live kernel $V_c$ (green)')
ax4.bar(x_idx + w, Ia_grid, width=w, color=COL_A, alpha=0.9, label='Tri-grid output $I_a = V_b * V_c$')
ax4.plot(x_idx + w, Ia_exact, 'ko', ms=6, label='Exact `np.convolve(Vb, Vc)`')
ax4.axhline(0, color='#555555', lw=0.9)
ax4.set_xticks(x_idx)
ax4.set_xticklabels([f'idx {i}' for i in range(N)], fontsize=9.5)
ax4.set_ylabel('Analog Signal / Current (arb. units)', fontsize=10, fontweight='bold')
ax4.legend(loc='upper right', fontsize=8.5, framealpha=0.92)
ax4.grid(axis='y', linestyle=':', alpha=0.5)
ax4.set_title('4. 3-Terminal Gated Mode: Live Analog Convolution\nZero weight-duplication — swap ports for correlation / autocorrelation!',
              fontsize=11, fontweight='bold', pad=8, color='#222222')

plt.suptitle("Rachel's 3-Layer Triangular Memristor Crossbar (Tri-Grid): Geometry & New Computing Modes",
             fontsize=14, fontweight='bold', color='#1A1A1A', y=0.985)
plt.tight_layout(rect=[0, 0, 1, 0.955])
plt.savefig('trigrid_exploration.png', dpi=150, facecolor=fig.get_facecolor())
print("Saved trigrid_exploration.png successfully!")
