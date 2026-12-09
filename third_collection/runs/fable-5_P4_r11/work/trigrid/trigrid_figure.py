import numpy as np
import matplotlib.pyplot as plt

N = 5
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

# ---- Left: the tri-grid geometry, drawn like Rachel's sketch ----
# a-lines: vertical index i (pink), b-lines: horizontal index j (gold),
# c-lines: diagonals k = i+j (green). Junctions at integer (i,j).
pink, gold, green = "#f4697e", "#e8c832", "#7ec850"

for i in range(N):
    ax1.plot([i, i], [-0.6, N - 0.4], color=pink, lw=5, alpha=0.55, zorder=1)
    ax1.text(i, N - 0.15, f"$V_{{a{i}}}$", ha="center", color="#b3344b", fontsize=11)
for j in range(N):
    ax1.plot([-0.6, N - 0.4], [j, j], color=gold, lw=5, alpha=0.6, zorder=1)
    ax1.text(N - 0.1, j, f"$I_{{b{j}}}$", va="center", color="#8a7414", fontsize=11)
for k in range(2 * N - 1):
    # diagonal i + j = k  (drawn through junction grid)
    pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    d = 0.45
    ax1.plot([x0 - d, x1 + d], [y0 + d, y1 - d], color=green,
             lw=5 if k == 4 else 2.5, alpha=0.9 if k == 4 else 0.35, zorder=2)
    ax1.annotate(f"$c_{{{k}}}$", (x1 + d, y1 - d), textcoords="offset points",
                 xytext=(6, -10), color="#3d7a1e", fontsize=10)

for i in range(N):
    for j in range(N):
        hot = (i + j == 4)
        ax1.plot(i, j, "o", ms=11 if hot else 7,
                 color="#222" if hot else "#777", zorder=3)
ax1.set_title("Tri-grid incidence: $a_i, b_j, c_k$ concurrent  $\\Leftrightarrow$  $k=i+j$\n"
              "(bold green line $c_4$ collects ALL junctions with $i+j=4$)",
              fontsize=11)
ax1.set_xlim(-1.3, N + 0.9); ax1.set_ylim(-1.3, N + 0.4)
ax1.set_aspect("equal"); ax1.axis("off")

# ---- Right: gated tri-grid output vs np.convolve ----
rng = np.random.default_rng(7)
x = rng.normal(size=N); h = rng.normal(size=N)
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic[i + j] += x[i] * h[j]
k = np.arange(2 * N - 1)
ax2.bar(k - 0.17, np.convolve(x, h), width=0.34, color="#999",
        label="np.convolve(x, h)")
ax2.bar(k + 0.17, Ic, width=0.34, color=green,
        label="tri-grid currents $I_{c_k}$")
ax2.set_xlabel("output line $k$"); ax2.set_ylabel("current (a.u.)")
ax2.set_title("Gated tri-grid = one-shot analog convolution\n"
              "of two LIVE input vectors (no programming step)", fontsize=11)
ax2.legend(); ax2.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid.png", dpi=150)
print("saved trigrid.png")
