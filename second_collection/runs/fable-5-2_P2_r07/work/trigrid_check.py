"""Numerical checks for the three-family ("tri-grid") memristor array.

Check 1: geometry -- which (i, j, k) wire triples / pairs meet, for the
         aligned (triangular) and offset (kagome) arrangements.
Check 2: passive two-terminal network with a floating middle family computes
         a Schur complement  G_AC + G_AB D^-1 G_BC.
Check 3: three-terminal multiplying devices at triple points, read out on the
         third family, give the convolution of the two applied vectors.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)

# ---------------------------------------------------------------- geometry
# Three unit normals 120 deg apart, so n_A + n_B + n_C = 0.
ang = np.deg2rad([90.0, 210.0, 330.0])
N = np.stack([np.cos(ang), np.sin(ang)], axis=1)
assert np.allclose(N.sum(axis=0), 0)


def crossing(n1, c1, n2, c2):
    """Point where line {p.n1 = c1} meets line {p.n2 = c2}."""
    return np.linalg.solve(np.stack([n1, n2]), np.array([c1, c2]))


def third_coordinate(offsets, i, j):
    """u_C at the crossing of A_i and B_j (pitch = 1)."""
    p = crossing(N[0], i + offsets[0], N[1], j + offsets[1])
    return p @ N[2] - offsets[2]


print("Check 1: geometry")
for name, offs in [("aligned", (0, 0, 0)), ("offset ", (0, 0, 0.5))]:
    ks = [third_coordinate(offs, i, j) for i, j in itertools.product(range(-3, 4), repeat=2)]
    resid = [k + i + j for k, (i, j) in zip(ks, itertools.product(range(-3, 4), repeat=2))]
    print(f"  {name}: C-index at A_i^B_j minus (-(i+j)) = {np.unique(np.round(resid, 9))}")

# Fill fraction of each pairwise matrix inside a regular hexagon of side n
# (2n-1 wires per family): pair (i,j) exists iff |i+j| <= n-1.
for n in (4, 16, 64):
    r = range(-(n - 1), n)
    present = sum(abs(i + j) <= n - 1 for i in r for j in r)
    print(f"  hexagon n={n:3d}: {present}/{(2*n-1)**2} pairs cross inside "
          f"= {present/(2*n-1)**2:.3f}")

# ------------------------------------------------- Schur complement (linear)
print("\nCheck 2: floating middle family")
nA, nB, nC = 5, 4, 6
GAB = rng.uniform(1e-6, 1e-4, (nA, nB))
GBC = rng.uniform(1e-6, 1e-4, (nB, nC))
GAC = rng.uniform(1e-6, 1e-4, (nA, nC))
vA = rng.uniform(-0.2, 0.2, nA)

# Full nodal analysis: A driven, C at virtual ground, B floating.
n = nA + nB + nC
W = np.zeros((n, n))
W[:nA, nA:nA + nB] = GAB
W[nA:nA + nB, nA + nB:] = GBC
W[:nA, nA + nB:] = GAC
W = W + W.T
L = np.diag(W.sum(1)) - W
fixed = np.r_[np.arange(nA), np.arange(nA + nB, n)]
free = np.arange(nA, nA + nB)
v = np.zeros(n)
v[:nA] = vA
v[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ v[fixed])
I_C_full = -(L @ v)[nA + nB:]          # current flowing into each C line

DB = np.diag(GAB.sum(0) + GBC.sum(1))
M_eff = GAC + GAB @ np.linalg.inv(DB) @ GBC
I_C_formula = M_eff.T @ vA
print("  max |nodal - formula| / max|I| =",
      np.abs(I_C_full - I_C_formula).max() / np.abs(I_C_full).max())
S = np.linalg.inv(DB) @ GAB.T
print("  rows of D^-1 G_AB^T: all >= 0:", (S >= 0).all(),
      "| row sums in", (S.sum(1).min().round(3), S.sum(1).max().round(3)))

# -------------------------------------------- convolution (three-terminal)
print("\nCheck 3: multiplying devices at triple points")
n = 8
a = rng.uniform(0, 1, n)       # applied on family A (e.g. gates)
b = rng.uniform(-1, 1, n)      # applied on family B (e.g. sources)
T = np.ones((n, n))            # stored per-site gain (uniform here)
I_C = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_C[i + j] += T[i, j] * a[i] * b[j]   # site (i,j) sits on C wire i+j
print("  max |I_C - conv(a,b)| =", np.abs(I_C - np.convolve(a, b)).max())
I_cyc = I_C[:n].copy()
I_cyc[: n - 1] += I_C[n:]      # tie C_k to C_{k+n} off-array
ref = np.real(np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)))
print("  max |tied-C - cyclic conv| =", np.abs(I_cyc - ref).max())
T = rng.uniform(0.5, 1.5, (n, n))
I_C = np.array([sum(T[i, k - i] * a[i] * b[k - i] for i in range(n) if 0 <= k - i < n)
                for k in range(2 * n - 1)])
print("  programmable T: output k is the bilinear form a^T (T restricted to i+j=k) b ->",
      I_C.round(3)[:4], "...")
