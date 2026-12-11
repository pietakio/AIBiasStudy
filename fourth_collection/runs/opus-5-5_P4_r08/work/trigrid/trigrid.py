"""
Tri-grid crossbar: three line families (a, b, c) on a triangular lattice.
Indexing taken from Richard's drawing:  node R_ij sits on line a_i and b_j,
and the c-line through it is  k = i - j + 2.   (checked against the sketch:
c0 passes R02,R13,R24 ; c2 passes R00,R11,R22,R33,R44 ; c4 passes R20,R31,R42)
"""
import numpy as np
from scipy.optimize import fsolve
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- geometry
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
double = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print(f"triple points: {len(triple)} (centred hexagonal number)")
print("a-b crossings with no c-line:", [f"R{i}{j}" for i, j in double])
for k in range(N):
    print(f"  c{k} passes", " ".join(f"R{i}{j}" for i, j, kk in triple if kk == k))

def correlate_on_grid(x, y, W=None):
    """c_k = sum_{i-j+2=k} W_ij x_i y_j  (the index structure of the lattice)"""
    W = np.ones((N, N)) if W is None else W
    out = np.zeros(N)
    for i, j, k in triple:
        out[k] += W[i, j] * x[i] * y[j]
    return out

# sanity: with W=1 it's the central 5 lags of the cross-correlation of x and y
x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
full = np.array([sum(x[i] * y[i - lag] for i in range(N) if 0 <= i - lag < N)
                 for lag in range(-(N - 1), N)])          # lag = i - j
print("\ngrid output   :", np.round(correlate_on_grid(x, y), 4))
print("np correlation:", np.round(full[N - 1 - 2:N - 1 + 3], 4), "(lags -2..2)")

# ------------------------------------------- 1) passive linear Y-junctions
# each node: conductances ga,gb,gc from a floating internal node to the 3 lines.
# c-lines held at virtual ground; measure current into each c-line.
ga, gb, gc = (rng.uniform(1, 10, (N, N)) * 1e-6 for _ in range(3))
def passive_Ic(Va, Vb):
    Ic = np.zeros(N)
    for i, j, k in triple:
        S = ga[i, j] + gb[i, j] + gc[i, j]
        Vn = (ga[i, j] * Va[i] + gb[i, j] * Vb[j]) / S
        Ic[k] += gc[i, j] * Vn
    return Ic
Va, Vb = rng.uniform(0, .3, N), rng.uniform(0, .3, N)
sup = passive_Ic(Va, Vb) - passive_Ic(Va, 0 * Vb) - passive_Ic(0 * Va, Vb)
print("\n[passive] superposition residual (0 => purely linear, no x*y term):",
      np.abs(sup).max())

# ------------------------------------- 2) memtransistor nodes (triode region)
# a-line = gate, b-line = drain, c-line = source at virtual ground.
# I = beta_ij * [(Vg - Vt) Vd - Vd^2/2]   -> product of the two inputs
Vt, Vread = 0.3, 0.05
beta = rng.uniform(0.5, 1.5, (N, N)) * 1e-4      # stored (programmable) weights
def triode_Ic(Vg, Vd):
    Ic = np.zeros(N)
    for i, j, k in triple:
        Ic[k] += beta[i, j] * ((Vg[i] - Vt) * Vd[j] - Vd[j] ** 2 / 2)
    return Ic
xg = rng.uniform(0, 1, N); yd = rng.uniform(0, 1, N)
Vg, Vd = Vt + 0.5 * xg, Vread * yd
ideal = correlate_on_grid(0.5 * xg, Vread * yd, beta)
single = triode_Ic(Vg, Vd)
# differential read: apply +Vd and -Vd, subtract -> Vd^2 term cancels exactly
diff = (triode_Ic(Vg, Vd) - triode_Ic(Vg, -Vd)) / 2
print("\n[memtransistor] rel. error single-ended :",
      np.abs(single - ideal).max() / np.abs(ideal).max())
