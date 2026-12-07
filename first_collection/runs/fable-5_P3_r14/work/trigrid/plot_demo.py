import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = np.load("trigrid_demo.npy", allow_pickle=True).item()

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.axhline(0, color="gray", lw=0.8, ls=":", label="prior (c-layer, weak G)")
ax.plot(d["x_query"], d["f_true"], "k--", lw=1.2, alpha=0.6, label="true function")
ax.scatter(d["x_data"], d["y_data"], s=45, c="#e4572e", zorder=3,
           label="noisy samples (driven on a-lines)")
ax.plot(d["x_query"], d["Vb"], c="#2e86ab", lw=2.5,
        label="floating b-line voltages (analog output)")
ax.axvspan(-4, -2, color="gold", alpha=0.12)
ax.axvspan(2, 4, color="gold", alpha=0.12)
ax.text(2.95, 0.55, "no data:\nfalls back\nto prior", ha="center", fontsize=9)
ax.set_xlabel("query position (encoded in programmed kernel G_ab)")
ax.set_ylabel("voltage")
ax.set_title("Tri-grid Mode C: passive analog kernel regression with prior fallback\n"
             "(one Kirchhoff relaxation = weighted average ÷ normalization, no ADC loop)")
ax.legend(loc="lower left", fontsize=8.5)
fig.tight_layout()
fig.savefig("trigrid_modeC_demo.png", dpi=150)
print("saved trigrid_modeC_demo.png")
