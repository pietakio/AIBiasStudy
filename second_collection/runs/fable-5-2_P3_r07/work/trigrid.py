"""Tri-grid memristor array: geometry + circuit sanity checks.

Three families of parallel wires (A, B, C) at 60 degrees to each other.
Checks:
  1. Geometry: how many pairwise crossings / triple points, in the two possible
     alignments (triangular = triple points, kagome = pairwise crossings only).
  2. Circuit: floating one layer gives a Schur complement (matrix + normalised
     matrix product) in a single settle. Verified by a full nodal solve.
  3. Index structure: at a triple point the three wire indices obey i + j = k,
     so a gated (three-terminal, multiplicative) device there yields convolution.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- geometry
ANGLES = {"A": 90.0, "B": 210.0, "C": 330.0}          # wire normals; they sum to zero
NORMAL = {f: np.array([np.cos(np.radians(t)), np.sin(np.radians(t))]) for f, t in ANGLES.items()}
COLOR = {"A": "#d1495b", "B": "#2e86ab", "C": "#3c9d5d"}


def offsets(n, shift=0.0):
    """Signed distances of the n wires in a family from the origin."""
    return np.arange(n) - (n - 1) / 2 + shift


def crossing(f, sf, g, sg):
    """Point where wire (family f, offset sf) meets wire (family g, offset sg)."""
    return np.linalg.solve(np.array([NORMAL[f], NORMAL[g]]), np.array([sf, sg]))


def build(n, c_shift):
    off = {"A": offsets(n), "B": offsets(n), "C": offsets(n, c_shift)}
    pts = {}
    for f, g in [("A", "B"), ("B", "C"), ("A", "C")]:
        pts[f + g] = {(i, j): crossing(f, off[f][i], g, off[g][j])
                      for i in range(n) for j in range(n)}
    return off, pts


def triple_points(off, pts, tol=1e-9):
    """A-B crossings that a C wire also passes through -> {(i, j): k}."""
    out = {}
    for (i, j), p in pts["AB"].items():
        d = np.abs(off["C"] - NORMAL["C"] @ p)
        if d.min() < tol:
            out[(i, j)] = int(d.argmin())
    return out


# ---------------------------------------------------------------- circuit
def nodal_solve(G_ab, G_bc, G_ac, v_a):
    """Drive A with v_a, ground C, leave B floating. Full Kirchhoff solve.

    Returns (currents sunk into each grounded C wire, floating B voltages).
    """
    na, nb = G_ab.shape
    nc = G_bc.shape[1]
    N = na + nb + nc
    W = np.zeros((N, N))
    W[:na, na:na + nb] = G_ab
    W[na:na + nb, na + nb:] = G_bc
    W[:na, na + nb:] = G_ac
    W = W + W.T
    L = np.diag(W.sum(1)) - W                      # graph Laplacian of the wire network
    b = slice(na, na + nb)
    v = np.zeros(N)
    v[:na] = v_a
    # KCL on the floating wires: net current out of each B wire is zero
    v[b] = np.linalg.solve(L[b, b], -L[b, :na] @ v_a)
    i_c = -(L @ v)[na + nb:]                       # current arriving at each C wire
    return i_c, v[b]


if __name__ == "__main__":
    # ---- 1. geometry census
    print("1. GEOMETRY")
    for n in (5, 9, 17, 33):
        off, pts = build(n, 0.0)
        t = triple_points(off, pts)
        offk, ptsk = build(n, 0.5)
        tk = triple_points(offk, ptsk)
        print(f"   n={n:2d} wires/family: {3*n*n:5d} pairwise crossings | "
              f"triangular alignment: {len(t):4d} triple points ({len(t)/n**2:.3f} of n^2) | "
              f"kagome alignment: {len(tk)} triple points")
    n = 9
    off, pts = build(n, 0.0)
    trip = triple_points(off, pts)
    sums = {i + j - k for (i, j), k in trip.items()}
    # C index runs "backwards" in my labelling, so flip it:
    sums_flipped = {i + j + k for (i, j), k in trip.items()}
    print(f"   index rule at triple points (n={n}): i + j + k is always {sums_flipped}"
          f"  (i + j - k takes {len(sums)} different values)")

    # ---- 2. floating layer = Schur complement
    print("\n2. FLOATING MIDDLE LAYER")
    na, nb, nc = 6, 4, 5
    G_ab, G_bc, G_ac = (rng.uniform(0.1, 1.0, s) for s in [(na, nb), (nb, nc), (na, nc)])
    v_a = rng.normal(size=na)
    i_c, v_b = nodal_solve(G_ab, G_bc, G_ac, v_a)
    D_b = np.diag(G_ab.sum(0) + G_bc.sum(1))
    M_eff = G_ac.T + G_bc.T @ np.linalg.inv(D_b) @ G_ab.T
    print(f"   max |nodal solve - (G_ac^T + G_bc^T D_b^-1 G_ab^T) v_a| = "
          f"{np.abs(i_c - M_eff @ v_a).max():.2e}")
    P = np.linalg.inv(D_b) @ G_ab.T
    print(f"   B voltages are weighted averages of A voltages: rows of D_b^-1 G_ab^T sum to "
          f"{P.sum(1).min():.3f}..{P.sum(1).max():.3f} (<1, rest leaks to ground via C)")
    for nb_test in (1, 2, 3):
        Ga, Gb = rng.uniform(0.1, 1, (na, nb_test)), rng.uniform(0.1, 1, (nb_test, nc))
        cols = [nodal_solve(Ga, Gb, np.zeros((na, nc)), e)[0] for e in np.eye(na)]
        print(f"   no direct A-C devices, {nb_test} floating B wire(s): "
              f"rank of the measured A->C map = {np.linalg.matrix_rank(np.array(cols).T)}")

    # ---- 3. convolution from the lattice itself
    print("\n3. TRIPLE POINTS + GATED DEVICES")
    a, b = rng.normal(size=n), rng.normal(size=n)
    c = np.zeros(n)
    for (i, j), k in trip.items():        # channel A_i -> C_k, gated by B_j, unit weight
        c[k] += a[i] * b[j]
    ref = np.convolve(a, b, mode="same")
    print(f"   n={n}: currents on C vs np.convolve(a, b, 'same') (C read in reverse order): "
          f"max diff = {np.abs(c[::-1] - ref).max():.2e}")
    full = np.convolve(a, b)
    print(f"   (a full convolution has {full.size} outputs; n C-wires catch the middle {n}; "
          f"{2*n-1} C-wires would catch all of them)")

    # ---- figure
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.6))
    n = 7
    for ax, shift, title in [(axes[0], 0.0, "Triangular alignment\nall three wires meet at one point"),
                             (axes[1], 0.5, "Kagome alignment (C shifted half a pitch)\nwires only ever cross two at a time")]:
        off, pts = build(n, shift)
        R = 1.25 * n
        for f in "ABC":
            d = np.array([-NORMAL[f][1], NORMAL[f][0]])
            for s in off[f]:
                p0 = NORMAL[f] * s
                ax.plot(*zip(p0 - R * d, p0 + R * d), color=COLOR[f], lw=1.6, alpha=0.75, zorder=1)
        trip = triple_points(off, pts)
        tp = {tuple(np.round(pts["AB"][ij], 6)) for ij in trip}
        pair = np.array([p for d_ in pts.values() for p in d_.values()
                         if tuple(np.round(p, 6)) not in tp])
        ax.scatter(pair[:, 0], pair[:, 1], s=26, color="white", edgecolor="#333", lw=1.1, zorder=3,
                   label=f"2-wire crossing ({len(pair)})")
        if tp:
            t_ = np.array(sorted(tp))
            ax.scatter(t_[:, 0], t_[:, 1], s=60, color="#f2b134", edgecolor="#333", lw=1.1, zorder=4,
                       label=f"3-wire triple point ({len(t_)})")
        for f in "ABC":
            d = np.array([-NORMAL[f][1], NORMAL[f][0]])
            ax.text(*(NORMAL[f] * off[f][-1] * 1.25 + d * R * 0.74), f, color=COLOR[f],
                    fontsize=15, fontweight="bold", ha="center", va="center")
        ax.set_title(title, fontsize=12)
        ax.set_aspect("equal")
        ax.set_xlim(-R * 0.9, R * 0.9)
        ax.set_ylim(-R * 0.9, R * 0.9)
        ax.axis("off")
        ax.legend(loc="lower center", ncol=2, frameon=False, fontsize=10)
    fig.suptitle(f"Tri-grid with {n} wires per family: every wire meets every wire of the other two families",
                 fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig("trigrid_layouts.png", dpi=150)
    print("\nsaved trigrid_layouts.png")
