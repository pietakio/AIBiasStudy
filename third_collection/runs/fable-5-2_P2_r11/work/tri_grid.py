"""Tri-grid (three wire families at 60 deg) -- geometry and circuit checks.

1. Geometry: count triple and double crossings for N straight wires per family.
2. Linear two-terminal junctions: nodal analysis vs. block / Kron-reduction formulas.
3. Linear star junction (one internal node, three devices) == delta junction.
4. Multiplicative three-terminal junctions: output currents == weighted correlation.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5
S = 3 * (N - 1) // 2          # centred arrangement: a_i, b_j, c_k meet iff i+j+k == S


# ---------------------------------------------------------------- 1. geometry
def geometry(N, S):
    # family f: all points r with r . n_f = offset; normals 120 deg apart, so n_a+n_b+n_c = 0
    ang = np.deg2rad([90, 210, 330])
    n = np.stack([np.cos(ang), np.sin(ang)], axis=1)
    off = [np.arange(N) - S / 3.0] * 3          # offsets sum to zero exactly when i+j+k == S

    def cross(f, i, g, j):
        return np.linalg.solve(np.array([n[f], n[g]]), np.array([off[f][i], off[g][j]]))

    triple, double = [], {"ab": [], "bc": [], "ac": []}
    for i, j in itertools.product(range(N), repeat=2):
        p = cross(0, i, 1, j)
        k = [k for k in range(N) if abs(p @ n[2] - off[2][k]) < 1e-9]
        (triple.append((i, j, k[0], p)) if k else double["ab"].append((i, j, p)))
    for j, k in itertools.product(range(N), repeat=2):
        p = cross(1, j, 2, k)
        if not any(abs(p @ n[0] - off[0][i]) < 1e-9 for i in range(N)):
            double["bc"].append((j, k, p))
    for i, k in itertools.product(range(N), repeat=2):
        p = cross(0, i, 2, k)
        if not any(abs(p @ n[1] - off[1][j]) < 1e-9 for j in range(N)):
            double["ac"].append((i, k, p))
    return triple, double, n, off


triple, double, nrm, off = geometry(N, S)
assert all(i + j + k == S for i, j, k, _ in triple)
print(f"N={N}: triple points = {len(triple)}, "
      f"double points = { {k: len(v) for k, v in double.items()} }")
for M in (3, 5, 7, 9, 21):
    t, d, *_ = geometry(M, 3 * (M - 1) // 2)
    print(f"  N={M:2d}: triple={len(t):4d}  (N^2={M*M}, ratio {len(t)/M**2:.3f})"
          f"  double per pair={len(d['ab'])}")

# two distinct triple points share at most one wire
share = max(sum(x == y for x, y in zip(p[:3], q[:3]))
            for p, q in itertools.combinations(triple, 2))
print("max wires shared by two distinct triple junctions:", share)


# ------------------------------------------- 2. linear two-terminal junctions
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))   # siemens
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])      # weighted adjacency
L = np.diag(W.sum(1)) - W                                              # nodal conductance matrix
Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)

# (i) a, b driven; c held at virtual ground -> current flowing into the c-line amplifiers
I = L @ np.concatenate([Va, Vb, np.zeros(N)])
Ic = -I[2 * N:]
print("\nall driven :  I_c == Gac^T Va + Gbc^T Vb ?",
      np.allclose(Ic, Gac.T @ Va + Gbc.T @ Vb))

# (ii) a driven, c at virtual ground, b floating (zero net current) -> Kron reduction
keep = np.r_[0:N, 2 * N:3 * N]
flt = np.r_[N:2 * N]
Lred = L[np.ix_(keep, keep)] - L[np.ix_(keep, flt)] @ np.linalg.solve(
    L[np.ix_(flt, flt)], L[np.ix_(flt, keep)])
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("b floating :  G_eff(a->c) == Gac + Gab Db^-1 Gbc ?", np.allclose(-Lred[:N, N:], Geff))
Vb_float = np.linalg.solve(Db, Gab.T @ Va)
print("             floating V_b is a convex combination of inputs, row sums of weights:",
      np.round((np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])).sum(1), 6)[:3], "...")


# ------------------------------------------------- 3. star junction == delta
ga, gb, gc = rng.uniform(1e-6, 1e-4, 3)
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc],
               [-ga, -gb, -gc, ga + gb + gc]])
Lst = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
s = ga + gb + gc
Ld = np.array([[0, ga * gb / s, ga * gc / s], [ga * gb / s, 0, gb * gc / s],
               [ga * gc / s, gb * gc / s, 0]])
print("\nstar junction port matrix == delta with g_x g_y / (g_a+g_b+g_c) ?",
      np.allclose(Lst, np.diag(Ld.sum(1)) - Ld))


# ------------------------------- 4. multiplicative three-terminal junctions
# junction (i,j,k): current into c_k = beta_ij * x_i * y_j  (e.g. gate on a, drain on b,
# source on c at virtual ground, triode region, x = gate overdrive, y = small V_ds)
x, y = rng.normal(size=N), rng.normal(size=N)
beta = rng.uniform(0.5, 1.5, (N, N))

Ik = np.zeros(N)
for i, j, k, _ in triple:
    Ik[k] += beta[i, j] * x[i] * y[j]
full = np.convolve(x, y)                       # length 2N-1, index m = i+j
print("\nuniform weights: c-line currents == central N taps of conv(x,y) ?",
      np.allclose([sum(x[i] * y[j] for i, j, k, _ in triple if k == kk) for kk in range(N)],
                  [full[S - kk] for kk in range(N)]))
print("taps of conv(x,y) captured with N c-lines:", N, "of", 2 * N - 1,
      "-> need 2N-1 c-lines for the full product")
T = np.zeros((N, N, N))
for i, j, k, _ in triple:
    T[i, j, k] = beta[i, j]
print("weighted case == contraction T_ijk x_i y_j with T_ijk = beta_ij * delta(i+j+k,S) ?",
      np.allclose(Ik, np.einsum("ijk,i,j->k", T, x, y)))
print("nonzeros in T:", int((T != 0).sum()), "of", N ** 3)


# -------------------------------------------------------------------- figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7.5, 7))
cols = ["tab:red", "goldenrod", "tab:green"]
for f, name in enumerate("abc"):
    d = np.array([-nrm[f][1], nrm[f][0]])
    for i in range(N):
        p0 = nrm[f] * off[f][i]
        ax.plot(*np.stack([p0 - 4.2 * d, p0 + 4.2 * d]).T, color=cols[f], lw=1.6, zorder=1)
        ax.text(*(p0 + 4.45 * d), f"{name}{i}", color=cols[f], ha="center", va="center", fontsize=9)
for i, j, k, p in triple:
    ax.plot(*p, "ko", ms=6, zorder=3)
    ax.text(p[0] + 0.08, p[1] + 0.1, f"{i}{j}{k}", fontsize=7)
for key, pts in double.items():
    for *_, p in pts:
        ax.plot(*p, "o", mfc="white", mec="k", ms=6, zorder=3)
ax.set_title(f"N={N}: {len(triple)} triple junctions (filled, labelled i j k, i+j+k={S}); "
             f"{sum(map(len, double.values()))} pairwise-only crossings (open)", fontsize=9)
ax.set_aspect("equal"); ax.axis("off")
fig.savefig("tri_grid_geometry.png", dpi=160, bbox_inches="tight")
print("\nsaved tri_grid_geometry.png")
