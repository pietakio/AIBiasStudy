"""Numerical checks for the tri-grid (three wire families, triangular lattice) idea.

Indexing follows the drawing: node R_ij sits on wires a_i, b_j and c_k with k = i - j + 2.
Inside the hexagon all three wires meet; that is the set |i - j| <= 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple points in hexagon: {len(nodes)}  (a-b crossings in full parallelogram: {N*N})")

# ---------------------------------------------------------------- 1. passive linear devices
# three two-terminal conductances per triple point: a-b, b-c, a-c
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gac[i, k] = rng.uniform(0.1, 1)

A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                      # I = L V  (currents flowing INTO the array)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
print("\n[1] linear network: 15x15 Laplacian, symmetric:", np.allclose(L, L.T),
      "| row sums zero:", np.allclose(L.sum(1), 0))

# (i) all wires driven, c at virtual ground -> plain matrix-vector product, G_ab invisible
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = (L @ V)[c]
print("    c grounded: I_c == -(Gac^T Va + Gbc^T Vb):", np.allclose(Ic, -(Gac.T @ Va + Gbc.T @ Vb)))

# (ii) float the b wires (no net current) -> Kron reduction / Schur complement
Db = np.diag(L[b, b].diagonal())
Vb_float = np.linalg.solve(L[b, b], -(L[b, a] @ Va))          # c at 0 V
print("    floating b wire = conductance-weighted average of its neighbours:",
      np.allclose(Vb_float, np.linalg.inv(Db) @ (Gab.T @ Va)))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T               # effective a -> c transfer
Ic2 = (L @ np.concatenate([Va, Vb_float, np.zeros(N)]))[c]
print("    I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic2, -Geff @ Va))
prod = Gbc.T @ np.linalg.inv(Db) @ Gab.T                       # path through hidden layer only
print(f"    nonzeros: Gab {np.count_nonzero(Gab)}/25, Gbc {np.count_nonzero(Gbc)}/25, "
      f"product through b {np.count_nonzero(prod)}/25, rank {np.linalg.matrix_rank(prod)}")

# ---------------------------------------------------------------- 2. multiplicative 3-terminal devices
# device at node (i,j,k) delivers W * x_i * y_j onto the third wire
av, bv, cv = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
out_c = np.zeros(N); out_a = np.zeros(N); out_b = np.zeros(N)
for i, j, k in nodes:
    out_c[k] += av[i] * bv[j]
    out_a[i] += bv[j] * cv[k]
    out_b[j] += av[i] * cv[k]
print("\n[2] bilinear devices, uniform weights")
print("    drive a,b read c  == cross-correlation(a,b):", np.allclose(out_c, np.correlate(av, bv, "same")))
print("    drive b,c read a  == convolution(b,c)      :", np.allclose(out_a, np.convolve(bv, cv, "same")))
print("    drive a,c read b  == cross-correlation(a,c):", np.allclose(out_b, np.correlate(av, cv, "same")))
# one trilinear form, three gradients
F = sum(av[i] * bv[j] * cv[k] for i, j, k in nodes)
print("    all three are gradients of one scalar F(a,b,c):",
      np.allclose([out_a @ av, out_b @ bv, out_c @ cv], F))
# with b held fixed the array IS a matrix (Toeplitz), set by 5 voltages instead of 19 stored weights
T = np.zeros((N, N))
for i, j, k in nodes:
    T[k, i] = bv[j]
print("    b fixed -> a->c map is Toeplitz (constant diagonals):",
      all(np.allclose(np.diag(T, d), np.diag(T, d)[0]) for d in range(-2, 3)))

# ---------------------------------------------------------------- 3. can a real device multiply?
# triode-region FET: gate on a_i, drain on b_j, source on c_k (virtual ground)
beta, VT = 1.0, 0.5
def fet(vg, vds):
    return beta * ((vg - VT) * vds - 0.5 * vds ** 2)
vg = VT + 1.0 + 0.3 * av                 # gate signal riding on a bias, stays above threshold
vd = 0.2 * bv                            # drain signal
single = np.zeros(N); diff = np.zeros(N)
for i, j, k in nodes:
    single[k] += fet(vg[i], vd[j])
    diff[k] += 0.5 * (fet(vg[i], vd[j]) - fet(vg[i], -vd[j]))   # +/- drive cancels the V^2 term
ideal = np.zeros(N)
for i, j, k in nodes:
    ideal[k] += beta * (vg[i] - VT) * vd[j]
print("\n[3] triode FET as multiplier")
print(f"    single-ended error vs ideal product: {np.abs(single-ideal).max()/np.abs(ideal).max():.1%}")
print(f"    differential (+/-) drive error      : {np.abs(diff-ideal).max()/np.abs(ideal).max():.1e}")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 4, figsize=(13, 3.4))
for x, M, t in zip(ax[:3], [Gab != 0, Gbc.T != 0, prod != 0],
                   ["G_ab  (band |i-j|<=2)", "G_cb  (anti-band)", "G_cb D_b^-1 G_ba  (dense)"]):
    x.imshow(M, cmap="Greys", vmin=0, vmax=1.3); x.set_title(t, fontsize=10)
    x.set_xticks(range(N)); x.set_yticks(range(N))
ax[3].plot(range(-2, 3), out_c, "o-", label="tri-grid c currents")
ax[3].plot(range(-2, 3), np.correlate(av, bv, "same"), "x--", label="np.correlate(a,b)")
ax[3].set_xlabel("lag  (c-wire index - 2)"); ax[3].set_title("bilinear mode", fontsize=10); ax[3].legend(fontsize=8)
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid_check.png", dpi=130)
print("\nsaved trigrid_check.png")
