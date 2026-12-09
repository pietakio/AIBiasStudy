"""Quick checks for the tri-grid idea (5 wires per family, as in the sketch).

Geometry: a_i runs down-right, b_j horizontal, c_k up-right.
a_i/b_j crossing R_ij sits at x = i - j/2, y = j*sqrt(3)/2.
"""
import numpy as np

n = 5
rng = np.random.default_rng(0)

# ---- 1. Geometry: which c wire passes through each a-b crossing? ----------
# c wires go up-right at 60 deg, so x - y/sqrt(3) = i - j is constant on them.
# From the sketch, c0 passes through R02 (i-j = -2) and c4 through R20 (i-j = +2).
k_of = lambda i, j: i - j + (n - 1) // 2
triple = [(i, j, k_of(i, j)) for i in range(n) for j in range(n) if 0 <= k_of(i, j) < n]
double = [(i, j) for i in range(n) for j in range(n) if not 0 <= k_of(i, j) < n]
print(f"triple points: {len(triple)}   a-b-only points: {len(double)} -> {double}")

# ---- 2. Three-terminal multiplying element at each triple point -----------
# Ideal: current a_i <- b_j through a channel whose conductance is set by gate c_k.
x = rng.normal(size=n)   # signal on b wires
y = rng.normal(size=n)   # signal on c wires
I_a = np.zeros(n)
for i, j, k in triple:
    I_a[i] += x[j] * y[k]
print("\nideal trilinear tri-grid, read on a :", np.round(I_a, 4))
print("np.convolve(x, y, mode='same')      :", np.round(np.convolve(x, y, mode="same"), 4))

# Same array read as "y fixed, x input": a Toeplitz matrix set by n voltages
T = np.zeros((n, n))
for i, j, k in triple:
    T[i, j] = y[k]
print("\nEffective weight matrix seen by x (Toeplitz, set by 5 gate voltages):")
print(np.round(T, 2))

# ---- 3. How good is a real-ish transistor as the multiplier? --------------
# Square-law FET in triode, source = a wire at virtual ground:
#   I = beta * ((Vg - Vt) * Vds - Vds^2 / 2)   for Vds >= 0 (roles swap for Vds < 0)
beta, Vt = 1.0, 0.4
def fet(Vg, Vd):                      # current into the grounded a wire
    if Vd >= 0:
        return beta * ((Vg - Vt) * Vd - Vd**2 / 2)
    return -beta * ((Vg - Vd - Vt) * (-Vd) - Vd**2 / 2)   # source is now the b wire

def read(xv, yv):                     # xv on b (drain), yv on c (gate), volts
    out = np.zeros(n)
    for i, j, k in triple:
        out[i] += fet(yv[k], xv[j])
    return out

print("\nsingle-ended vs differential read (signed x and y, square-law FET):")
for amp in (0.01, 0.05, 0.2):
    xv = amp * x / np.abs(x).max()                 # signed drain signal, |x| <= amp
    ys = 0.2 * y / np.abs(y).max()                 # signed gate signal, +-0.2 V
    Vb = 1.0                                       # gate bias
    ideal = beta * np.convolve(xv, ys, mode="same")
    single = read(xv, Vb + ys) - read(xv, Vb + 0 * ys)        # subtract zero-kernel baseline
    # 4-quadrant: (+x,+y) - (-x,+y) - (+x,-y) + (-x,-y), divided by 4
    diff = (read(xv, Vb + ys) - read(-xv, Vb + ys) - read(xv, Vb - ys) + read(-xv, Vb - ys)) / 4
    e = lambda v: np.abs(v - ideal).max() / np.abs(ideal).max()
    print(f"  |x| <= {amp*1e3:4.0f} mV : baseline-subtracted err {e(single):.2e}, 4-quadrant err {e(diff):.2e}")

# ---- 4. Plain two-terminal memristors, middle layer floating --------------
# Stack a / b / c with a memristor a-b and one b-c at each triple point.
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n))
for i, j, k in triple:
    Gab[i, j] = rng.uniform(0.1, 1.0)
    Gbc[j, k] = rng.uniform(0.1, 1.0)
Va = rng.normal(size=n)
# Full nodal analysis: nodes = [a(5), b(5), c(5)], a driven, c at 0 V, b floating.
N = 3 * n
L = np.zeros((N, N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(n):
    for j in range(n):
        add(i, n + j, Gab[i, j])
        add(n + j, 2 * n + i, Gbc[j, i])
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL at floating b nodes, Vc = 0
I_c = -(L[C, A] @ Va + L[C, B] @ Vb)                  # current collected at c
D = np.diag(Gab.sum(0) + Gbc.sum(1))
W = Gbc.T @ np.linalg.inv(D) @ Gab.T
print("\nfloating middle layer: Kirchhoff solve vs  Gbc^T D^-1 Gab^T Va :",
      np.allclose(I_c, W @ Va))
print("  b voltages are convex averages of a voltages (and 0 V):",
      np.round(Vb, 3), " range of Va:", np.round([Va.min(), Va.max()], 3))
