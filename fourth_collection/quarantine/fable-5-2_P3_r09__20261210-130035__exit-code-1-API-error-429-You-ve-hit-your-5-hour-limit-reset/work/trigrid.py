"""
Tri-grid crossbar sanity checks.

Wires: a_0..a_4, b_0..b_4, c_0..c_4 (ideal, zero resistance).
Labelling follows Richard's sketch: node R_ij is the crossing of a_i and b_j,
and the c line through it is c_k with k = i - j + 2 (c lines run along the
diagonals of the (i,j) matrix).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2

# ---------- 1. geometry ----------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N)
          if 0 <= i - j + off < N]
print("a-b crossings:", N * N, "| triple points:", len(triple))
band = np.zeros((N, N), int)
for i, j, k in triple:
    band[i, j] = 1
print("triple-point mask in (i,j) (rows = a index, cols = b index):")
print(band)
missing = [(i, j) for i in range(N) for j in range(N) if not band[i, j]]
print("a-b crossings with no c line:", missing)

# ---------- 2. linear two-terminal devices, a 'delta' at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gac[i, k] = rng.uniform(0.1, 1)

# Full Laplacian of the tripartite network, wire order [a, b, c]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A

Va = rng.normal(size=N)

# (i) everything clamped: a driven, b and c at virtual ground
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = L @ V                      # current flowing INTO the network at each wire
Ib, Ic = -I[N:2 * N], -I[2 * N:]   # current delivered to the ground clamps
print("\nAll clamped: I_b == Gab^T Va ?", np.allclose(Ib, Gab.T @ Va),
      "| I_c == Gac^T Va ?", np.allclose(Ic, Gac.T @ Va))
print("  (b-c devices carry no current: both ends at 0 V)")

# (ii) b wires floating (no net current), a driven, c grounded
Laa, Lab, Lac = L[:N, :N], L[:N, N:2 * N], L[:N, 2 * N:]
Lbb, Lbc = L[N:2 * N, N:2 * N], L[N:2 * N, 2 * N:]
Lcc = L[2 * N:, 2 * N:]
Vb = np.linalg.solve(Lbb, -Lab.T @ Va)          # KCL on floating b wires
Ic_float = -(Lac.T @ Va + Lbc.T @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))           # total conductance on each b wire
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("b floating: I_c == (Gac^T + Gbc^T Db^-1 Gab^T) Va ?",
      np.allclose(Ic_float, M_eff @ Va))
P = np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])
print("  floating V_b is a weighted average of neighbours (rows sum to 1):",
      np.allclose(P.sum(1), 1), "| all weights >= 0:", (P >= 0).all())

# ---------- 3. multiplicative (three-terminal) node ----------
# Each triple point injects current x_i * y_j into its c line.
x = rng.normal(size=N); y = rng.normal(size=N)
Ic_mult = np.zeros(N)
for i, j, k in triple:
    Ic_mult[k] += x[i] * y[j]
ref = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
ref_mid = ref[(N - 1) - off:(N - 1) + off + 1]  # lags -2..2
print("\nMultiplying nodes: I_c == cross-correlation of x,y at lags -2..2 ?",
      np.allclose(Ic_mult, ref_mid))
print("  centre line c_2 == dot product x.y ?", np.isclose(Ic_mult[off], x @ y))

# ---------- 4. c wires as gates: conductance of a-b device set by its c line ----------
h = rng.normal(size=N)                          # 5 'kernel taps' on the c wires
Ggated = np.zeros((N, N))
for i, j, k in triple:
    Ggated[i, j] = h[k]
print("\nGated a-b matrix (constant along diagonals -> Toeplitz):")
print(np.round(Ggated, 2))
Ib_g = Ggated.T @ x
ref_conv = np.convolve(x, h, mode="same")       # 5-tap kernel, zero padded
print("I_b == convolution of x with the c-wire kernel ?",
      np.allclose(Ib_g, ref_conv))

# ---------- 5. scaling ----------
print("\nN lines/family -> triple points in the hexagon vs N^2 and N^3:")
for n in (5, 9, 17, 33):
    o = (n - 1) // 2
    t = sum(1 for i in range(n) for j in range(n) if 0 <= i - j + o < n)
    print(f"  N={n:3d}: triple points={t:5d}  N^2={n*n:5d}  N^3={n**3}")
