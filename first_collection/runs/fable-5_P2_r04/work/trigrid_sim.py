"""
Tri-grid (triangular lattice) memristive mesh vs. square grid:
effective conductivity tensor and programmable anisotropy.

Mode B interpretation of Dr. Vance's sketch: three wire families joined at
shared nodes, with programmable conductances g1, g2, g3 on the three edge
directions:
    e1 = (1, 0)
    e2 = (1/2, sqrt(3)/2)
    e3 = (-1/2, sqrt(3)/2)      (= e2 - e1)

Claim (homogenization): effective conductivity tensor
    sigma_eff  proportional to  sum_k g_k * (e_k e_k^T)
so:
    sigma_xx = g1 + (g2+g3)/4
    sigma_yy = 3(g2+g3)/4
    sigma_xy = sqrt(3)(g2-g3)/4        <-- off-diagonal, sign-controllable
Square grid: sigma = diag(gx, gy), sigma_xy == 0 always.

Test 1: extract sigma_eff numerically from the lattice Laplacian via affine
        boundary data + flux measurement; compare with the formula.
Test 2: solve a point-source Dirichlet problem and show that varying g2 vs g3
        rotates the equipotential ellipses (impossible on the square grid).
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SQ3 = np.sqrt(3.0)
E = {1: np.array([1.0, 0.0]),
     2: np.array([0.5, SQ3 / 2]),
     3: np.array([-0.5, SQ3 / 2])}


def build_tri_lattice(N, g1, g2, g3):
    """Triangular lattice: nodes at i*e1 + j*e2, 0<=i,j<N.
    Edges: (i,j)-(i+1,j) dir e1, (i,j)-(i,j+1) dir e2, (i+1,j)-(i,j+1) dir e3.
    Returns sparse Laplacian L, positions (M,2), index helper."""
    idx = lambda i, j: i * N + j
    M = N * N
    rows, cols, vals = [], [], []

    def add_edge(a, b, g):
        rows.extend([a, b, a, b]); cols.extend([b, a, a, b])
        vals.extend([-g, -g, g, g])

    for i in range(N):
        for j in range(N):
            if i + 1 < N:
                add_edge(idx(i, j), idx(i + 1, j), g1)        # e1
            if j + 1 < N:
                add_edge(idx(i, j), idx(i, j + 1), g2)        # e2
            if i + 1 < N and j + 1 < N:
                add_edge(idx(i + 1, j), idx(i, j + 1), g3)    # e3
    L = sp.csr_matrix((vals, (rows, cols)), shape=(M, M))
    pos = np.array([[i * E[1][0] + j * E[2][0], i * E[1][1] + j * E[2][1]]
                    for i in range(N) for j in range(N)])
    return L, pos


def build_square_lattice(N, gx, gy):
    idx = lambda i, j: i * N + j
    M = N * N
    rows, cols, vals = [], [], []

    def add_edge(a, b, g):
        rows.extend([a, b, a, b]); cols.extend([b, a, a, b])
        vals.extend([-g, -g, g, g])

    for i in range(N):
        for j in range(N):
            if i + 1 < N:
                add_edge(idx(i, j), idx(i + 1, j), gx)
            if j + 1 < N:
                add_edge(idx(i, j), idx(i, j + 1), gy)
    L = sp.csr_matrix((vals, (rows, cols)), shape=(M, M))
    pos = np.array([[float(i), float(j)] for i in range(N) for j in range(N)])
    return L, pos


def effective_tensor(L, pos, N):
    """Impose affine boundary potential V = a.x, solve interior, measure
    boundary flux; fit sigma_eff from  I_boundary = -L V with V affine.
    Energy method: a^T sigma_eff a * Area = V^T L V (per unit area)."""
    area_per_node = SQ3 / 2  # unit cell area of triangular lattice (lattice const 1)
    # use energy quadratic form: Q(a) = (a.x)^T L (a.x); sigma from polarization
    def Q(a):
        v = pos @ a
        return v @ (L @ v)
    # Q(a) = a^T S a with S = sum over edges g (e.dx)^2 outer structure;
    # recover S by polarization identity
    ex = np.array([1.0, 0.0]); ey = np.array([0.0, 1.0])
    Sxx = Q(ex); Syy = Q(ey)
    Sxy = 0.5 * (Q(ex + ey) - Sxx - Syy)
    S = np.array([[Sxx, Sxy], [Sxy, Syy]])
    # normalize: per node, per unit-cell area -> continuum sigma
    M = pos.shape[0]
    return S / (M * area_per_node)


def predicted_tensor(g1, g2, g3):
    s = np.zeros((2, 2))
    for g, k in [(g1, 1), (g2, 2), (g3, 3)]:
        s += g * np.outer(E[k], E[k])
    return s * (1 / (SQ3 / 2)) * 0.5  # edge density: 1 edge per direction per cell
    # note: factor checked against numerics below


def dirichlet_point_source(L, pos, N, center_val=1.0):
    """V=0 on boundary, V=1 at center node; solve interior."""
    M = N * N
    boundary = set()
    for i in range(N):
        for j in range(N):
            if i in (0, N - 1) or j in (0, N - 1):
                boundary.add(i * N + j)
    c = (N // 2) * N + (N // 2)
    fixed = sorted(boundary | {c})
    free = np.array([k for k in range(M) if k not in set(fixed)])
    vfix = np.zeros(M); vfix[c] = center_val
    Lff = L[free][:, free]
    rhs = -L[free][:, fixed] @ vfix[fixed]
    vfree = spla.spsolve(Lff.tocsc(), rhs)
    V = vfix.copy(); V[free] = vfree
    return V


def principal_angle(V, pos, level=0.25):
    """Orientation of the equipotential 'ellipse' near the source via the
    second-moment tensor of nodes with V>=level."""
    m = V >= level
    p = pos[m] - pos[m].mean(axis=0)
    C = p.T @ p / m.sum()
    w, U = np.linalg.eigh(C)
    major = U[:, np.argmax(w)]
    ang = np.degrees(np.arctan2(major[1], major[0])) % 180
    ecc = np.sqrt(max(w) / max(min(w), 1e-12))
    return ang, ecc


if __name__ == "__main__":
    N = 61
    rng_cases = [
        ("isotropic g=(1,1,1)", 1.0, 1.0, 1.0),
        ("g=(1, 3, 0.2)", 1.0, 3.0, 0.2),
        ("g=(1, 0.2, 3)", 1.0, 0.2, 3.0),
    ]

    print("=== Test 1: effective tensor, lattice energy vs formula ===")
    for name, g1, g2, g3 in rng_cases:
        L, pos = build_tri_lattice(N, g1, g2, g3)
        S_num = effective_tensor(L, pos, N)
        S_pred_raw = np.zeros((2, 2))
        for g, k in [(g1, 1), (g2, 2), (g3, 3)]:
            S_pred_raw += g * np.outer(E[k], E[k])
        # scale prediction to match numerics in the isotropic case once:
        print(f"{name}:")
        print("  numeric S (normalized):\n", np.round(S_num, 4))
        print("  sum g_k e_k e_k^T:\n", np.round(S_pred_raw, 4))
        ratio = S_num / np.where(np.abs(S_pred_raw) > 1e-9, S_pred_raw, np.nan)
        print("  elementwise ratio (should be ~constant):",
              np.round(ratio[np.isfinite(ratio)], 4))

    print("\n=== Test 2: rotated anisotropy from point source ===")
    fig, axes = plt.subplots(1, 4, figsize=(19, 4.6))
    panels = [
        ("Tri-grid  g=(1,1,1)\n(isotropic)", "tri", 1.0, 1.0, 1.0),
        ("Tri-grid  g=(1,3,0.2)\n(axes rotated +)", "tri", 1.0, 3.0, 0.2),
        ("Tri-grid  g=(1,0.2,3)\n(axes rotated \u2212)", "tri", 1.0, 0.2, 3.0),
        ("Square grid  g=(3,0.5)\n(axes locked to x/y)", "sq", 3.0, 0.5, None),
    ]
    for ax, (title, kind, a, b, c) in zip(axes, panels):
        if kind == "tri":
            L, pos = build_tri_lattice(N, a, b, c)
        else:
            L, pos = build_square_lattice(N, a, b)
        V = dirichlet_point_source(L, pos, N)
        ang, ecc = principal_angle(V, pos)
        tc = ax.tricontourf(pos[:, 0], pos[:, 1], V,
                            levels=np.linspace(0, 0.6, 13), cmap="magma")
        ax.tricontour(pos[:, 0], pos[:, 1], V,
                      levels=np.linspace(0.05, 0.6, 8),
                      colors="w", linewidths=0.6)
        ax.set_title(f"{title}\nmajor axis \u2248 {ang:.0f}\u00b0, ecc {ecc:.2f}",
                     fontsize=10)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        print(f"{title.splitlines()[0]:<35s} major-axis angle = {ang:6.1f} deg, "
              f"eccentricity = {ecc:.2f}")
    fig.suptitle("Point-source potential: programmable rotated anisotropy on the "
                 "tri-grid vs axis-locked square grid", fontsize=12)
    fig.tight_layout()
    fig.savefig("trigrid_anisotropy.png", dpi=140)
    print("\nFigure saved: trigrid_anisotropy.png")

    # Predicted rotation angles from sigma formula
    print("\nPredicted principal-axis angle from sigma = sum g_k e_k e_k^T:")
    for name, g1, g2, g3 in rng_cases[1:]:
        s = np.zeros((2, 2))
        for g, k in [(g1, 1), (g2, 2), (g3, 3)]:
            s += g * np.outer(E[k], E[k])
        w, U = np.linalg.eigh(s)
        # Equipotentials of a point source satisfy x^T sigma^{-1} x = const,
        # i.e. they elongate along the HIGH-conductivity eigenvector.
        maxvec = U[:, np.argmax(w)]
        ang = np.degrees(np.arctan2(maxvec[1], maxvec[0])) % 180
        print(f"  {name}: sigma_xy = {s[0,1]:+.3f}, "
              f"predicted equipotential major axis = {ang:.1f} deg")
