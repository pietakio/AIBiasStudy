import matplotlib.pyplot as plt
import numpy as np

PINK, GOLD, GREEN = "#f4716f", "#e8c832", "#7ec850"
GRAY = "#555555"

def draw_grid(ax, n=4, span=8.0):
    """Three families of parallel lines at 0, 60, 120 degrees."""
    offs = np.arange(n) * 1.0
    fams = {}
    # b: horizontal lines y = k
    fams['b'] = [((-span, k), (span, k)) for k in offs]
    # a: direction 60 deg -> lines x - y/tan? param: through (k + y/ sqrt(3)? simpler:
    t = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
    for name, ang, x0s in [('a', np.pi/3, offs), ('c', 2*np.pi/3, offs + (n-1))]:
        t = np.array([np.cos(ang), np.sin(ang)])
        fams[name] = [((k - span*t[0], -span*t[1]), (k + span*t[0], span*t[1]))
                      for k in x0s]
    for name, color in [('a', PINK), ('b', GOLD), ('c', GREEN)]:
        for (p, q) in fams[name]:
            ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=3,
                    solid_capstyle='round', zorder=1)
    # memristor dots at pairwise crossings within window
    ax.set_xlim(-2.2, n + 1.2 + (n-1)*0.5)
    ax.set_ylim(-1.3, n + 0.1)
    ax.set_aspect('equal'); ax.axis('off')

fig, axes = plt.subplots(1, 3, figsize=(15, 5.2))
titles = [
    ("MODE 1 — broadcast / signed weights",
     "drive a   •   ground b, c",
     r"$I_b = G_{ab}^{\top}V_a\quad I_c = G_{ac}^{\top}V_a$"
     "\n" r"signed MVM: $I_b - I_c = (G_{ab}-G_{ac})^{\top}V_a$"),
    ("MODE 2 — fused accumulate",
     "drive a and c   •   ground b",
     r"$I_b = G_{ab}^{\top}V_a + G_{bc}\,V_c$"
     "\n(two matrix products summed in the wires)"),
    ("MODE 3 — floating layer: matrix CHAIN",
     "drive a   •   ground b   •   float c",
     r"$I_b = \left(G_{ab}^{\top} + G_{bc}\,D^{-1} G_{ac}^{\top}\right)V_a$"
     "\n" r"$D=\mathrm{diag}\!\left(\sum_i G_{ac}+\sum_j G_{bc}\right)$ — "
     "a 2-layer network in one passive step"),
]
roles = [
    {'a': 'V in', 'b': 'I out (gnd)', 'c': 'I out (gnd)'},
    {'a': 'V in', 'b': 'I out (gnd)', 'c': 'V in'},
    {'a': 'V in', 'b': 'I out (gnd)', 'c': 'FLOATING\n(hidden layer)'},
]
pos = {'a': (0.03, 0.93), 'b': (0.80, 0.50), 'c': (0.72, 0.05)}
cols = {'a': PINK, 'b': GOLD, 'c': GREEN}

for ax, (title, sub, eq), role in zip(axes, titles, roles):
    draw_grid(ax)
    ax.set_title(title + "\n" + sub, fontsize=11.5)
    for fam, txt in role.items():
        ax.text(*pos[fam], f"{fam}: {txt}", transform=ax.transAxes,
                fontsize=10, fontweight='bold', color='black',
                bbox=dict(boxstyle='round,pad=0.3', fc=cols[fam], alpha=0.85, ec='none'))
    ax.text(0.5, -0.16, eq, transform=ax.transAxes, ha='center',
            fontsize=10.5, color=GRAY)

fig.suptitle("Rachel's tri-grid memristor array — three wire families, three operating modes",
             fontsize=14, y=1.02)
fig.tight_layout()
fig.savefig("trigrid_modes.png", dpi=160, bbox_inches='tight')
print("saved trigrid_modes.png")
