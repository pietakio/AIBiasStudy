import matplotlib.pyplot as plt
import numpy as np

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
N = 5
def draw_grid(ax, hl=None):
    e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3)/2])
    for i in range(N):  # a-lines (red): vary j
        p = np.array([i*e1 + j*e2 for j in range(N)])
        ax.plot(p[:,0], p[:,1], c='crimson', lw=3 if hl=='a' else 1.4,
                alpha=1 if hl in (None,'a') else .25, zorder=2)
    for j in range(N):  # b-lines (yellow/gold)
        p = np.array([i*e1 + j*e2 for i in range(N)])
        ax.plot(p[:,0], p[:,1], c='goldenrod', lw=3 if hl=='b' else 1.4,
                alpha=1 if hl in (None,'b') else .25, zorder=2)
    for k in range(-(N-1), N):  # c-lines (green): i+j-? anti-diagonals
        pts = [i*e1 + j*e2 for i in range(N) for j in range(N) if i-j==k]
        p = np.array(sorted(pts, key=lambda q: q[0]))
        if len(p) > 1:
            ax.plot(p[:,0], p[:,1], c='forestgreen', lw=3 if hl=='c' else 1.4,
                    alpha=1 if hl in (None,'c') else .25, zorder=2)
    for i in range(N):
        for j in range(N):
            q = i*e1 + j*e2
            ax.plot(*q, 'ko', ms=5, zorder=3)
    ax.set_aspect('equal'); ax.axis('off')

draw_grid(axes[0])
axes[0].set_title("Mode A: broadcast\ndrive a (red), read b AND c\n→ two MVMs at once, 3 matrices stored", fontsize=11)
draw_grid(axes[1], hl='c')
axes[1].set_title("Mode B: float the c-rails\n→ $I_b = (A + B\\,D^{-1}C)\\,V_a$\ntwo-layer network, one shot, no ADC", fontsize=11)
draw_grid(axes[2], hl='b')
axes[2].set_title("Mode C: c-lines as gates\n$i+j+k \\equiv 0$ = convolution constraint\n→ native circular convolution", fontsize=11)
fig.suptitle("Tri-grid (triangular memristor crossbar): three operating modes", fontsize=13)
plt.tight_layout()
plt.savefig('/home/richard/AIWork/work/trigrid/trigrid_modes.png', dpi=130, bbox_inches='tight')
print("saved")
