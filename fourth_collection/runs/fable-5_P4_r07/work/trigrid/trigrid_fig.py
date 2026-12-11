import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.5))

# ---- Left: the tri-grid, Richard's highlighter palette ----
n = 5
e1 = np.array([1.0, 0.0])                 # b-lines direction (yellow, horizontal)
e2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])   # a-lines (pink)
e3 = np.array([np.cos(2*np.pi/3), np.sin(2*np.pi/3)])# c-lines (green)
pink, yellow, green = "#ff6b81", "#e6c229", "#4caf50"
for i in range(n):
    p = i*e2; ax1.plot(*zip(p-1.1*e1, p+(n+0.1)*e1), color=yellow, lw=5, alpha=.55, zorder=1)
    p = i*e1; ax1.plot(*zip(p-1.1*e2, p+(n+0.1)*e2), color=pink,   lw=5, alpha=.55, zorder=1)
    p = i*e1 + (n-1)*e2
    ax1.plot(*zip(p+1.1*e3, p-(n+0.1)*e3), color=green, lw=5, alpha=.55, zorder=1)
for i in range(n):
    for j in range(n):
        q = i*e1 + j*e2
        ax1.plot(*q, "ko", ms=5, zorder=3)
ax1.text(-1.9, n*e2[1]/2, "$V_a$ (drive)", color=pink, fontsize=13, rotation=60, ha="center")
ax1.text(n+1.4, n*e2[1]/2, "$I_b$ (read, virtual gnd)", color="#b8860b", fontsize=12, rotation=0, va="center")
ax1.text(n/2+1.2, -0.9, "$U_c$ (floating hidden layer)", color=green, fontsize=12, ha="center")
ax1.set_title("Tri-grid: three wire families, 60°")
ax1.set_aspect("equal"); ax1.axis("off")

# ---- Right: verification over many random inputs ----
rng = np.random.default_rng(3)
na, nc, nb = 5, 5, 5
G1 = rng.uniform(.1, 1, (na, nc)); G1 /= G1.sum(0)
G2 = rng.uniform(.1, 1, (nc, nb)); G2 /= G2.sum(1, keepdims=True)
Dinv = np.linalg.inv(np.diag(G1.sum(0) + G2.sum(1)))
xs, ys = [], []
for _ in range(200):
    Va = rng.uniform(-1, 1, na)
    xs.extend(0.5*(G1@G2).T @ Va)        # ideal two-matrix product
    ys.extend(G2.T @ Dinv @ G1.T @ Va)   # what the passive circuit outputs
ax2.scatter(xs, ys, s=12, alpha=.5, color="#7b4fb0")
lims = [min(xs), max(xs)]
ax2.plot(lims, lims, "k--", lw=1)
ax2.set_xlabel(r"ideal $\frac{1}{2}(G^{(1)}G^{(2)})^T V_a$")
ax2.set_ylabel("analog circuit output $I_b$")
ax2.set_title("Passive circuit = two-layer matrix product\n(200 random inputs, 1000 points)")
plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid/trigrid.png", dpi=130)
print("saved")
