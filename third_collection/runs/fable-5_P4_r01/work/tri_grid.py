"""
Rachel's tri-grid: three wire families (a, b, c) in a triangular lattice.
Triple points satisfy j = i + k  ->  native convolution hardware.

Part 1: geometry rendering (echoing the sketch, highlighter colors included)
Part 2: ideal gated tri-grid -> exact convolution
Part 3: full Kirchhoff nodal analysis with finite wire resistance (non-ideal)
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------- parameters ----------------
N = 16          # a-lines (signal x)
M = 16          # c-lines (kernel h)
J = N + M - 1   # b-lines (output) -- exactly convolution length!

x = np.convolve(rng.standard_normal(N), np.ones(4)/4, mode="same")  # smooth-ish signal
t = np.arange(M)
h = np.exp(-0.5*((t-5)/1.5)**2) - 0.6*np.exp(-0.5*((t-9)/2.5)**2)   # DoG kernel

G0   = 1.0     # baseline device conductance (normalized units)
beta = 0.05    # gate transconductance dG/dVc

# ---------------- Part 2: ideal gated tri-grid ----------------
# Device at node (i,k): conductance G0 + beta*h[k], connects a_i -> b_{i+k}
# b-lines held at virtual ground; gates (c-lines) draw no DC current.
I = np.zeros(J)
for i in range(N):
    for k in range(M):
        I[i+k] += (G0 + beta*h[k]) * x[i]

baseline = G0 * np.convolve(x, np.ones(M))      # known, removable (or use differential pair)
recovered = (I - baseline) / beta
target = np.convolve(x, h)
err_ideal = np.max(np.abs(recovered - target)) / np.max(np.abs(target))
print(f"[ideal]      max relative error vs np.convolve: {err_ideal:.2e}")

# Differential-pair version: two grids gated with +h and -h, subtract currents.
Ip = np.zeros(J); Im = np.zeros(J)
for i in range(N):
    for k in range(M):
        Ip[i+k] += (G0 + beta*h[k]) * x[i]
        Im[i+k] += (G0 - beta*h[k]) * x[i]
rec_diff = (Ip - Im) / (2*beta)
err_diff = np.max(np.abs(rec_diff - target)) / np.max(np.abs(target))
print(f"[differential] max relative error (no baseline needed): {err_diff:.2e}")

# ---------------- Part 3: full KCL with wire resistance ----------------
# Now solve the real circuit: each b-line is a chain of wire segments with
# resistance r_w between adjacent taps, ending in a transimpedance (virtual
# ground) at the far end. Devices inject current at interior b-nodes.
r_w = 2e-3   # wire segment resistance / G0 units (realistic-ish ratio)

def solve_bline(j, sign=+1):
    """Nodes along b-line j: taps where devices (i, k=j-i) attach, then amp."""
    taps = [(i, j-i) for i in range(N) if 0 <= j-i < M]
    n = len(taps)
    if n == 0: return 0.0
    g_dev = np.array([G0 + sign*beta*h[k] for (_, k) in taps])
    v_a   = np.array([x[i] for (i, _) in taps])
    gw = 1.0 / r_w
    # Unknowns: tap voltages u_0..u_{n-1}; amp holds node n at 0 V after one more segment.
    A = np.zeros((n, n)); b = np.zeros(n)
    for m in range(n):
        A[m, m] += g_dev[m];  b[m] += g_dev[m] * v_a[m]   # device leg
        if m > 0:     A[m, m] += gw; A[m, m-1] -= gw       # wire left
        if m < n - 1: A[m, m] += gw; A[m, m+1] -= gw       # wire right
        else:         A[m, m] += gw                        # last segment into virtual gnd
    u = np.linalg.solve(A, b)
    return (u[-1] - 0.0) / r_w   # current into the amp

for r_w in (2e-3, 5e-4, 1e-4):
    I_real_p = np.array([solve_bline(j, +1) for j in range(J)])
    I_real_m = np.array([solve_bline(j, -1) for j in range(J)])
    rec_real = (I_real_p - I_real_m) / (2*beta)  # differential: baseline cancels in hardware
    err_real = np.max(np.abs(rec_real - target)) / np.max(np.abs(target))
    print(f"[KCL differential, r_wire={r_w:g}] max relative error: {err_real:.2e}")

# ---------------- figure ----------------
fig = plt.figure(figsize=(13, 9))
gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])

# Panel A: the tri-grid, rendered like the sketch (a=green, b=gold, c=red)
axA = fig.add_subplot(gs[0, :])
nA, nC = 6, 6
def pos(i, k): return (i - k, (i + k) * 0.75)
for i in range(nA):   # a-lines (constant i)
    P = np.array([pos(i, k) for k in (-0.5, nC - 0.5)])
    axA.plot(P[:,0], P[:,1], color="#58b84d", lw=5, alpha=.55, zorder=1)
for k in range(nC):   # c-lines (constant k)
    P = np.array([pos(i, k) for i in (-0.5, nA - 0.5)])
    axA.plot(P[:,0], P[:,1], color="#f2607a", lw=5, alpha=.55, zorder=1)
for j in range(nA + nC - 1):  # b-lines (constant i+k): horizontal!
    pts = [pos(i, j-i) for i in range(nA) if 0 <= j-i < nC]
    if len(pts) < 1: continue
    xs = [p[0] for p in pts]; y = pts[0][1]
    axA.plot([min(xs)-0.9, max(xs)+0.9], [y, y], color="#e6c229", lw=5, alpha=.8, zorder=0)
    axA.text(max(xs)+1.05, y, f"$b_{{{j}}}$", va="center", fontsize=9, color="#8a7414")
for i in range(nA):
    for k in range(nC):
        px, py = pos(i, k)
        axA.plot(px, py, "ko", ms=6, zorder=3)
axA.text(pos(0,nC-0.4)[0]-1.2, pos(0,nC-0.4)[1], "$a_i$ (signal $x$)", color="#2e7d32", fontsize=11)
axA.text(pos(nA-0.2,0)[0]+0.3, pos(nA-0.2,0)[1]+0.4, "$c_k$ (kernel $h$, gates)", color="#c2185b", fontsize=11)
axA.set_title("Tri-grid: every triple point obeys  j = i + k   →  b-lines ARE the matrix diagonals  →  convolution is the native operation")
axA.set_aspect("equal"); axA.axis("off")

# Panel B: inputs
axB = fig.add_subplot(gs[1, 0])
axB.stem(np.arange(N), x, linefmt="#2e7d32", markerfmt="o", basefmt="k-", label="x on a-lines")
axB.stem(np.arange(M)+0.25, h, linefmt="#c2185b", markerfmt="s", basefmt="k-", label="h on c-lines (gates)")
axB.legend(); axB.set_title("Two LIVE voltage inputs (no reprogramming)"); axB.set_xlabel("line index")

# Panel C: output
axC = fig.add_subplot(gs[1, 1])
axC.plot(target, "k-", lw=2, label="np.convolve(x, h)")
axC.plot(rec_diff, "o", color="#e6c229", mec="k", label=f"ideal differential (err {err_diff:.0e})")
axC.plot(rec_real, "x", color="#c2185b", ms=8, mew=2, label=f"KCL w/ wire R (err {err_real:.0e})")
axC.legend(); axC.set_title("Analog output currents = convolution"); axC.set_xlabel("b-line index j")

fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/tri_grid_demo.png", dpi=140)
print("saved tri_grid_demo.png")
