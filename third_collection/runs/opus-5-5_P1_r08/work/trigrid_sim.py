"""
Tri-grid (triangular-lattice) crossbar: what does it compute?

Geometry read off the sketch:
  a_i : red lines (down-right), i = 0..4
  b_j : yellow horizontal lines, j = 0..4
  c_k : green lines (up-right), k = 0..4
  Junction R_ij sits where a_i and b_j cross; the green line through it is
  k = i - j + 2 (c0 passes R02,R13,R24; c2 passes R00,R11,R22,R33,R44; ...).
  The shaded hexagon is exactly the set |i - j| <= 2  -> 19 triple junctions.

Two candidate junction physics:
  (1) passive: three 2-terminal memristors from a, b, c to a shared node (star)
  (2) gated:   a 3-terminal cell (memtransistor / FeFET / ECRAM-like),
               channel between a_i and b_j, gate on c_k (triode regime)
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print(f"triple junctions in hexagon: {len(pts)}")

# ---------------------------------------------------------------- (1) passive
ga, gb, gc = (rng.uniform(0.2, 1.0, len(pts)) for _ in range(3))

def passive_Ib(x, y):
    """a driven by x, c driven by y, b lines at virtual ground -> currents on b."""
    Ib = np.zeros(N)
    for p, (i, j, k) in enumerate(pts):
        vnode = (ga[p] * x[i] + gc[p] * y[k]) / (ga[p] + gb[p] + gc[p])
        Ib[j] += gb[p] * vnode
    return Ib

x, y = rng.normal(size=N), rng.normal(size=N)
sup_err = np.abs(passive_Ib(x, y) - passive_Ib(x, 0 * y) - passive_Ib(0 * x, y)).max()
print(f"passive star cells: superposition error = {sup_err:.2e}  (=> purely linear, no x*y terms)")

# Star == delta (Y-Delta): equivalent pairwise conductances
G_ab = ga * gb / (ga + gb + gc)
print("passive cell is equivalent to three pairwise conductances, e.g. G_ab =", np.round(G_ab[:3], 3), "...")

# ---------------------------------------------------------------- (2) gated
K = np.ones(len(pts))          # uniform programmed channel strength
VT = 0.4

def gated_Ib(x, y):
    """drain voltage x on a, gate V_T + y on c, b at virtual ground (triode)."""
    Ib = np.zeros(N)
    for p, (i, j, k) in enumerate(pts):
        vov, vds = y[k], x[i]                  # overdrive, drain-source
        Ib[j] += K[p] * (vov * vds - 0.5 * vds**2)
    return Ib

x = rng.uniform(-0.05, 0.05, N)   # small V_ds keeps triode linear-ish
y = rng.uniform(0.0, 1.0, N)      # gate overdrive >= 0
raw = gated_Ib(x, y)
diff = 0.5 * (gated_Ib(x, y) - gated_Ib(-x, y))   # differential read kills x^2 term

target = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N)
                   for j in range(N)])
print("gated, differential read :", np.round(diff, 5))
print("sum_i x_i y_(i-j+2)      :", np.round(target, 5))
print("np.correlate(x,y,'same') :", np.round(np.correlate(x, y, mode="same"), 5))
print("conv w/ c lines relabeled:", np.round(np.convolve(x, y, mode="same"), 5),
      "vs device:", np.round(0.5 * (gated_Ib(x, y[::-1]) - gated_Ib(-x, y[::-1])), 5))
print(f"max err vs correlation target: {np.abs(diff - target).max():.2e}")
print(f"single-ended error (x^2 term): {np.abs(raw - target).max():.2e}")

# Same check for many random draws, plus programmed (non-uniform) weights
K = rng.uniform(0.5, 1.5, len(pts))
W = np.zeros((N, N)); [W.__setitem__((i, j), K[p]) for p, (i, j, k) in enumerate(pts)]
d2 = 0.5 * (gated_Ib(x, y) - gated_Ib(-x, y))
t2 = np.array([sum(W[i, j] * x[i] * y[i - j + 2] for i in range(N) if abs(i - j) <= 2) for j in range(N)])
print(f"programmed weights W_ij: max err = {np.abs(d2 - t2).max():.2e}")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
s3 = np.sqrt(3) / 2
pos = lambda i, j: (i - 0.5 * j, s3 * j)
for i in range(N):
    js = [j for j in range(N) if abs(i - j) <= 2]
    xs, ys = zip(*[pos(i, j) for j in js]); ax[0].plot(xs, ys, color="tab:red", lw=3, alpha=.6)
for j in range(N):
    iss = [i for i in range(N) if abs(i - j) <= 2]
    xs, ys = zip(*[pos(i, j) for i in iss]); ax[0].plot(xs, ys, color="gold", lw=3, alpha=.8)
for k in range(N):
    q = [(i, j) for i, j, kk in pts if kk == k]
    xs, ys = zip(*[pos(i, j) for i, j in q]); ax[0].plot(xs, ys, color="tab:green", lw=3, alpha=.6)
for i, j, k in pts:
    px, py = pos(i, j)
    ax[0].plot(px, py, "ko", ms=5)
    ax[0].annotate(f"{i}{j}|c{k}", (px, py), xytext=(3, 4), textcoords="offset points", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Hexagon |i-j|<=2: junction (i,j) lies on c-line k=i-j+2\n(red=a, yellow=b, green=c)")

w = 0.35
ax[1].bar(np.arange(N) - w / 2, diff, w, label="simulated gated tri-grid (b-line currents)")
ax[1].bar(np.arange(N) + w / 2, target, w, label=r"$\sum_i x_i\,y_{i-j+2}$ (correlation, 'same')")
ax[1].set_xlabel("output line b_j"); ax[1].legend(fontsize=8)
ax[1].set_title("One analog step: correlation of two runtime vectors")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
