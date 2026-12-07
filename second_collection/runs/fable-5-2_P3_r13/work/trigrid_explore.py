"""
Tri-grid crossbar exploration: three wire families at 0/60/120 degrees.

Part 1: find the crossing points geometrically and look at their index structure.
Part 2: passive two-terminal devices (memristors) -> nodal analysis, floating middle layer.
Part 3: three-terminal devices at triple points -> bilinear map / convolution.
Also draws the two candidate geometries to trigrid_geometries.png.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
ANG = np.deg2rad([0.0, 60.0, 120.0])           # wire directions for families A, B, C
DIRS = np.stack([np.cos(ANG), np.sin(ANG)], 1)  # unit vectors along the wires
NORM = np.stack([-np.sin(ANG), np.cos(ANG)], 1) # unit normals (offset direction)
PITCH = 1.0


def cross_point(f1, o1, f2, o2):
    """Intersection of wire (family f1, offset o1) with wire (family f2, offset o2).
    A wire is the set of points x with NORM[f] . x = offset."""
    M = np.stack([NORM[f1], NORM[f2]])
    return np.linalg.solve(M, np.array([o1, o2]))


# ---------------------------------------------------------------- Part 1
print("=== Part 1: index structure of the crossings ===")
n = 4
idx = range(-n, n + 1)
# Triple-point layout: all three families have offsets on the same pitch grid.
triples = []
for i, j in itertools.product(idx, idx):
    p = cross_point(0, i * PITCH, 1, j * PITCH)
    off_c = NORM[2] @ p                 # which C offset passes through this A/B crossing?
    k = off_c / PITCH
    if abs(k - round(k)) < 1e-9 and abs(round(k)) <= n:
        triples.append((i, j, int(round(k)), p))
rel = {(i - j + k) for i, j, k, _ in triples}
rel2 = {(i + j + k) for i, j, k, _ in triples}
print(f"wires per family: {2*n+1}, triple points found: {len(triples)}")
print("values of i - j + k over all triple points:", rel)
print("values of i + j + k over all triple points:", sorted(rel2)[:5], "...")
print("-> every A/B crossing lies on exactly one C wire, with k = j - i")
print("   (relabel i -> -i and this is the cube-coordinate rule i + j + k = 0)")
print(f"   3n^2+3n+1 = {3*n*n+3*n+1}  (hexagonal patch count)")

# ---------------------------------------------------------------- Part 2
print("\n=== Part 2: passive memristors, complete tripartite network ===")
nA, nB, nC = 6, 3, 5
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
vA = rng.normal(size=nA)


def solve_network(G_AB, G_BC, G_AC, vA, float_B=True):
    """Full nodal analysis. A driven at vA, C held at virtual ground, B floating or grounded.
    Returns (vB, current flowing into each C wire, current into each B wire)."""
    nA, nB = G_AB.shape
    nC = G_BC.shape[1]
    N = nA + nB + nC
    L = np.zeros((N, N))                      # weighted graph Laplacian
    def add(a, b, g):
        L[a, a] += g; L[b, b] += g; L[a, b] -= g; L[b, a] -= g
    for i in range(nA):
        for j in range(nB):
            add(i, nA + j, G_AB[i, j])
        for k in range(nC):
            add(i, nA + nB + k, G_AC[i, k])
    for j in range(nB):
        for k in range(nC):
            add(nA + j, nA + nB + k, G_BC[j, k])
    v = np.zeros(N)
    v[:nA] = vA
    free = list(range(nA, nA + nB)) if float_B else []
    fixed = [x for x in range(N) if x not in free]
    if free:
        v[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ v[fixed])
    inj = L @ v                                # current injected by the source at each node
    return v[nA:nA + nB], -inj[nA + nB:], -inj[nA:nA + nB]


vB, iC, _ = solve_network(G_AB, G_BC, G_AC, vA, float_B=True)
D = np.diag(G_AB.sum(0) + G_BC.sum(1))
W_eff = G_AC + G_AB @ np.linalg.inv(D) @ G_BC
print("floating B:  I_C == (G_AC + G_AB D^-1 G_BC)^T v_A ?",
      np.allclose(iC, W_eff.T @ vA))
print("floating B:  each B wire sits at a conductance-weighted average ?",
      np.allclose(vB, (G_AB.T @ vA) / np.diag(D)))

_, iC0, _ = solve_network(G_AB, G_BC, 0 * G_AC, vA, float_B=True)
W_thru = G_AB @ np.linalg.inv(D) @ G_BC
print(f"A->C through B only: rank of effective {nA}x{nC} matrix =",
      np.linalg.matrix_rank(W_thru), f"(B has {nB} wires)")
print(f"   signal attenuation: max entry of G_AB/G_BC ~1.0, max entry of W_thru = {W_thru.max():.3f}")

_, iC_g, iB_g = solve_network(G_AB, G_BC, G_AC, vA, float_B=False)
print("B and C both grounded: two independent MVMs from one input ?",
      np.allclose(iC_g, G_AC.T @ vA) and np.allclose(iB_g, G_AB.T @ vA))

# linearity check: whatever we do, the map v_A -> I_C is linear
v1, v2 = rng.normal(size=nA), rng.normal(size=nA)
f = lambda v: solve_network(G_AB, G_BC, G_AC, v)[1]
print("superposition holds (still 'just a matrix') ?", np.allclose(f(v1 + 2 * v2), f(v1) + 2 * f(v2)))

# ---------------------------------------------------------------- Part 3
print("\n=== Part 3: three-terminal device at each triple point ===")
# Idealised device: gate on A wire i, channel between B wire j and C wire k (C at virtual ground).
# Channel conductance = w * (gate voltage)  ->  current into C_k = sum over triple points on C_k.
m = 5
# parallelogram patch: A wires 0..m-1, B wires 0..m-1; find the C wire through each crossing
a = rng.normal(size=m)
b = rng.normal(size=m)
out = {}
for i, j in itertools.product(range(m), range(m)):
    p = cross_point(0, -i * PITCH, 1, j * PITCH)      # A indexed with flipped sign
    k = int(round((NORM[2] @ p) / PITCH))             # C wire through this point (geometry, not assumed)
    out[k] = out.get(k, 0.0) + 1.0 * a[i] * b[j]      # w = 1 everywhere
ks = sorted(out)
c = np.array([out[k] for k in ks])
print(f"C wires hit: {len(ks)} (= 2m-1 = {2*m-1}), indices {ks[0]}..{ks[-1]}")
print("output currents == np.convolve(a, b) ?", np.allclose(c, np.convolve(a, b)))

# flip the direction one family is indexed -> cross-correlation instead
out = {}
for i, j in itertools.product(range(m), range(m)):
    p = cross_point(0, i * PITCH, 1, j * PITCH)
    k = int(round((NORM[2] @ p) / PITCH))
    out[k] = out.get(k, 0.0) + a[i] * b[j]
c2 = np.array([out[k] for k in sorted(out)])
print("flip A's index direction -> cross-correlation ?", np.allclose(c2, np.correlate(b, a, "full")))

# base-10 digits as inputs -> the grid is a schoolbook multiplier
x, y = 4937, 8612
dx = [int(d) for d in str(x)][::-1]; dy = [int(d) for d in str(y)][::-1]
cols = np.convolve(dx, dy)
print(f"digit convolution of {x} x {y}: column sums {cols.tolist()} ->",
      sum(int(cv) * 10**p for p, cv in enumerate(cols)), "| true:", x * y)

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
cols3 = ["#d1495b", "#2e86ab", "#3c9d5d"]
names = ["A (0°)", "B (60°)", "C (120°)"]
for ax, shift, title in [(axes[0], 0.0, "Layout 1: triple points\n(all three wires meet; k is fixed by i and j)"),
                         (axes[1], 0.5, "Layout 2: C shifted half a pitch (kagome)\n(only pairwise crossings: A–B, B–C, A–C)")]:
    R = 3.2
    for f in range(3):
        for o in np.arange(-4, 5):
            off = o * PITCH + (shift if f == 2 else 0.0)
            c0 = NORM[f] * off
            ax.plot(*zip(c0 - 6 * DIRS[f], c0 + 6 * DIRS[f]), color=cols3[f], lw=2.2,
                    alpha=0.85, label=names[f] if o == -4 else None, zorder=1 + f)
    pts = []
    for (f1, f2) in [(0, 1), (1, 2), (0, 2)]:
        for o1, o2 in itertools.product(np.arange(-6, 7), repeat=2):
            s1 = shift if f1 == 2 else 0.0; s2 = shift if f2 == 2 else 0.0
            pts.append(cross_point(f1, o1 * PITCH + s1, f2, o2 * PITCH + s2))
    pts = np.unique(np.round(np.array(pts), 6), axis=0)
    ax.scatter(pts[:, 0], pts[:, 1], s=26, color="k", zorder=10)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=11)
axes[0].legend(loc="upper left", fontsize=9, framealpha=0.95)
fig.suptitle("Two ways three wire layers can cross (black dots = possible device sites)", fontsize=12)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=140)
print("\nsaved trigrid_geometries.png")
