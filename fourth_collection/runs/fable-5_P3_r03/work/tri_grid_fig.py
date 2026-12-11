import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
pos = lambda i,j: (i + 0.5*j, j*np.sqrt(3)/2)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2), width_ratios=[1.05, 1])

# --- left: geometry with Richard's highlighter colors ---
pink, gold, green = "#f4728c", "#e8c832", "#7ec850"
for i in range(n):   # a-lines (pink): i const
    (x0,y0),(x1,y1) = pos(i,-0.45), pos(i,n-1+0.45)
    ax1.plot([x0,x1],[y0,y1], color=pink, lw=5, alpha=0.85, zorder=1)
for j in range(n):   # b-lines (gold): horizontal
    (x0,y0),(x1,y1) = pos(-0.45,j), pos(n-1+0.45,j)
    ax1.plot([x0,x1],[y0,y1], color=gold, lw=5, alpha=0.9, zorder=1)
for s in range(2*n-1):  # c-lines (green): i+j = s
    i0, i1 = max(0, s-(n-1)), min(n-1, s)
    (x0,y0) = pos(i0-0.3, s-i0+0.3); (x1,y1) = pos(i1+0.3, s-i1-0.3)
    ax1.plot([x0,x1],[y0,y1], color=green, lw=3.5, alpha=0.85, zorder=1)
for i in range(n):
    for j in range(n):
        x,y = pos(i,j); ax1.plot(x, y, 'ko', ms=7, zorder=3)
ax1.annotate("a-lines (inputs $x_i$)", pos(0.1,4.8), color=pink, fontsize=11, weight="bold")
ax1.annotate("b-lines (kernel select / 2nd input)", pos(4.0,2.0), color="#b89a10", fontsize=11, weight="bold", rotation=0)
ax1.annotate("c-lines: $i+j+k=$ const\n(convolution outputs)", pos(3.4,-0.2), color="#3f8a1f", fontsize=11, weight="bold")
ax1.set_title("Tri-grid: 3 wire families, concurrency law $i+j+k=\\mathrm{const}$")
ax1.set_aspect("equal"); ax1.axis("off")

# --- right: convolution readout vs ideal ---
rng = np.random.default_rng(7)
Va = rng.uniform(-1,1,n); h = np.array([0.1,0.5,1.0,0.5,0.1])
Ic = np.zeros(2*n-1)
for i in range(n):
    for j in range(n): Ic[i+j] += h[j]*Va[i]
ideal = np.convolve(h, Va); s = np.arange(2*n-1)
ax2.bar(s-0.18, Ic, 0.36, color=green, label="tri-grid c-port currents (Kirchhoff)")
ax2.bar(s+0.18, ideal, 0.36, color="0.25", label="np.convolve(h, x)")
ax2.set_xlabel("c-line index $s$"); ax2.set_ylabel("output")
ax2.set_title("One-shot full convolution: $2n\\!-\\!1$ c-lines = conv length")
ax2.legend(frameon=False); ax2.axhline(0, color='k', lw=0.6)
fig.tight_layout(); fig.savefig("tri_grid_demo.png", dpi=150)
print("saved tri_grid_demo.png")
