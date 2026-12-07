"""Numerical checks for the tri-grid (three wire families at 0/60/120 degrees) analysis.

Check 1: geometry -- registration of the third layer decides triple points vs. pairwise crossings.
Check 2: two-terminal devices, middle family floating -> effective map is a Kron-reduced Laplacian
         G_AC^T + G_BC^T D_B^-1 G_AB^T  (verified against an independent edge-list nodal solve).
Check 3: two families floating -> a genuine linear solve, bounded by the maximum principle.
Check 4: three-terminal bilinear cells at triple points -> discrete convolution / correlation.
Check 5: fraction of wire pairs that actually cross inside a compact hexagonal footprint.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
p = 1.0  # wire pitch (perpendicular spacing)
ang = np.deg2rad([0.0, 120.0, 240.0])
normals = np.stack([np.cos(ang), np.sin(ang)], axis=1)  # n1 + n2 + n3 = 0


def crossing(a, ma, b, mb, delta):
    """Intersection of line ma of family a with line mb of family b."""
    M = np.stack([normals[a], normals[b]])
    rhs = p * np.array([ma + delta[a], mb + delta[b]])
    return np.linalg.solve(M, rhs)


def dist_to_family(x, c, delta):
    """Distance from point x to the nearest line of family c, and that line's index."""
    s = normals[c] @ x / p - delta[c]
    k = np.rint(s)
    return abs(s - k) * p, int(k)


print("=== Check 1: geometry ===")
for label, d3 in [("aligned (Delta = 0)", 0.0), ("half-pitch shift (Delta = 1/2)", 0.5)]:
    delta = np.array([0.0, 0.0, d3])
    dists, sums = [], []
    for i, j in itertools.product(range(-4, 5), repeat=2):
        x = crossing(0, i, 1, j, delta)
        d, k = dist_to_family(x, 2, delta)
        dists.append(d)
        sums.append(i + j + k)
    print(f"{label}: distance from each A-B crossing to nearest C wire = "
          f"{min(dists):.3f}..{max(dists):.3f} p; i+j+k over crossings = {sorted(set(sums))}")
delta = np.array([0.0, 0.0, 0.5])
x0, x1 = crossing(0, 0, 1, 0, delta), crossing(0, 0, 1, 1, delta)
xc = crossing(0, 0, 2, 0, delta)
print(f"A-B crossing spacing along an A wire: {np.linalg.norm(x1 - x0):.4f} p (= 1/sin60)")
print(f"nearest A-C crossing on the same wire (kagome): "
      f"{min(np.linalg.norm(xc - crossing(0, 0, 1, j, delta)) for j in range(-3, 4)):.4f} p")
print(f"crossing density: square crossbar 1/p^2; tri-grid 3/sin60 = {3 / np.sin(np.pi / 3):.3f}/p^2")

print("\n=== Check 2: floating middle family (Kron reduction) ===")
NA, NB, NC = 6, 4, 5
GAB = rng.uniform(1e-6, 1e-4, (NA, NB))
GBC = rng.uniform(1e-6, 1e-4, (NB, NC))
GAC = rng.uniform(1e-6, 1e-4, (NA, NC))


def nodal_solve(edges, n, fixed, v_fixed):
    """Generic nodal analysis from an edge list. Returns node voltages and
    the current each fixed node's source delivers into the network."""
    L = np.zeros((n, n))
    for u, v, g in edges:
        L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
    free = np.setdiff1d(np.arange(n), fixed)
    V = np.zeros(n)
    V[fixed] = v_fixed
    if free.size:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ v_fixed)
    return V, L @ V


A = np.arange(NA); B = NA + np.arange(NB); C = NA + NB + np.arange(NC)
edges = [(A[i], B[j], GAB[i, j]) for i in range(NA) for j in range(NB)]
edges += [(B[j], C[k], GBC[j, k]) for j in range(NB) for k in range(NC)]
edges += [(A[i], C[k], GAC[i, k]) for i in range(NA) for k in range(NC)]
VA = rng.uniform(-0.2, 0.2, NA)
fixed = np.concatenate([A, C])
V, I = nodal_solve(edges, NA + NB + NC, fixed, np.concatenate([VA, np.zeros(NC)]))
I_C_sim = -I[C]  # current flowing INTO the virtual grounds
DB = np.diag(GAB.sum(0) + GBC.sum(1))
M_eff = GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T
print("max relative error, nodal solve vs. closed form:",
      np.max(np.abs(I_C_sim - M_eff @ VA) / np.abs(I_C_sim)))
print("rank of indirect term G_BC^T D_B^-1 G_AB^T:",
      np.linalg.matrix_rank(GBC.T @ np.linalg.inv(DB) @ GAB.T), f"(N_B = {NB})")
# grounding B instead: B-C devices idle, two independent MVMs sharing one input
V2, I2 = nodal_solve(edges, NA + NB + NC, np.arange(NA + NB + NC),
                     np.concatenate([VA, np.zeros(NB + NC)]))
print("B grounded: I_B = G_AB^T V_A and I_C = G_AC^T V_A exactly:",
      np.allclose(-I2[B], GAB.T @ VA), np.allclose(-I2[C], GAC.T @ VA))

print("\n=== Check 3: two families floating (passive linear solve) ===")
V3, _ = nodal_solve(edges, NA + NB + NC, A, VA)
print(f"driven range [{VA.min():+.3f}, {VA.max():+.3f}] V; floating-node range "
      f"[{V3[NA:].min():+.3f}, {V3[NA:].max():+.3f}] V  (maximum principle: no gain)")

print("\n=== Check 4: three-terminal bilinear cells at triple points ===")
N = 8
a, b = rng.normal(size=N), rng.normal(size=N)
I_conv = np.zeros(2 * N - 1)   # C wire index k = i + j
I_corr = np.zeros(2 * N - 1)   # B family labelled in the opposite direction: k = i - j + N - 1
for i in range(N):
    for j in range(N):
        I_conv[i + j] += a[i] * b[j]
        I_corr[i - j + N - 1] += a[i] * b[j]
print("matches np.convolve :", np.allclose(I_conv, np.convolve(a, b)))
print("matches np.correlate:", np.allclose(I_corr, np.correlate(a, b, mode="full")))
print(f"wires needed on the output family: {2 * N - 1} for N = {N} on each input family")

print("\n=== Check 5: pair coverage in a compact hexagonal footprint ===")
for N in (8, 32, 128):
    delta = np.array([0.5 / 3] * 3)  # symmetric kagome registration
    idx = np.arange(N) - N // 2
    R = p * N / 2
    inside = sum(
        all(abs(normals[c] @ crossing(0, i, 1, j, delta)) <= R for c in range(3))
        for i in idx for j in idx
    )
    print(f"N = {N:4d}: {inside / N**2:.3f} of A-B wire pairs cross inside the hexagon")
