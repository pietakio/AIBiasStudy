"""Three operating modes of the tri-grid, drawn in Rachel's highlighter palette."""
import matplotlib.pyplot as plt
import numpy as np

PINK, YELLOW, GREEN = "#ff6b8a", "#e6c619", "#7ccb5e"
GREY = "#b8b8b8"
N = 5

# triangular-lattice line families inside a rhombus patch
# use axial coords: points p = i*u + j*v, u=(1,0), v=(cos60,sin60)
u = np.array([1.0, 0.0]); v = np.array([0.5, np.sqrt(3)/2])

def fam_lines():
    A, B, C = [], [], []
    for i in range(N):   # a-lines: constant i (run along v)
        A.append((i*u + 0*v, i*u + (N-1)*v))
    for j in range(N):   # b-lines: constant j (run along u)  -> horizontals
        B.append((0*u + j*v, (N-1)*u + j*v))
    for k in range(N):   # c-lines: i + j = k  (run along v-u direction)
        # clip the anti-diagonal i+j=k... use full diagonals of the rhombus
        pts = [(i, k_ - i) for k_ in [k + 2] for i in range(N) if 0 <= k_-i < N]
        pts = [(i, j) for i in range(N) for j in range(N) if i + j == k + 2]
        if len(pts) >= 2:
            p0 = pts[0][0]*u + pts[0][1]*v; p1 = pts[-1][0]*u + pts[-1][1]*v
            C.append((p0, p1))
    return A, B, C

A, B, C = fam_lines()

modes = [
    ("Mode 1 — simulcast\ndrive A → read B and C\n$I_b = G_{ab}^T V_a,\\ \\ I_c = G_{ca} V_a$",
     dict(A=("drive", PINK), B=("read", YELLOW), C=("read", GREEN))),
    ("Mode 2 — fused MAC\ndrive A and C → read B\n$I_b = G_{ab}^T V_a + G_{bc} V_c$\n(RNN cell:  $W h + U x$ in one shot)",
     dict(A=("drive", PINK), B=("read", YELLOW), C=("drive", GREEN))),
    ("Mode 3 — floating layer\ndrive A, float C → read B\n$I_b = (G_{ab}^T + G_{bc} D^{-1} G_{ca})\\, V_a$\n(two-matrix product via relaxation)",
     dict(A=("drive", PINK), B=("read", YELLOW), C=("float", GREEN))),
]

fig, axes = plt.subplots(1, 3, figsize=(15, 5.4))
for ax, (title, roles) in zip(axes, modes):
    for fam, lines in zip("ABC", (A, B, C)):
        role, col = roles[fam]
        lw   = 3.2 if role != "float" else 2.0
        ls   = "-" if role != "float" else (0, (4, 3))
        alpha= 1.0 if role != "float" else 0.75
        for p0, p1 in lines:
            ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=col, lw=lw, ls=ls,
                    alpha=alpha, solid_capstyle="round", zorder=2)
    # nodes
    for i in range(N):
        for j in range(N):
            p = i*u + j*v
            ax.plot(*p, "o", color="#333", ms=5, zorder=3)
    # role legend text
    labels = {"drive": "driven (V in)", "read": "virtual gnd (I out)", "float": "floating (settles)"}
    for y, fam in zip((-0.95, -1.35, -1.75), "ABC"):
        role, col = roles[fam]
        ax.plot([0.1], [y], "s", color=col, ms=10, clip_on=False)
        ax.text(0.45, y, f"{fam}: {labels[role]}", va="center", fontsize=10)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-0.7, N + 1.2); ax.set_ylim(-2.1, N * 0.95)

fig.suptitle("Tri-grid (tripartite memristor network): three operating modes", fontsize=14, y=1.0)
fig.tight_layout()
fig.savefig("trigrid_modes.png", dpi=160, bbox_inches="tight")
print("saved trigrid_modes.png")
