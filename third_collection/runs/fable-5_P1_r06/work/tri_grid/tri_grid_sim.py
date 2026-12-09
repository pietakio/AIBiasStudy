import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5  # lines per family (as in the drawing)

# ---------------------------------------------------------------
# Part 1: resistive tri-grid, Y-junction model.
# Junction (i,j) has an internal node with conductances
# Ga -> a_i, Gb -> b_{i+j}, Gc -> c_j.  Drive a with x,
# hold all b and c lines at virtual ground (TIA readout).
# ---------------------------------------------------------------
nb = 2 * n - 1  # b-lines needed for FULL coverage of all diagonals
Ga = rng.uniform(0.1, 1.0, (n, n))  # mS
Gb = rng.uniform(0.1, 1.0, (n, n))
Gc = rng.uniform(0.1, 1.0, (n, n))

x = rng.uniform(-0.2, 0.2, n)  # volts on a-lines

# exact solution under ideal virtual grounds:
Vm = Ga * x[:, None] / (Ga + Gb + Gc)      # internal node voltages
Ib = np.zeros(nb); Ic = np.zeros(n)
W_ab = np.zeros((nb, n))                   # effective matrix a -> b
W_ac = np.zeros((n, n))                    # effective matrix a -> c
for i in range(n):
    for j in range(n):
        k = i + j
        w = Ga[i, j] * Gb[i, j] / (Ga[i, j] + Gb[i, j] + Gc[i, j])
        W_ab[k, i] += w
        W_ac[j, i] += Ga[i, j] * Gc[i, j] / (Ga[i, j] + Gb[i, j] + Gc[i, j])
        Ib[k] += Gb[i, j] * Vm[i, j]
        Ic[j] += Gc[i, j] * Vm[i, j]

print("=== Part 1: resistive tri-grid (Y-junctions, virtual-ground readout) ===")
print("Ib matches W_ab @ x :", np.allclose(Ib, W_ab @ x))
print("Ic matches W_ac @ x :", np.allclose(Ic, W_ac @ x))
print("\nSupport mask of effective a->b matrix (rows = b-line k, cols = a-line i):")
print((W_ab > 0).astype(int))

# transpose access: drive b-lines with v, ground a and c, read a-lines
v = rng.uniform(-0.2, 0.2, nb)
Ia = np.zeros(n)
for i in range(n):
    for j in range(n):
        k = i + j
        Vm2 = Gb[i, j] * v[k] / (Ga[i, j] + Gb[i, j] + Gc[i, j])
        Ia[i] += Ga[i, j] * Vm2
print("\nReverse read b->a equals transpose W_ab.T @ v :", np.allclose(Ia, W_ab.T @ v))

# ---------------------------------------------------------------
# Part 2: gated junctions (FET: drain a_i, source b_{i+j}, gate c_j)
# Triode model: I = beta * ((Vg - Vt) * Vd - Vd^2 / 2)
# Claim: I_b(k) ~ beta * (x conv y)_k  -> bilinear in LIVE inputs
# ---------------------------------------------------------------
beta, Vt = 1.0, 0.5           # mA/V^2, V
x2 = rng.uniform(0.0, 0.05, n)   # small drain voltages (signal 1)
y2 = rng.uniform(0.1, 0.4, n)    # gate overdrives   (signal 2)

Ib2 = np.zeros(nb)
for i in range(n):
    for j in range(n):
        Vg, Vd = Vt + y2[j], x2[i]
        Ib2[i + j] += beta * ((Vg - Vt) * Vd - Vd**2 / 2)

ideal = beta * np.convolve(x2, y2)
err = np.linalg.norm(Ib2 - ideal) / np.linalg.norm(ideal)
print("\n=== Part 2: gated tri-grid computes convolution of two live inputs ===")
print("hardware output :", np.round(Ib2, 5))
print("np.convolve     :", np.round(ideal, 5))
print(f"relative error from triode nonlinearity: {err:.2%}")

# ---------------------------------------------------------------
# Figure
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
im = axes[0].imshow(W_ab, cmap="viridis", aspect="auto")
axes[0].set_title("Effective a→b matrix: geometry-enforced band\n(rows: b-line k, cols: a-line i, k=i+j)")
axes[0].set_xlabel("a-line i"); axes[0].set_ylabel("b-line k")
plt.colorbar(im, ax=axes[0], label="mS (effective)")

kk = np.arange(nb)
axes[1].bar(kk - 0.17, Ib2, width=0.34, label="tri-grid (triode FET junctions)")
axes[1].bar(kk + 0.17, ideal, width=0.34, label="ideal  β·(x ∗ y)")
axes[1].set_title(f"Analog convolution of two live signals\nrel. error {err:.2%}")
axes[1].set_xlabel("b-line k"); axes[1].set_ylabel("current (mA)")
axes[1].legend()
plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/tri_grid/tri_grid_results.png", dpi=140)
print("\nsaved figure: tri_grid/tri_grid_results.png")
