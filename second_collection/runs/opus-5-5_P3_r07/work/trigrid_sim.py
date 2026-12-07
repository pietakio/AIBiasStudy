"""
Tri-grid (triangular-lattice) memristor array -- quick exploratory simulator.

Geometry read from Rachel's sketch:
  A-lines (red, Va0..Va4), B-lines (yellow, Vb0..Vb4), C-lines (green, Vc0..Vc4).
  A triple point (all three lines meet) exists where  c = a - b + 2,
  i.e. |a - b| <= 2  -> the shaded hexagon with 3+4+5+4+3 = 19 nodes.

Part 1: passive two-terminal memristors (a "delta" of 3 devices per node)
        -> plain nodal analysis, everything stays linear.
Part 2: an "active" multiplying cell (1T1R, A drives the gate as a pulse width,
        B drives the memristor with a voltage, C collects charge)
        -> C lines compute a windowed cross-correlation of the A and B inputs.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N, OFF = 5, 2

nodes = [(a, b, a - b + OFF) for b in range(N) for a in range(N) if 0 <= a - b + OFF < N]
print(f"triple points: {len(nodes)} (vs N^2={N*N} for a square crossbar, N^3={N**3} for a full 3-tensor)")

# ---------------------------------------------------------------- Part 1
# line indices in one global vector: A -> 0..4, B -> 5..9, C -> 10..14
iA = lambda a: a
iB = lambda b: N + b
iC = lambda c: 2 * N + c
M = 3 * N

gAB = np.zeros((N, N)); gBC = np.zeros((N, N)); gAC = np.zeros((N, N))
L = np.zeros((M, M))  # conductance Laplacian of the whole network


def add(i, j, g):
    L[i, i] += g; L[j, j] += g; L[i, j] -= g; L[j, i] -= g


for a, b, c in nodes:
    g1, g2, g3 = rng.uniform(1e-6, 1e-4, 3)  # siemens, typical-ish RRAM range
    gAB[a, b] = g1; gBC[b, c] = g2; gAC[a, c] = g3
    add(iA(a), iB(b), g1); add(iB(b), iC(c), g2); add(iA(a), iC(c), g3)

print("\nNetwork Laplacian symmetric (reciprocity)?", np.allclose(L, L.T))
blocks = {(0, 0): "AA", (1, 1): "BB", (2, 2): "CC"}
print("Same-family couplings zero (tripartite graph)?",
      all(np.allclose(L[k*N:(k+1)*N, k*N:(k+1)*N] - np.diag(np.diag(L[k*N:(k+1)*N, k*N:(k+1)*N])), 0)
          for k in range(3)))

VA = rng.uniform(0, 0.2, N)  # read voltages on A lines

# Mode 1: drive A, hold B and C at virtual ground -> two ordinary crossbars side by side
V = np.zeros(M); V[:N] = VA
I = L @ V                    # current *into* each line from its source
IB_sim, IC_sim = -I[N:2*N], -I[2*N:]
print("\nMode 1 (drive A, sense B & C):")
print("  I_B == gAB^T V_A ?", np.allclose(IB_sim, gAB.T @ VA))
print("  I_C == gAC^T V_A ?", np.allclose(IC_sim, gAC.T @ VA))

# Mode 2: drive A, sense C, leave B FLOATING -> Schur complement ("hidden layer")
drv = list(range(N)) + list(range(2*N, 3*N))   # A and C are voltage-pinned
flt = list(range(N, 2*N))                       # B floats
Lff = L[np.ix_(flt, flt)]; Lfd = L[np.ix_(flt, drv)]
Vd = np.concatenate([VA, np.zeros(N)])
Vf = -np.linalg.solve(Lff, Lfd @ Vd)            # KCL on floating B lines
Vfull = np.zeros(M); Vfull[drv] = Vd; Vfull[flt] = Vf
IC_float = -(L @ Vfull)[2*N:]
DB = np.diag(gAB.sum(0) + gBC.sum(1))
G_eff = gAC + gAB @ np.linalg.inv(DB) @ gBC     # direct path + two-hop path via B
print("\nMode 2 (drive A, B floating, sense C):")
print("  floating B voltages:", np.round(Vf, 4))
print("  I_C == (gAC + gAB D_B^-1 gBC)^T V_A ?", np.allclose(IC_float, G_eff.T @ VA))
print("  -> still ONE fixed linear map; the 'hidden' B layer collapses (no nonlinearity).")

# ---------------------------------------------------------------- Part 2
# Active cell: A line = transistor gate, opened for time t_a ∝ x_a (pulse width);
# B line = read voltage ∝ y_b through memristor G_ab; C line integrates charge.
#   Q_c = sum_{a-b = c-2} G_ab * y_b * t_a      (bilinear in the two *live* inputs)
x = rng.uniform(0, 1, N)          # input vector 1 (as pulse widths)
y = rng.uniform(0, 1, N)          # input vector 2 (as voltages)
G0 = 50e-6; T = 1e-6; Vr = 0.2

def trigrid_active(x, y, G):
    Q = np.zeros(N)
    for a, b, c in nodes:
        Q[c] += G[a, b] * (Vr * y[b]) * (T * x[a])
    return Q

Q = trigrid_active(x, y, np.full((N, N), G0))
lagcorr = np.array([sum(x[a] * y[a - k] for a in range(N) if 0 <= a - k < N) for k in range(-2, 3)])
full = np.correlate(x, y, mode="full")   # lags -(N-1)..(N-1)
print("\nPart 2 (active cells, uniform G):")
print("  Q_c / (G0 Vr T)          :", np.round(Q / (G0 * Vr * T), 6))
print("  cross-corr lags -2..+2    :", np.round(lagcorr, 6))
print("  numpy.correlate (central) :", np.round(full[N-1-2:N-1+3], 6))
print("  match?", np.allclose(Q / (G0 * Vr * T), lagcorr) and np.allclose(lagcorr, full[N-1-2:N-1+3]))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
s3 = np.sqrt(3)
pos = lambda a, b: (a - 0.5 * b, b * s3 / 2)   # (a,b) -> triangular lattice coords
for k in range(N):
    p0, p1 = pos(k, -0.6), pos(k, N - 0.4)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="tab:red", lw=1.5, alpha=.7)
    p0, p1 = pos(-0.6 + k * 0, k), pos(N - 0.4, k)
    ax[0].plot([pos(-0.6, k)[0], pos(N - 0.4, k)[0]], [k * s3/2] * 2, color="gold", lw=2, alpha=.9)
for c in range(N):  # c = a - b + 2  ->  a = b + c - 2
    p0, p1 = pos(c - 2 - 0.6, -0.6), pos(c - 2 + N - 0.4, N - 0.4)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="tab:green", lw=1.5, alpha=.7)
for a, b, c in nodes:
    px, py = pos(a, b)
    ax[0].plot(px, py, "ko", ms=5)
    ax[0].annotate(f"{a}{b}", (px, py), textcoords="offset points", xytext=(4, 4), fontsize=7)
ax[0].set_title("Tri-grid: 19 triple points where c = a − b + 2\n(red A, yellow B, green C)")
ax[0].set_aspect("equal"); ax[0].axis("off")

lags = np.arange(-(N-1), N)
ax[1].bar(lags, full, color="lightgray", label="full cross-correlation (numpy)")
ax[1].bar(np.arange(-2, 3), Q / (G0 * Vr * T), width=0.5, color="tab:green",
          label="tri-grid C-line outputs (5 lines)")
ax[1].set_xlabel("lag k  (C line c = k + 2)"); ax[1].set_ylabel("value")
ax[1].set_title("Active tri-grid: C lines read out the\ncentral lags of corr(x, y) in one shot")
ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid_results.png", dpi=130)
print("\nsaved trigrid_results.png")
