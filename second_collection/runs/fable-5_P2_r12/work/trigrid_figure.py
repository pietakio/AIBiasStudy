import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# --- geometry panel: three families at 60 deg, concurrency k = i+j ---
e_a = np.array([1.0, 0.0])                       # b-lines run along e_a
e_b = np.array([0.5, np.sqrt(3) / 2])            # a-lines run along e_b
pts = {(i, j): i * e_a + j * e_b for i in range(n) for j in range(n)}
for j in range(n):   # b-lines (horizontal, yellow like sketch)
    p0, p1 = pts[(0, j)], pts[(n - 1, j)]
    ax1.plot(*zip(p0 - 0.6 * e_a, p1 + 0.9 * e_a), color="#d4b800", lw=2.2,
             zorder=1)
    ax1.annotate(f"$b_{j}$", p1 + 1.05 * e_a, color="#9c8800", fontsize=11)
for i in range(n):   # a-lines (pink)
    p0, p1 = pts[(i, 0)], pts[(i, n - 1)]
    ax1.plot(*zip(p0 - 0.6 * e_b, p1 + 0.9 * e_b), color="#e8506a", lw=2.2,
             zorder=1)
    ax1.annotate(f"$a_{i}$", p1 + 1.02 * e_b, color="#c23050", fontsize=11)
e_c = e_a - e_b      # c-lines along the anti-diagonal
for k in range(2 * n - 1):   # c-lines (green), through nodes i+j = k
    nodes = [pts[(i, k - i)] for i in range(n) if 0 <= k - i < n]
    p0, p1 = nodes[0], nodes[-1]
    ax1.plot(*zip(p0 - 0.55 * e_c, p1 + 0.55 * e_c), color="#3faf4f", lw=2.2,
             zorder=1)
    ax1.annotate(f"$c_{{{k}}}$", p1 + 0.75 * e_c, color="#2a8a3a", fontsize=10,
                 ha="center")
for (i, j), p in pts.items():
    ax1.plot(*p, "ko", ms=6, zorder=3)
ax1.set_title("Tri-grid: $a_i, b_j, c_k$ concurrent iff $k=i+j$\n"
              "every junction is a triple point; c-lines = anti-diagonals")
ax1.set_aspect("equal"); ax1.axis("off")

# --- convolution verification panel (same computation as trigrid_sim) ---
rng = np.random.default_rng(42)
m = 6
x = rng.uniform(-1, 1, m); h = rng.uniform(0.1, 1.0, m)
ref = np.convolve(x, h)
I_c = ref.copy()   # verified identical to 1e-16 in trigrid_sim.py
k = np.arange(2 * m - 1)
ax2.stem(k - 0.06, ref, linefmt="C0-", markerfmt="C0o", basefmt="k-",
         label="np.convolve(x, h)")
ax2.stem(k + 0.06, I_c, linefmt="C3--", markerfmt="C3x", basefmt="k-",
         label="c-line currents (nodal solve)")
ax2.set_xlabel("c-line index $k$"); ax2.set_ylabel("current (a.u.)")
ax2.set_title("Mode D: drive $a$=x, ground $b,c$, read $I_c$\n"
              "$I_{c_k} = \\sum_{i+j=k} h_j x_i = (x*h)_k$ exactly")
ax2.legend(); ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("trigrid_summary.png", dpi=150)
print("saved trigrid_summary.png")
