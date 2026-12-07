"""Sanity checks for the tri-grid idea.

1. Geometry: three wire families at 0/60/120 degrees. Where do they meet, and
   how are the three wire indices related at a triple point?
2. Two-terminal (memristor) devices between layers A-B and B-C, middle layer
   floating: does a nodal solve match  I = G_BC D^-1 G_AB V ?
3. Three-terminal (gate-tunable) devices at triple points: does the C family
   collect the convolution of the signals on A and B?
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- 1. geometry ----------
# Each family is a set of parallel lines n.p = k (unit spacing), k an integer.
ang = np.deg2rad([90, 210, 330])           # normals 120 deg apart -> lines at 0/60/120
nA, nB, nC = [np.array([np.cos(t), np.sin(t)]) for t in ang]

worst = 0.0
c_used = set()
for a in range(N):
    for b in range(N):
        p = np.linalg.solve(np.array([nA, nB]), np.array([a, b]))  # A_a meets B_b
        c = nC @ p                                                 # which C line?
        worst = max(worst, abs(c - round(c)), abs(c + a + b))
        c_used.add(round(c))
print("1. geometry")
print(f"   every A-B crossing sits on a C line with c = -(a+b); max error {worst:.1e}")
print(f"   N={N} A-lines x N={N} B-lines -> {N*N} triple points, "
      f"touching {len(c_used)} C-lines (2N-1 = {2*N-1})")

# ---------- 2. stacked two-terminal devices, floating middle layer ----------
G_AB = rng.uniform(1e-6, 1e-4, (N, N))      # siemens, A_i to B_k
G_BC = rng.uniform(1e-6, 1e-4, (N, N))      # B_k to C_j
V = rng.uniform(-0.2, 0.2, N)               # A driven, C at virtual ground

# brute-force nodal analysis: unknowns are the floating B voltages
L = np.diag(G_AB.sum(0) + G_BC.sum(1))      # B nodes only couple via A and C
U = np.linalg.solve(L, G_AB.T @ V)
I_C = G_BC.T @ U

D = G_AB.sum(0) + G_BC.sum(1)
I_formula = G_BC.T @ ((G_AB.T @ V) / D)
W_eff = G_BC.T @ np.diag(1 / D) @ G_AB.T
print("2. floating middle layer")
print(f"   nodal solve vs G_BC D^-1 G_AB V: max diff {abs(I_C - I_formula).max():.1e}")
print(f"   B voltages are convex averages: min/max U = {U.min():.3f}/{U.max():.3f} "
      f"within V range {V.min():.3f}/{V.max():.3f}")
for r in (1, 2, 3):                         # use only r middle wires
    Wr = G_BC[:r].T @ np.diag(1 / (G_AB[:, :r].sum(0) + G_BC[:r].sum(1))) @ G_AB[:, :r].T
    print(f"   {r} middle wire(s) -> effective matrix rank {np.linalg.matrix_rank(Wr)}")

# ---------- 3. three-terminal devices at triple points ----------
# Device at (a,b): gate on A_a, drain on B_b, source on C line (virtual ground).
# Triode model: I = k [ (Vg - Vt) Vd - Vd^2/2 ]
k, Vt = 1e-4, 0.5
x = rng.uniform(0, 0.5, N)                  # signal on A (as gate overdrive)
y = rng.uniform(0, 0.05, N)                 # signal on B (small drain bias)
w = np.ones((N, N))                         # per-device programmable weight

def c_currents(x, y, w, ideal=False):
    out = np.zeros(2 * N - 1)
    for a in range(N):
        for b in range(N):
            Vg, Vd = Vt + x[a], y[b]
            i = k * w[a, b] * ((Vg - Vt) * Vd - (0 if ideal else Vd**2 / 2))
            out[a + b] += i                 # geometry routes it to C_{a+b}
    return out

ideal = c_currents(x, y, w, ideal=True)
print("3. three-terminal devices")
print(f"   ideal device vs k*np.convolve(x,y): max diff "
      f"{abs(ideal - k * np.convolve(x, y)).max():.1e}")
real = c_currents(x, y, w)
err = abs(real - ideal).max() / abs(ideal).max()
print(f"   with the triode Vd^2/2 term: {100*err:.1f}% error (depends only on y -> "
      "subtractable)")
corr = real + k * np.convolve(np.ones(N), y**2 / 2)
print(f"   after subtracting that known offset: max diff "
      f"{abs(corr - ideal).max():.1e}")
w2 = rng.uniform(0.2, 1, (N, N))
gen = c_currents(x, y, w2, ideal=True)
ref = np.array([sum(w2[a, c - a] * x[a] * y[c - a] for a in range(N) if 0 <= c - a < N)
                for c in range(2 * N - 1)])
print(f"   programmable weights: out_c = sum_(a+b=c) w_ab x_a y_b, diff "
      f"{abs(gen - k * ref).max():.1e}")
print(f"   stored numbers: {N*N} (a full 3-index tensor would need {N**3})")
