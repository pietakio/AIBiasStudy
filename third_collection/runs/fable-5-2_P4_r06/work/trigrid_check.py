"""Sanity checks for the tri-grid idea (Rachel's labelling: R_ij at a_i x b_j, 5 wires per family)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 0. Incidence: which c wire passes through node (a_i, b_j)?  From the drawing: k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), "of", N * N, "a-b crossings")
for k in range(N):
    print(f"  c{k} passes through:", [f"R{i}{j}" for (i, j, kk) in nodes if kk == k])

# --- 1. Three-terminal element (triode FET: gate=a, drain=b, source=c held at virtual ground)
#     I = beta*[(Vg - Vt)*Vd - Vd^2/2]   (valid both signs of Vd while the channel stays on)
beta, Vt = 1.0, 0.5
x = rng.uniform(0.0, 1.0, N)          # signal on a (applied as gate overdrive: Vg = Vt + 1 + x, see below)
y = rng.uniform(-0.2, 0.2, N)         # signal on b (small drain voltages)

def Ic(Va, Vb):
    out = np.zeros(N)
    for i, j, k in nodes:
        out[k] += beta * ((Va[i] - Vt) * Vb[j] - Vb[j] ** 2 / 2)
    return out

Va = Vt + x
single = Ic(Va, y)
diff = (Ic(Va, y) - Ic(Va, -y)) / 2            # differential drive on b cancels the Vd^2 term
ideal = np.array([sum(x[i] * y[j] for i, j, kk in nodes if kk == k) for k in range(N)])
full = np.correlate(x, y, mode="full")          # lags -(N-1)..(N-1); lag = i - j
lags = np.arange(-(N - 1), N)
ref = np.array([full[lags == (k - 2)][0] for k in range(N)])
print("\ncross-correlation check (lags -2..2)")
print("  numpy.correlate       :", np.round(ref, 5))
print("  tri-grid, ideal mult. :", np.round(ideal, 5))
print("  tri-grid, differential:", np.round(diff, 5))
print("  tri-grid, single-ended:", np.round(single, 5), " <- Vb^2 error visible")

# --- 2. Two-terminal linear devices, middle layer b floating: nodal solve vs Schur-complement formula
Gab = rng.uniform(0.1, 1, (N, N)); Gbc = rng.uniform(0.1, 1, (N, N)); Gac = rng.uniform(0.1, 1, (N, N))
n = 3 * N
L = np.zeros((n, n))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(i, N + j, Gab[i, j]); add(N + i, 2 * N + j, Gbc[i, j]); add(i, 2 * N + j, Gac[i, j])
Va = rng.uniform(-1, 1, N)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)    # c clamped at 0, b floating (zero net current)
V = np.concatenate([Va, Vb, np.zeros(N)])
I_c = -(L @ V)[c]                               # current delivered into the c clamps
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nfloating-b check: max |nodal - (Gca + Gcb Db^-1 Gba) Va| =", np.abs(I_c - Geff @ Va).max())
W = np.linalg.inv(Db) @ Gab.T
print("  b voltages are weighted averages: row sums of Db^-1 Gba <= 1 :", np.round(W.sum(1), 3))
