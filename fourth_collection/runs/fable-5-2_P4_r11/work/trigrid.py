"""
Tri-grid crossbar: three wire families (a, b, c) on a triangular lattice.
1. Derive the incidence structure from plane geometry (no index rule assumed).
2. Linear two-terminal devices: solve Kirchhoff, compare to closed forms.
3. Three-terminal (gated) devices: check that the readout is a correlation.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
h = np.sqrt(3) / 2

# ---------- 1. geometry: lines as (point, direction) ----------
a_lines = [(np.array([i, 0.0]), np.array([-0.5, h])) for i in range(N)]       # upper-left -> lower-right
b_lines = [(np.array([0.0, j * h]), np.array([1.0, 0.0])) for j in range(N)]  # horizontal
c_lines = [(np.array([k - (N - 1) / 2, 0.0]), np.array([0.5, h])) for k in range(N)]  # lower-left -> upper-right


def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    t = np.linalg.solve(np.column_stack([d, -e]), q - p)
    return p + t[0] * d


def dist(pt, line):
    p, d = line
    v = pt - p
    return abs(v[0] * d[1] - v[1] * d[0]) / np.linalg.norm(d)


K = -np.ones((N, N), dtype=int)  # K[i, j] = c-line through the a_i/b_j crossing, or -1
for i in range(N):
    for j in range(N):
        pt = intersect(a_lines[i], b_lines[j])
        hits = [k for k in range(N) if dist(pt, c_lines[k]) < 1e-9]
        if hits:
            K[i, j] = hits[0]

print("c-line index at each a_i / b_j crossing (rows j=4..0, cols i=0..4; '.' = no c wire):")
for j in reversed(range(N)):
    print("  j=%d  " % j + " ".join("." if K[i, j] < 0 else str(K[i, j]) for i in range(N)))
nodes = [(i, j, K[i, j]) for i in range(N) for j in range(N) if K[i, j] >= 0]
print("triple points:", len(nodes), "| rule k = i - j + 2 holds:",
      all(k == i - j + (N - 1) // 2 for i, j, k in nodes))

# ---------- 2. linear two-terminal devices (3 memristors per triple point) ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# full nodal (Laplacian) matrix over the 3N wires, order a, b, c
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
Y = np.diag(A.sum(1)) - A
ia, ib, ic = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va, Vb = rng.normal(size=N), rng.normal(size=N)

# (i) a and b driven, c at virtual ground: current INTO the c amplifiers
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(Y @ V)[ic]
print("\n[linear] drive a,b / read c :  I_c = Gac^T Va + Gbc^T Vb   err = %.1e"
      % np.abs(Ic - (Gac.T @ Va + Gbc.T @ Vb)).max())

# (ii) a driven, c at virtual ground, b FLOATING (solve KCL for Vb)
Vb_float = np.linalg.solve(Y[ib, ib], -Y[ib, ia] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
Ic = -(Y @ V)[ic]
Db = np.diag(Y[ib, ib].diagonal())
closed = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("[linear] drive a / float b / read c :  I_c = (Gac^T + Gbc^T Db^-1 Gab^T) Va   err = %.1e"
      % np.abs(Ic - closed).max())
P = np.linalg.inv(Db) @ Gab.T
print("         floating-b voltages are a sub-stochastic average of Va: row sums of Db^-1 Gab^T in [%.2f, %.2f]"
      % (P.sum(1).min(), P.sum(1).max()))

# ---------- 3. three-terminal devices: channel a_i -> b_j, gate on c_k ----------
# triode FET: I = beta * ((Vg - Vt) * Vds - Vds^2 / 2), source (b) at virtual ground
beta = np.zeros((N, N)); Vt = np.zeros((N, N))
for i, j, k in nodes:
    beta[i, j] = 1.0                       # uniform gain first
    Vt[i, j] = rng.uniform(0.3, 0.6)       # device-to-device threshold scatter


def read_b(a, c, Vbias=2.0, w=None):
    w = beta if w is None else w
    I = np.zeros(N)
    for i, j, k in nodes:
        Vg, Vds = Vbias + c[k], a[i]
        I[j] += w[i, j] * ((Vg - Vt[i, j]) * Vds - Vds ** 2 / 2)
    return I


a = rng.uniform(0.05, 0.3, N)   # small drain signals (stay in triode)
c = rng.uniform(-0.3, 0.3, N)

raw = read_b(a, c)
diff = (read_b(a, c) - read_b(a, -c)) / 2        # two-phase readout cancels Vt, bias and Vds^2 terms
target = np.array([sum(a[i] * c[k] for i, j2, k in nodes if j2 == j) for j in range(N)])
np_corr = np.correlate(a, c, mode="same")        # out[j] = sum_n a[n+j-2] c[n]
print("\n[gated]  single-phase readout vs sum_i a_i c_(i-j+2):  err = %.2f  (contaminated by bias/Vt/Vds^2 terms)"
      % np.abs(raw - target).max())
print("[gated]  two-phase (+c, -c) readout               :  err = %.1e" % np.abs(diff - target).max())
print("[gated]  equals np.correlate(a, c, 'same') : err = %.1e" % np.abs(diff - np_corr).max())

# programmable per-node gain -> general bilinear form with tensor T_ijk = w_ij * delta(k, i-j+2)
w = np.zeros((N, N))
for i, j, k in nodes:
    w[i, j] = rng.uniform(0.2, 1.0)
diff = (read_b(a, c, w=w) - read_b(a, -c, w=w)) / 2
T = np.zeros((N, N, N))
for i, j, k in nodes:
    T[i, j, k] = w[i, j]
print("[gated]  programmable gains: I_j = sum_ik T_ijk a_i c_k   err = %.1e"
      % np.abs(diff - np.einsum("ijk,i,k->j", T, a, c)).max())
print("         T has %d nonzeros out of %d entries" % (np.count_nonzero(T), T.size))
