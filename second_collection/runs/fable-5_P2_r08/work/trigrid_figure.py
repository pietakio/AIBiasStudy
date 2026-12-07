"""Figure: tri-grid geometry (left) and its hidden-layer equivalent (right)."""
import numpy as np
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.5))
N = 5

# ---- Left: three line families at 60 degrees (rhombic window) ----
e_a = np.array([np.cos(np.deg2rad(60)), np.sin(np.deg2rad(60))])   # a-lines run along 60 deg
e_b = np.array([1.0, 0.0])                                          # b-lines horizontal
for i in range(N):
    p = i * e_b
    ax1.plot(*zip(p - 1.2*e_a, p + (N-1+1.2)*e_a), color='crimson', lw=2.2, alpha=.8,
             zorder=1)
    q = i * e_a
    ax1.plot(*zip(q - 1.2*e_b, q + (N-1+1.2)*e_b), color='goldenrod', lw=2.2, alpha=.9,
             zorder=1)
# c-lines: direction e_a - e_b (120 deg), through anti-diagonals i+j = const
e_c = e_a - e_b
for s in range(2*N - 1):
    # anchor on a point with i + j = s
    i0 = min(s, N-1); j0 = s - i0
    p0 = j0 * e_b + i0 * e_a  # point on line
    ax1.plot(*zip(p0 - 1.2*e_c*(min(s,N-1)-max(0,s-N+1)+2)/2 - 0*e_c,
                  p0 + 1.2*e_c*2), color='seagreen', lw=2.2, alpha=.65, zorder=0)
# junction dots
for i in range(N):
    for j in range(N):
        pt = j * e_b + i * e_a
        ax1.plot(*pt, 'ko', ms=5, zorder=3)
ax1.set_title("Tri-grid: 3 wire families, 60° apart\n"
              r"junction $(a_i, b_j)$ lies on line $c_{i+j}$", fontsize=11)
ax1.text(-1.3, 2.2, "a-lines\n(drive $V_a$)", color='crimson', fontsize=10)
ax1.text(5.1, 0.0, "b-lines\n(virtual gnd,\nread $I_b$)", color='goldenrod', fontsize=10)
ax1.text(3.3, 4.6, "c-lines (float)", color='seagreen', fontsize=10)
ax1.set_aspect('equal'); ax1.axis('off')

# ---- Right: equivalent two-layer network ----
ya = np.linspace(0, 4, N); yc = np.linspace(0.3, 3.7, N); yb = np.linspace(0, 4, N)
xa, xc, xb = 0, 1.6, 3.2
for i in range(N):
    for k in range(N):
        ax2.plot([xa, xc], [ya[i], yc[k]], color='seagreen', lw=.8, alpha=.5)
    for j in range(N):
        ax2.plot([xa, xb], [ya[i], yb[j]], color='lightgray', lw=.6, alpha=.6, zorder=0)
for k in range(N):
    for j in range(N):
        ax2.plot([xc, xb], [yc[k], yb[j]], color='seagreen', lw=.8, alpha=.5)
ax2.plot([xa]*N, ya, 'o', color='crimson', ms=10, zorder=3)
ax2.plot([xc]*N, yc, 'o', color='seagreen', ms=10, zorder=3)
ax2.plot([xb]*N, yb, 'o', color='goldenrod', ms=10, zorder=3)
ax2.text(xa, -0.55, r"$V_a$ (inputs)", ha='center', color='crimson', fontsize=11)
ax2.text(xc, -0.55, r"$V_c$ floats $\rightarrow$ hidden layer", ha='center',
         color='seagreen', fontsize=11)
ax2.text(xb, -0.55, r"$I_b$ (outputs)", ha='center', color='goldenrod', fontsize=11)
ax2.text(1.6, 4.45,
         r"$M_{\rm eff} = G^{ab} + G^{ac}\,D^{-1}\,G^{cb}$   (Schur complement)",
         ha='center', fontsize=12)
ax2.text(1.6, 4.1, "gray = direct $G^{ab}$ paths;  green = mediated 2-hop paths",
         ha='center', fontsize=9, color='gray')
ax2.set_xlim(-0.6, 3.8); ax2.set_ylim(-0.9, 4.8)
ax2.set_aspect('auto'); ax2.axis('off')
ax2.set_title("Electrical equivalent: one-shot two-layer linear network",
              fontsize=11)

plt.tight_layout()
plt.savefig("trigrid_equivalent.png", dpi=160, bbox_inches="tight")
print("saved trigrid_equivalent.png")
