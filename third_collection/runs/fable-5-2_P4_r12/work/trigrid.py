"""
Tri-grid crossbar: three wire families (a, b, c) on a triangular lattice.
Indexing follows Rachel's drawing: vertex R_ij sits where a_i meets b_j,
and the c wire through it is c_k with k = i - j + 2  (hexagon: |i - j| <= 2).

Test 1: linear case. Three two-terminal memristors (a delta) at every vertex.
        Float the b layer, drive a, hold c at virtual ground.
        Compare a brute-force nodal (KCL) solve with the Schur-complement formula.

Test 2: gated case. One three-terminal device per vertex (square-law FET in
        triode: gate = a, drain = b, source = c at virtual ground).
        Compare c-wire currents with the weighted cross-correlation
        I_c[k] = sum_{i-j=k-2} W_ij a_i b_j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
OFF = 2
verts = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if abs(i - j) <= OFF]
print(f"vertices in hexagon: {len(verts)}  (of {N*N} a-b crossings)")

# ---------------------------------------------------------------- Test 1
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# full 15-node Laplacian, node order a0..a4, b0..b4, c0..c4
L = np.zeros((3 * N, 3 * N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in verts:
    stamp(i, N + j, Gab[i, j]); stamp(N + j, 2 * N + k, Gbc[j, k]); stamp(i, 2 * N + k, Gac[i, k])

Va = rng.uniform(-1, 1, N)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL on floating b wires (Vc = 0)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_nodal = -(L @ V)[C]                                # current flowing INTO the c virtual grounds

Db = np.diag(Gab.sum(0) + Gbc.sum(1))                 # total conductance hanging on each b wire
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T      # skip term + (matrix product through b)
print("\nTest 1  linear delta, b floating")
print("  nodal solve :", np.round(Ic_nodal, 5))
print("  Schur form  :", np.round(Geff @ Va, 5))
print("  max |diff|  :", np.abs(Ic_nodal - Geff @ Va).max())
print("  b voltages are weighted averages of neighbours:",
      np.allclose(Vb, np.linalg.inv(Db) @ (Gab.T @ Va)))

# ---------------------------------------------------------------- Test 2
W = np.zeros((N, N))
for i, j, k in verts:
    W[i, j] = rng.uniform(0.5, 1.5)
VT = 0.5

THETA = 0.2   # mobility-degradation coefficient (1/V); 0 gives the textbook square law
def fet(Vg, Vd, beta):
    """FET in triode, source at 0 V: square law with mobility degradation"""
    return beta / (1 + THETA * (Vg - VT)) * ((Vg - VT) * Vd - 0.5 * Vd ** 2)

def c_currents(Va, Vb, W):
    I = np.zeros(N)
    for i, j, k in verts:
        I[k] += fet(Va[i], Vb[j], W[i, j])
    return I

def ideal(a, b, W):
    I = np.zeros(N)
    for i, j, k in verts:
        I[k] += W[i, j] * a[i] * b[j]
    return I

a = rng.uniform(-1, 1, N); b = rng.uniform(-1, 1, N)
bias = VT + 1.0                                        # gate bias keeping every FET on
amps = np.logspace(-3, -0.3, 12)
def gain(W):   # small-signal slope d2I/dVg dVd at the bias point, used to calibrate the readout
    return 1.0 / (1 + THETA * (bias - VT)) ** 2
err_raw, err_single, err_diff = [], [], []
for s in amps:
    tgt = ideal(0.5 * a, s * b, W) * gain(W)
    Iraw = c_currents(bias + 0.5 * a, s * b, W)
    err_raw.append(np.abs(Iraw - tgt).max() / np.abs(tgt).max())
    # single-ended: gate = bias + a/2, and subtract a 'gate at bias' reference run
    Ise = c_currents(bias + 0.5 * a, s * b, W) - c_currents(bias + 0 * a, s * b, W)
    # fully differential: 4 runs (or 4 sub-arrays), (+a,+b) - (-a,+b) - (+a,-b) + (-a,-b)
    Id = (c_currents(bias + 0.5 * a,  s * b, W) - c_currents(bias - 0.5 * a,  s * b, W)
        - c_currents(bias + 0.5 * a, -s * b, W) + c_currents(bias - 0.5 * a, -s * b, W)) / 4
    err_single.append(np.abs(Ise - tgt).max() / np.abs(tgt).max())
    err_diff.append(np.abs(Id - tgt).max() / np.abs(tgt).max())

print("\nTest 2  gated vertex devices (square-law FET), weighted cross-correlation on c wires")
print("  ideal  (drain amp 0.1):", np.round(ideal(0.5 * a, 0.1 * b, W) * gain(W), 5))
print("  device (raw)          :", np.round(c_currents(bias + 0.5 * a, 0.1 * b, W), 5))
print("  device (single-ended) :", np.round(c_currents(bias + 0.5 * a, 0.1 * b, W)
                                             - c_currents(bias + 0 * a, 0.1 * b, W), 5))
print("  rel. error raw,          amp 1e-3 .. 0.5:", f"{err_raw[0]:.1e} .. {err_raw[-1]:.1e}")
print("  rel. error single-ended, amp 1e-3 .. 0.5:", f"{err_single[0]:.1e} .. {err_single[-1]:.1e}")
print("  rel. error differential, amp 1e-3 .. 0.5:", f"{err_diff[0]:.1e} .. {err_diff[-1]:.1e}")

# uniform weights -> plain cross-correlation, compare with numpy
W1 = (W > 0).astype(float)
full = np.correlate(a, b, mode="full")                 # lags -(N-1) .. (N-1)
print("\n  uniform weights vs np.correlate, lags -2..+2:",
      np.allclose(ideal(a, b, W1), full[(N - 1) - OFF:(N - 1) + OFF + 1]))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
cm = plt.cm.viridis(np.linspace(0.05, 0.95, N))
e_b = np.array([1.0, 0.0]); e_a = np.array([0.5, -np.sqrt(3) / 2])   # a slopes down-right, b horizontal
def xy(i, j):   # position of vertex R_ij, matching the sketch's orientation
    return np.array([i - 0.5 * j, j * np.sqrt(3) / 2])
for i, j, k in verts:
    p = xy(i, j)
    ax[0].scatter(*p, s=420, color=cm[k], zorder=3, edgecolor="k")
    ax[0].text(*p, f"{i}{j}", ha="center", va="center", color="w", fontsize=9, zorder=4, weight="bold")
for k in range(N):
    pts = np.array([xy(i, j) for i, j, kk in verts if kk == k])
    d = (pts[-1] - pts[0]) / np.linalg.norm(pts[-1] - pts[0])
    ax[0].plot(*np.array([pts[0] - 0.7 * d, pts[-1] + 0.7 * d]).T, color=cm[k], lw=3, zorder=1)
    ax[0].text(*(pts[0] - 1.0 * d), f"c{k}\nlag {k-OFF:+d}", ha="center", va="center", fontsize=9, color=cm[k])
for j in range(N):
    pts = np.array([xy(i, jj) for i, jj, _ in verts if jj == j])
    ax[0].plot([pts[:, 0].min() - 0.6, pts[:, 0].max() + 0.6], [pts[0, 1]] * 2, color="goldenrod", lw=1.5, zorder=0)
    ax[0].text(pts[:, 0].max() + 0.85, pts[0, 1], f"b{j}", va="center", fontsize=9, color="goldenrod")
for i in range(N):
    pts = np.array([xy(ii, j) for ii, j, _ in verts if ii == i])
    lo, hi = pts[pts[:, 1].argmin()], pts[pts[:, 1].argmax()]
    d = (hi - lo) / np.linalg.norm(hi - lo)
    ax[0].plot(*np.array([lo - 0.6 * d, hi + 0.6 * d]).T, color="crimson", lw=1.5, zorder=0)
    ax[0].text(*(hi + 0.9 * d), f"a{i}", ha="center", fontsize=9, color="crimson")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Vertex R$_{ij}$ (label = ij), coloured by the c wire through it\n"
                "every c wire collects one lag  i − j = k − 2")

ax[1].loglog(amps, err_raw, "^-", label="raw c-wire current")
ax[1].loglog(amps, err_single, "o-", label="minus a reference run (gates at bias)")
ax[1].loglog(amps, err_diff, "s-", label="fully differential (±a, ±b)")
ax[1].set_xlabel("drain-signal amplitude on b wires  (V, with 1 V gate overdrive)")
ax[1].set_ylabel("max relative error vs ideal weighted correlation")
ax[1].set_title("FET at each vertex as the multiplier\n(square law + mobility degradation, θ = 0.2 /V)")
ax[1].grid(alpha=0.3, which="both"); ax[1].legend(loc="center right", bbox_to_anchor=(1.0, 0.62))
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid.png", dpi=130)
print("\nsaved trigrid.png")
