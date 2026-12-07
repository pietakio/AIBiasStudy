"""Figure: the tri-grid as drawn (three line families, 60 degrees) + role modes."""
import numpy as np
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6))

# ---- left panel: the geometry, echoing the highlighter colors ----
ax = axes[0]
n = 5
# b-lines: horizontal (yellow); a-lines: +60 deg (green); c-lines: -60 deg (pink)
s3 = np.sqrt(3)
L = 6.0
for j in range(n):          # b family, horizontal
    y = j * s3/2
    ax.plot([-1.2, L+1.2], [y, y], color="#e3c530", lw=3.2, zorder=1)
    ax.text(L+1.35, y, f"$b_{j}$", color="#8a7a10", va="center", fontsize=11)
for i in range(n):          # a family, slope +60deg
    x0 = i * 1.0
    t = np.array([-0.8, 4.2])
    ax.plot(x0 + t*0.5, t*s3/2, color="#55b84b", lw=3.2, zorder=2)
    ax.text(x0 + 4.5*0.5, 4.55*s3/2, f"$a_{i}$", color="#2e7328", ha="center", fontsize=11)
for k in range(n):          # c family, slope -60deg
    x0 = k * 1.0 + 2.0
    t = np.array([-0.8, 4.2])
    ax.plot(x0 + t*0.5, (4 - t)*s3/2 - 2*s3/2 + s3, color="#f2728c", lw=3.2, zorder=3)
    ax.text(x0 - 0.35*0.5, -0.65, f"$c_{k}$", color="#b03050", ha="center", fontsize=11)
# crossing dots
for i in range(n):
    for j in range(n):
        ax.plot(i + j*0.5, j*s3/2, "o", color="k", ms=3.5, zorder=5)
ax.set_title("Tri-grid: 3 line families, 3 conductance matrices\n"
             r"$A$ (a–b),  $B$ (b–c),  $C$ (c–a)   —   $3N^2$ memristors", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")

# ---- right panel: operating modes table ----
ax = axes[1]; ax.axis("off")
rows = [
    ("Mode", "roles (a, b, c)", "computes"),
    ("1  fused MAC", "drive, read@0V, drive", r"$I_b = A^{\top}V_a + B\,V_c$"),
    ("2  hidden layer", "drive, read@0V, float", r"$I_b = (A^{\top} + B\,D_c^{-1}C)\,V_a$"),
    ("2' chain product", r"drive, read@0V, float ($A\!\to\!0$)", r"$I_b = B\,D_c^{-1}C\,V_a$  (2-hop diffusion)"),
    ("3  weighted mean", "drive, read open, drive", r"$V_b = D_b^{-1}(A^{\top}V_a + B\,V_c)$"),
    ("4  cyclic rotation", "read@0V, float, drive", r"$I_a = (C^{\top} + A\,D_b^{-1}B)\,V_c$"),
]
y = 0.92
for r, (m, roles, eq) in enumerate(rows):
    w = "bold" if r == 0 else "normal"
    ax.text(0.00, y, m, fontsize=10.5, weight=w, transform=ax.transAxes)
    ax.text(0.30, y, roles, fontsize=10.5, weight=w, transform=ax.transAxes)
    ax.text(0.66, y, eq, fontsize=11 if r else 10.5, weight=w, transform=ax.transAxes)
    if r == 0:
        ax.plot([0, 1], [y-0.035, y-0.035], color="k", lw=0.8, transform=ax.transAxes)
    y -= 0.145
ax.text(0.0, 0.06, "All verified to machine precision against exact nodal analysis.",
        fontsize=9.5, style="italic", transform=ax.transAxes)
ax.set_title("Role-symmetric operating modes (same hardware)", fontsize=11)

plt.tight_layout()
plt.savefig("trigrid_modes.png", dpi=160, bbox_inches="tight")
print("saved trigrid_modes.png")
