"""
Tri-grid (triangular-lattice, three-line-family) memristive array analysis.

Geometry: three line families a, b, c with N lines each. Sites exist where
one line of each family is concurrent, which in a planar triangular lattice
imposes exactly one linear index constraint. We use the triangular region

        i + j + k = N - 1,   i, j, k >= 0

so each family has N lines and there are N(N+1)/2 sites.

We verify:
  (1) Delta junction, ideal virtual-ground readout:
        I_b[j] = sum_i G_ab[site(i,j)] * Va[i]   (triangular-support matrix)
        and simultaneously I_c = (another triangular map) of the same input;
        b-c devices carry zero current during an a-drive read.
  (2) Structured programming G_ab(site) = w[k]  ==> effective matrix is
        Hankel; the array natively computes a convolution of x with w.
  (3) Y junction (floating internal node): effective weight
        W[j,i] = g_a*g_b/(g_a+g_b+g_c)  -- the third memristor gates the
        a->b coupling multiplicatively.
  (4) Gated (three-terminal) junction: I_b = correlation/convolution of two
        LIVE inputs x (on a) and y (on c) -- a bilinear operation.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 8                                   # lines per family
sites = [(i, j, N - 1 - i - j) for i in range(N) for j in range(N - i)]
S = len(sites)
print(f"N = {N} lines/family, {S} sites, 3 families x {N} terminals")

# ---------------------------------------------------------------- Part 1: Delta
G_ab = {s: rng.uniform(0.1, 1.0) for s in sites}   # units: mS, say
G_bc = {s: rng.uniform(0.1, 1.0) for s in sites}
G_ac = {s: rng.uniform(0.1, 1.0) for s in sites}

x = rng.normal(size=N)                 # voltages on a-lines; b,c virtual ground

# Full nodal statement is trivial here because every device terminal is tied
# to a line held at a fixed potential (drive or virtual ground). Currents:
I_b = np.zeros(N); I_c = np.zeros(N); I_bc_total = 0.0
for (i, j, k) in sites:
    I_b[j] += G_ab[(i, j, k)] * (x[i] - 0.0)       # a->b device
    I_c[k] += G_ac[(i, j, k)] * (x[i] - 0.0)       # a->c device
    I_bc_total += abs(G_bc[(i, j, k)] * (0.0 - 0.0))  # b-c device: 0V across

# Effective matrices (triangular support)
A = np.zeros((N, N)); C = np.zeros((N, N))
for (i, j, k) in sites:
    A[j, i] = G_ab[(i, j, k)]
    C[k, i] = G_ac[(i, j, k)]
print("\n[1] Delta junction, virtual-ground read:")
print("    ||I_b - A x|| =", np.linalg.norm(I_b - A @ x))
print("    ||I_c - C x|| =", np.linalg.norm(I_c - C @ x))
print("    total |current| in b-c devices during a-read:", I_bc_total)
print("    -> one array, one input, TWO structured linear maps read out at once")

# Superposition: drive a AND b, read c  =>  I_c = C x + (B^T-ish) y
y = rng.normal(size=N)
I_c2 = np.zeros(N)
for (i, j, k) in sites:
    I_c2[k] += G_ac[(i, j, k)] * x[i] + G_bc[(i, j, k)] * y[j]
Bc = np.zeros((N, N))
for (i, j, k) in sites:
    Bc[k, j] = G_bc[(i, j, k)]
print("    drive a AND b, read c: ||I_c - (C x + B y)|| =",
      np.linalg.norm(I_c2 - (C @ x + Bc @ y)), " (affine combiner)")

# ------------------------------------------------- Part 2: convolution structure
w = rng.normal(size=N)                 # kernel, stored via dependence on k only
T = np.zeros((N, N))
for (i, j, k) in sites:
    T[j, i] = w[k]                     # G_ab depends only on the c-index
I_b_conv = T @ x
full_conv = np.convolve(x, w)          # length 2N-1
# prediction: I_b[j] = sum_i w[N-1-j-i] x[i] = (x*w)[N-1-j]
pred = full_conv[[N - 1 - j for j in range(N)]]
print("\n[2] Structured programming G_ab = w[k]:")
print("    effective matrix is Hankel (constant anti-diagonals):",
      all(np.isclose(T[j, i], T[j2, i2])
          for j in range(N) for i in range(N - j)
          for j2 in range(N) for i2 in range(N - j2) if i + j == i2 + j2))
print("    ||I_b - conv(x,w) taps|| =", np.linalg.norm(I_b_conv - pred))
print("    -> the index constraint i+j+k=const makes CONVOLUTION the native op")

# ---------------------------------------------------------------- Part 3: Y junction
ga = {s: rng.uniform(0.1, 1.0) for s in sites}
gb = {s: rng.uniform(0.1, 1.0) for s in sites}
gc = {s: rng.uniform(0.1, 1.0) for s in sites}
# Solve the actual network: unknowns = internal node voltages u_s.
# KCL at site s: ga(u-Va_i) + gb(u-0) + gc(u-0) = 0
I_bY = np.zeros(N)
for s in sites:
    i, j, k = s
    u = ga[s] * x[i] / (ga[s] + gb[s] + gc[s])     # exact nodal solution
    I_bY[j] += gb[s] * u
W_eff = np.zeros((N, N))
for s in sites:
    i, j, k = s
    W_eff[j, i] = ga[s] * gb[s] / (ga[s] + gb[s] + gc[s])
print("\n[3] Y junction (floating internal node):")
print("    ||I_b - W_eff x|| =", np.linalg.norm(I_bY - W_eff @ x),
      "  with W[j,i] = ga*gb/(ga+gb+gc)")
# gating demo: sweep gc at one site, watch that weight attenuate
s0 = sites[10]
gcs = np.linspace(0.01, 5, 100)
wgt = ga[s0] * gb[s0] / (ga[s0] + gb[s0] + gcs)
print(f"    third device gates the a->b weight: gc 0.01->5 changes W by "
      f"factor {wgt[0]/wgt[-1]:.2f} at site {s0}")

# ------------------------------------------------- Part 4: gated (bilinear) junction
# c-line gates the a->b channel: I_b[j] += gamma * y[k] * x[i]
gamma = 1.0
I_b_bil = np.zeros(N)
yc = rng.normal(size=N)
for (i, j, k) in sites:
    I_b_bil[j] += gamma * yc[k] * x[i]
pred_bil = np.convolve(x, yc)[[N - 1 - j for j in range(N)]]
print("\n[4] Gated three-terminal junction (bilinear):")
print("    ||I_b - conv(x,y) taps|| =", np.linalg.norm(I_b_bil - pred_bil))
print("    -> correlation of two LIVE inputs, no stored weights involved")

# ---------------------------------------------------------------- Figure
fig, axes = plt.subplots(1, 4, figsize=(17, 4.2))
mask = np.full((N, N), np.nan)
for (i, j, k) in sites:
    mask[j, i] = 1.0
im0 = axes[0].imshow(mask, cmap="Greens", vmin=0, vmax=1.4)
axes[0].set_title("Site support in (i, j)\n(one linear constraint i+j+k=N-1)")
Ad = np.where(np.isnan(mask), np.nan, A)
im1 = axes[1].imshow(Ad, cmap="viridis")
axes[1].set_title("Delta junction:\nfully programmable TRIANGULAR map")
Td = np.where(np.isnan(mask), np.nan, T)
im2 = axes[2].imshow(Td, cmap="coolwarm")
axes[2].set_title("G$_{ab}$ tied to c-index:\nHankel $\\Rightarrow$ native convolution")
axes[3].plot(wgt * 1e3 / 1e3, lw=2)
axes[3].set_xlabel("g$_c$ sweep index"); axes[3].set_ylabel("W$_{eff}$ (a$\\to$b)")
axes[3].set_title("Y junction: 3rd memristor\ngates the a$\\to$b weight")
for ax in axes[:3]:
    ax.set_xlabel("a-line i"); ax.set_ylabel("b-line j")
fig.suptitle("Tri-grid (triangular lattice) memristive array — computational structure", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_analysis.png", dpi=140, bbox_inches="tight")
print("\nFigure saved: trigrid_analysis.png")