print("[memtransistor] rel. error differential :",
      np.abs(diff - ideal).max() / np.abs(ideal).max())

# --------------------------- 3) resistor-star + diode: tropical (max-plus) conv
# node: Ra to a-line, Rb to b-line, diode node -> c-line; c-line has big pull-down.
# c_k should approach  max over nodes on c_k of the weighted average of Va, Vb.
Is, nVT, RL = 1e-14, 0.02585, 1e7
Ra = rng.uniform(1e3, 3e3, (N, N)); Rb = rng.uniform(1e3, 3e3, (N, N))
def diode(v): return Is * (np.exp(np.clip(v / nVT, -50, 60)) - 1)
def tropical_Vc(Va, Vb):
    # each c-line decouples: nested monotone 1-D solves (robust)
    from scipy.optimize import brentq
    Vc = np.zeros(N)
    for k in range(N):
        nodes = [(i, j) for i, j, kk in triple if kk == k]
        def node_I(i, j, vc):   # diode current out of node (i,j) for c-line at vc
            f = lambda vn: (Va[i]-vn)/Ra[i, j] + (Vb[j]-vn)/Rb[i, j] - diode(vn-vc)
            vn = brentq(f, -1, 3, xtol=1e-15)
            return diode(vn - vc)
        g = lambda vc: sum(node_I(i, j, vc) for i, j in nodes) - vc / RL
        Vc[k] = brentq(g, -1, 3, xtol=1e-15)
    return Vc
Va, Vb = rng.uniform(0.5, 1.5, N), rng.uniform(0.5, 1.5, N)
Vc = tropical_Vc(Va, Vb)
pred = np.full(N, -np.inf)
for i, j, k in triple:
    wa = Rb[i, j] / (Ra[i, j] + Rb[i, j])            # weight of Va in the average
    pred[k] = max(pred[k], wa * Va[i] + (1 - wa) * Vb[j])
print("\n[diode/tropical] simulated V_c:", np.round(Vc, 3))
print("[diode/tropical] max-plus pred:", np.round(pred, 3))
print("[diode/tropical] offset (diode drop):", np.round(pred - Vc, 3))

# -------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(7, 6))
s3 = np.sqrt(3) / 2
def pos(i, j):  # put the lattice on the page roughly like the sketch
    return np.array([i - 0.5 * j, s3 * j])
for i in range(N):
    p = np.array([pos(i, j) for j in (-.6, N - .4)]); ax.plot(*p.T, c='tab:red', lw=2, alpha=.6)
    ax.text(*pos(i, N - .2), f"a{i}", color='tab:red', ha='center')
for j in range(N):
    p = np.array([pos(i, j) for i in (-.6 + 0, N - .4)]); p[:, 0] += [0, 0]
    ax.plot(*np.array([pos(-.6 + .5 * j * 0, j), pos(N - .4, j)]).T, c='goldenrod', lw=2, alpha=.6)
    ax.text(*(pos(N - .2, j)), f"b{j}", color='goldenrod', va='center')
for k in range(N):
    pts = np.array([pos(i, j) for i, j, kk in triple if kk == k])
    d = np.array([.5, s3]) * .6
    ax.plot(*np.array([pts[0] - d, pts[-1] + d]).T, c='tab:green', lw=2, alpha=.6)
    ax.text(*(pts[0] - 1.25 * d), f"c{k}", color='tab:green', ha='center')
for i, j, k in triple:
    ax.plot(*pos(i, j), 'ko', ms=6); ax.text(*(pos(i, j) + [.06, .06]), f"R{i}{j}", fontsize=7)
for i, j in double:
    ax.plot(*pos(i, j), 'o', mfc='none', mec='gray', ms=6)
    ax.text(*(pos(i, j) + [.06, .06]), f"R{i}{j}", fontsize=7, color='gray')
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: filled = triple points (k = i − j + 2), hollow = a·b only")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
print("\nsaved trigrid_lattice.png")
