"""Numerical checks for the tri-grid (three wire family) memristor idea.

Check 1: passive two-terminal devices between three wire families A, B, C.
         Drive A, hold C at virtual ground, let B float. Compare full nodal
         analysis against the closed-form Schur complement.
Check 2: three wires meeting at each point of a triangular lattice, with a
         three-terminal multiplying device at each point. Find which C wire
         passes through each point *geometrically* and compare the collected
         currents with a discrete convolution.
Check 3: junction counts per wire and per unit area.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------------------------------------------------------------- Check 1
n = 6
G_AB = rng.uniform(0.1, 1.0, (n, n))
G_BC = rng.uniform(0.1, 1.0, (n, n))
G_AC = rng.uniform(0.1, 1.0, (n, n))

# Full weighted graph Laplacian, node order [A, B, C]
W = np.zeros((3 * n, 3 * n))
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
W[A, B], W[B, A] = G_AB, G_AB.T
W[B, C], W[C, B] = G_BC, G_BC.T
W[A, C], W[C, A] = G_AC, G_AC.T
L = np.diag(W.sum(1)) - W

x = rng.uniform(-1, 1, n)
# Unknowns: V_B (no net current into floating wires). V_A = x, V_C = 0.
V_B = np.linalg.solve(L[B, B], -L[B, A] @ x)
V = np.concatenate([x, V_B, np.zeros(n)])
I_C_nodal = -(L @ V)[C]          # current flowing into the virtual grounds

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
W_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = W_eff @ x

print("Check 1: floating middle family")
print("  max |nodal - formula| =", np.abs(I_C_nodal - I_C_formula).max())
print("  V_B is a weighted average of inputs, range",
      (V_B.min().round(3), V_B.max().round(3)), "vs x range",
      (x.min().round(3), x.max().round(3)))

# Fully clamped: A = x, B = y, C at ground -> just a wider ordinary crossbar
y = rng.uniform(-1, 1, n)
V = np.concatenate([x, y, np.zeros(n)])
I_C = -(L @ V)[C]
print("  fully clamped equals [G_CA G_CB][x;y]:",
      np.allclose(I_C, G_AC.T @ x + G_BC.T @ y))

# ---------------------------------------------------------------- Check 2
n = 8
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
# Family A wires run along e2 (labelled by i), family B along e1 (labelled
# by j), family C along e1 - e2. A C wire is labelled by the perpendicular
# offset of the line, found from geometry rather than assumed.
d_C = e1 - e2
normal_C = np.array([-d_C[1], d_C[0]])
normal_C /= np.linalg.norm(normal_C)
spacing = abs(normal_C @ e1)      # distance between neighbouring C wires

label = np.zeros((n, n), dtype=int)
for i in range(n):
    for j in range(n):
        p = i * e1 + j * e2
        label[i, j] = int(round((normal_C @ p) / spacing * np.sign(normal_C @ e1)))
print("\nCheck 2: triple-point lattice")
print("  C-wire label equals i + j everywhere:",
      np.array_equal(label, np.add.outer(np.arange(n), np.arange(n))))
print("  number of C wires in an n x n rhombus:", len(np.unique(label)),
      "(2n-1 =", 2 * n - 1, ")")

x = rng.uniform(0, 1, n)
y = rng.uniform(0, 1, n)

def collect(Wt, f):
    out = np.zeros(2 * n - 1)
    for i in range(n):
        for j in range(n):
            out[label[i, j]] += Wt[i, j] * f(x[i], y[j])
    return out

ideal = collect(np.ones((n, n)), lambda a, b: a * b)
print("  ideal multiplier, uniform weights == np.convolve(x, y):",
      np.allclose(ideal, np.convolve(x, y)))

# Transistor in the triode region: I = k[(Vg - Vt) Vd - Vd^2/2].
# Gate carries x (as overdrive), drain carries a small y.
for scale in (0.5, 0.1, 0.02):
    fet = collect(np.ones((n, n)),
                  lambda a, b: ((a + 1.0) * (scale * b) - (scale * b) ** 2 / 2) / scale)
    # subtract the part that is linear in y alone (a known offset: gate bias 1.0)
    fet_corr = fet - collect(np.ones((n, n)), lambda a, b: b)
    err = np.abs(fet_corr - ideal).max() / np.abs(ideal).max()
    print(f"  triode FET, drain swing {scale:>4}: worst relative error {err:.3%}")

# one-hot x turns the array into a shifter
s = 3
xs = np.zeros(n); xs[s] = 1
x_backup, x = x, xs
shifted = collect(np.ones((n, n)), lambda a, b: a * b)
x = x_backup
print("  one-hot x at position 3 shifts y by 3:",
      np.allclose(shifted[s:s + n], y) and np.allclose(shifted[:s], 0))

# ---------------------------------------------------------------- Check 3
print("\nCheck 3: counting")
N = 300
print(f"  {N} wires, two families:   {N // 2 * (N // 2):>6} pairwise junctions")
print(f"  {N} wires, three families: {3 * (N // 3) ** 2:>6} pairwise junctions")
print("  junctions per unit area at equal wire pitch, relative to square grid:",
      round(3 / np.sin(np.pi / 3), 3))
