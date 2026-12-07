"""Figures: (1) tri-grid architecture diagram, (2) simulation results."""
import numpy as np
import matplotlib.pyplot as plt

PINK, GOLD, GREEN = "#e8657c", "#d4a017", "#5aa02c"

# ---------- Figure 1: architecture ----------
Ni, Nj = 5, 5
e1 = np.array([1.0, 0.0])                       # b-direction (horizontal)
e2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # a-direction

fig, ax = plt.subplots(figsize=(9, 7))
ext = 0.9
# a-lines (pink): constant i, run along e2
for i in range(Ni):
    p0 = i*e1 - ext*e2; p1 = i*e1 + (Nj-1+ext)*e2
    ax.plot(*zip(p0, p1), color=PINK, lw=3, alpha=0.75, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", p1 + 0.22*e2, ha="center", color=PINK,
                fontsize=12, fontweight="bold")
# b-lines (gold): constant j, run along e1
for j in range(Nj):
    p0 = j*e2 - ext*e1; p1 = j*e2 + (Ni-1+ext)*e1
    ax.plot(*zip(p0, p1), color=GOLD, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$b_{{{j}}}$", p1 + np.array([0.25, 0]), va="center",
                color=GOLD, fontsize=12, fontweight="bold")
# c-lines (green): constant k=i+j, run along e2-e1
d = e2 - e1
for k in range(Ni + Nj - 1):
    # param points on line: node set {(i, k-i)}; extend beyond
    i0 = max(0, k - (Nj - 1)); i1 = min(Ni - 1, k)
    p0 = i0*e1 + (k - i0)*e2 - ext*d
    p1 = i1*e1 + (k - i1)*e2 + ext*d
    ax.plot(*zip(p0, p1), color=GREEN, lw=3, alpha=0.75, zorder=1)
    ax.annotate(f"$I_{{c{k}}}$", p0 - 0.3*d, ha="center", color=GREEN,
                fontsize=11, fontweight="bold")
# nodes
for i in range(Ni):
    for j in range(Nj):
        p = i*e1 + j*e2
        ax.plot(*p, "o", color="k", ms=9, zorder=3)
ax.annotate("node $(i,j)$: wires $a_i$, $b_j$, $c_{i+j}$ all meet here",
            xy=(2*e1 + 2*e2), xytext=(6.2, 1.1), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=1.2))
ax.set_title("Tri-grid memristor array — three wire families, concurrent on  $i+j=k$\n"
             r"native operation:  $I_{c_k} = \sum_{i+j=k} G_{ij}\, V_{a_i}$  (convolution)",
             fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_architecture.png", dpi=160)
plt.close(fig)

# ---------- Figure 2: results ----------
D = np.load("demo_data.npy", allow_pickle=True).item()
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))

ax = axes[0]
K = len(D["I_c"]); xk = np.arange(K)
ax.bar(xk - 0.18, D["ref"], 0.36, label="np.convolve(u, h)", color="0.6")
ax.bar(xk + 0.18, D["I_c"], 0.36, label="tri-grid currents $I_{c_k}$",
       color=GREEN)
ax.set_title("Demo 1 — convolution is the native op")
ax.set_xlabel("output line $k$"); ax.set_ylabel("current (norm.)")
ax.legend(fontsize=9)

ax = axes[1]
ax.plot(D["gbs"], D["coupling"], "o-", color=PINK, lw=2)
ax.set_title("Demo 2 — star node: divisive gating\n"
             r"$g_{\rm eff}=\dfrac{g_a g_c}{g_a+g_b+g_c}$")
ax.set_xlabel("$g_b$ on the third wire (mS)")
ax.set_ylabel(r"effective $a\!\to\!c$ coupling (mS)")

ax = axes[2]
M = len(D["h_eff_open"]); xj = np.arange(M)
ax.bar(xj - 0.18, D["h_eff_open"], 0.36, label="gates open", color=GOLD)
ax.bar(xj + 0.18, D["h_eff_mask"], 0.36, label="taps 1,3 gated", color="0.3")
ax.set_title("Demo 3 — analog kernel masking\nvia per-diagonal $g_b$ (O(1) per tap)")
ax.set_xlabel("kernel tap $j$"); ax.set_ylabel("effective tap weight (mS)")
ax.legend(fontsize=9)

fig.tight_layout(); fig.savefig("trigrid_results.png", dpi=160)
plt.close(fig)
print("saved trigrid_architecture.png, trigrid_results.png")
