"""
Tri-grid (triangular-lattice) memristor array: nodal analysis.

Geometry (from sketch): a-lines (index i), b-lines (index j), c-lines (index k).
Each lattice site (i, j) is a triple intersection; the c-line through it is
k = i - j + (n-1)  (moving up-right along a c-line increments both i and j).
So there are n^2 sites, not n^3: the third index is fixed by the other two.

Site model (Y / star): three memristors from a floating internal node to
a_i, b_j, c_k.  (Star <-> delta are equivalent for passive conductances.)
Drive: a-lines with voltages; b- and/or c-lines clamped (virtual ground TIAs).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
nc = 2 * n - 1
sites = [(i, j, i - j + n - 1) for i in range(n) for j in range(n)]

Ga = rng.uniform(0.2, 1.0, (n, n))   # site conductance to a-line
Gb = rng.uniform(0.2, 1.0, (n, n))   # to b-line
Gc = rng.uniform(0.2, 1.0, (n, n))   # to c-line


def solve(Va, Vb, Vc):
    """All lines voltage-clamped; return currents INTO the b and c clamps
    and OUT of the a sources.  Internal node voltage by KCL at each site."""
    Ia = np.zeros(n); Ib = np.zeros(n); Ic = np.zeros(nc)
    for i, j, k in sites:
        ga, gb, gc = Ga[i, j], Gb[i, j], Gc[i, j]
        vn = (ga * Va[i] + gb * Vb[j] + gc * Vc[k]) / (ga + gb + gc)
        Ia[i] += ga * (Va[i] - vn)
        Ib[j] += gb * (vn - Vb[j])
        Ic[k] += gc * (vn - Vc[k])
    return Ia, Ib, Ic


# ---------- 1. Inputs on a only (as sketched): two simultaneous MVMs ----------
Wb = np.zeros((n, n)); Wc = np.zeros((nc, n))
for col in range(n):
    e = np.zeros(n); e[col] = 1.0
    _, Ib, Ic = solve(e, np.zeros(n), np.zeros(nc))
    Wb[:, col] = Ib; Wc[:, col] = Ic

x = rng.normal(size=n)
_, Ib, Ic = solve(x, np.zeros(n), np.zeros(nc))
print("1) linearity: |Ib - Wb x| =", np.abs(Ib - Wb @ x).max(),
      " |Ic - Wc x| =", np.abs(Ic - Wc @ x).max())
print("   Wc nonzeros:", np.count_nonzero(np.abs(Wc) > 1e-12), "of", Wc.size,
      "(sheared band: c-output k sees a-input i only if 0 <= i-k+n-1 < n)")

# Effective delta conductances: G_ab = ga*gb/sum etc.
S = Ga + Gb + Gc
Gab, Gac = Ga * Gb / S, Ga * Gc / S
Wc_pred = np.zeros((nc, n))
for i, j, k in sites:
    Wc_pred[k, i] += Gac[i, j]
print("   star->delta check |Wc - Wc_pred| =", np.abs(Wc - Wc_pred).max())
print("   => I_b[j] = sum_i Gab[i,j] x_i  (column sums of M = Gab*x)")
print("      I_c[k] = sum_{i-j=k} Gac[i,j] x_i (DIAGONAL sums of M' = Gac*x)")

# ---------- 2. Two input vectors (a and b), read c: superposition only -------
y = rng.normal(size=n)
Z_b, Z_c = np.zeros(n), np.zeros(nc)
_, _, Ic_xy = solve(x, y, Z_c)
_, _, Ic_x0 = solve(x, Z_b, Z_c)
_, _, Ic_0y = solve(np.zeros(n), y, Z_c)
print("\n2) drive a=x and b=y, read c. Cross term |I(x,y)-I(x,0)-I(0,y)| =",
      np.abs(Ic_xy - Ic_x0 - Ic_0y).max())
print("   => passive tri-grid gives I_c = A x + B y, never a product x_i*y_j.")

# ---------- 3. Hypothetical multiplicative node (gated device) --------------
# e.g. memtransistor: source on a_i, gate on b_j, drain on c_k,
# small-signal I ~ g_ij * x_i * y_j  (idealised, linear-in-gate regime)
def multiplicative(x, y, g):
    Ic = np.zeros(nc)
    for i, j, k in sites:
        Ic[k] += g[i, j] * x[i] * y[j]
    return Ic

Ic_mult = multiplicative(x, y, np.ones((n, n)))
print("\n3) multiplicative nodes, uniform g:  I_c == correlate(x, y)? ",
      np.allclose(Ic_mult, np.correlate(x, y, mode="full")))
Ic_conv = multiplicative(x, y[::-1], np.ones((n, n)))
print("   with b-input order reversed:       I_c == convolve(x, y)?  ",
      np.allclose(Ic_conv, np.convolve(x, y)))
print("   with programmable g_ij: I_c[k] = sum_{i-j=k} g_ij x_i y_j "
      "(a weighted, sheared bilinear form; tensor T_ijk = g_ij * delta(k, i-j))")

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
# lattice
for i, j, k in sites:
    X, Y = i - 0.5 * j, j * np.sqrt(3) / 2   # matches sketch: R01 above-left of R00
    ax[0].plot(X, Y, "ko", ms=4)
    ax[0].annotate(f"{i}{j}", (X, Y), fontsize=7, xytext=(3, 3),
                   textcoords="offset points")
ax[0].set_title("Sites (i,j); c-line k = i - j + n-1\n(n² sites, third index not free)")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[1].imshow(np.abs(Wc) > 1e-12, cmap="Greys")
ax[1].set_title("Support of W_c (a-inputs → c-outputs)\nsheared band, n² of n(2n-1)")
ax[1].set_xlabel("a-line i"); ax[1].set_ylabel("c-line k")
ax[2].stem(np.arange(nc) - (n - 1), Ic_mult)
ax[2].set_title("Multiplicative nodes: c-currents = x ⋆ y\n(cross-correlation, one read)")
ax[2].set_xlabel("lag k")
plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid_analysis.png", dpi=130)
print("\nfigure saved: trigrid_analysis.png")
