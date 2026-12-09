"""
Numerical checks for the three-family ("tri-grid") crossbar idea.

Geometry as read from the sketch: wire families a_i, b_j, c_k (N = 5 each),
with a c-wire passing through the a_i/b_j crossing iff k = i - j + (N-1)/2.

Checks
  1. Node count and index structure of the triple points.
  2. Passive two-terminal elements (delta at each node): terminal behaviour is
     a linear, reciprocal 3N-port; floating the b family gives a Schur
     complement  G_ac + G_ab D_b^-1 G_bc.
  3. Star vs delta at a node: equivalent 3-terminal behaviour.
  4. Gated (three-terminal) element: bilinear output with Toeplitz structure,
     i.e. cross-correlation / convolution by Kirchhoff summation.
  5. Square-law triode error term and its cancellation by differential drive.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
s = (N - 1) // 2

# ---------------------------------------------------------------- 1. geometry
nodes = [(i, j, i - j + s) for i in range(N) for j in range(N)
         if 0 <= i - j + s < N]
print(f"1. triple points: {len(nodes)} of {N*N} a-b crossings "
      f"(missing: {[(i, j) for i in range(N) for j in range(N) if not 0 <= i-j+s < N]})")
mask_ab = np.zeros((N, N), int)
for i, j, k in nodes:
    mask_ab[i, j] = 1
print("   a-b support (rows i, cols j) -> banded:\n", mask_ab)

# ------------------------------------------- 2. passive delta at every node
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(W.sum(1)) - W          # I = Y V, 3N x 3N

Y = laplacian(Gab, Gbc, Gac)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
print("\n2. passive network: Y symmetric (reciprocal):", np.allclose(Y, Y.T),
      "| zero row sums:", np.allclose(Y.sum(1), 0))

Va = rng.normal(size=N)
# (a) b and c at virtual ground: two MVMs from one input vector
V = np.concatenate([Va, np.zeros(2 * N)])
I = Y @ V
print("   b,c grounded: I_b = -Gab^T Va:", np.allclose(I[B], -Gab.T @ Va),
      "| I_c = -Gac^T Va:", np.allclose(I[C], -Gac.T @ Va))
# (b) b floating, c at virtual ground: Schur complement
Vb = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)
Ic = Y[C, A] @ Va + Y[C, B] @ Vb
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("   b floating:   I_c = -(Gac + Gab Db^-1 Gbc)^T Va:",
      np.allclose(Ic, -Geff.T @ Va))

# ------------------------------------------------- 3. star <-> delta at a node
ga, gb, gc = rng.uniform(0.1, 1.0, 3)
S = ga + gb + gc
Ystar = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc],
                  [-ga, -gb, -gc, S]])
Yred = Ystar[:3, :3] - Ystar[:3, 3:] @ Ystar[3:, :3] / S   # eliminate centre
dab, dbc, dac = ga * gb / S, gb * gc / S, ga * gc / S
Ydelta = np.array([[dab + dac, -dab, -dac], [-dab, dab + dbc, -dbc],
                   [-dac, -dbc, dac + dbc]])
print("\n3. star reduces to delta (3 parameters either way):",
      np.allclose(Yred, Ydelta))

# ------------------------------------------------ 4. gated element, bilinear
# element at (i,j,k): channel between a_i and b_j, conductance beta_ij * u_k
# where u_k is the (threshold-shifted) control voltage on c_k.
a = rng.normal(size=N); u = rng.normal(size=N)
beta = np.ones((N, N))
Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += beta[i, j] * u[k] * a[i]
ref = np.array([sum(a[i] * u[i - j + s] for i in range(N) if 0 <= i - j + s < N)
                for j in range(N)])
print("\n4. gate on c (uniform beta): I_b[j] = sum_i a[i] u[i-j+s]:",
      np.allclose(Ib, ref))
print("   equals numpy 'same'-mode convolution of a with u[::-1], reversed:",
      np.allclose(Ib, np.convolve(a, u[::-1], mode="same")[::-1]) or
      np.allclose(Ib, np.correlate(a, u, mode="same")) or
      np.allclose(Ib, np.correlate(u, a, mode="same")) or
      np.allclose(Ib, np.correlate(a, u, mode="same")[::-1]) or
      np.allclose(Ib, np.correlate(u, a, mode="same")[::-1]))
for name, val in [("correlate(a,u)", np.correlate(a, u, "same")),
                  ("correlate(u,a)", np.correlate(u, a, "same")),
                  ("correlate(a,u)[::-1]", np.correlate(a, u, "same")[::-1]),
                  ("correlate(u,a)[::-1]", np.correlate(u, a, "same")[::-1])]:
    if np.allclose(Ib, val):
        print("   matches np." + name)

# equivalent matrix view: M = beta o Toeplitz(u);  I_b = M^T a
M = np.zeros((N, N))
for i, j, k in nodes:
    M[i, j] = beta[i, j] * u[k]
print("   matrix view, I_b = M^T a with M[i,j] = beta[i,j] u[i-j+s]:",
      np.allclose(Ib, M.T @ a))
print("   M is Toeplitz (constant along diagonals):",
      all(np.allclose(np.diag(M, d), np.diag(M, d)[0]) for d in range(-s, s + 1)))

# read-out on c instead (a = control, b = drive): diagonal sums of outer product
x = rng.normal(size=N); y = rng.normal(size=N)
Icc = np.zeros(N)
for i, j, k in nodes:
    Icc[k] += x[i] * y[j]
print("   read on c: I_c[k] = sum_{i-j=k-s} x[i] y[j] = np.correlate(x,y,'same'):",
      np.allclose(Icc, np.correlate(x, y, "same")))

# full (untruncated) version needs 2N-1 c-wires -> full polynomial product
full = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        full[i - j + N - 1] += x[i] * y[j]
print("   with 2N-1 c-wires: full correlation == polynomial product "
      "x(z) * y(1/z):", np.allclose(full, np.convolve(x, y[::-1])))

# -------------------------------- 5. square-law triode term, differential fix
# I_D = beta[(Vg - Vt) Vd - Vd^2/2], source on c at virtual ground.
def read_c(x, y, Vt=0.0):
    out = np.zeros(N)
    for i, j, k in nodes:
        out[k] += (x[i] - Vt) * y[j] - 0.5 * y[j] ** 2
    return out
ideal = np.correlate(x, y, "same")
single = read_c(x, y)
diff = 0.5 * (read_c(x, y) - read_c(-x, y))
print("\n5. square-law model: single-ended rel. error "
      f"{np.linalg.norm(single-ideal)/np.linalg.norm(ideal):.2f}; "
      f"differential (+x / -x) rel. error "
      f"{np.linalg.norm(diff-ideal)/np.linalg.norm(ideal):.1e}")
