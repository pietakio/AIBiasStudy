"""
Tri-grid memristor array: quick exploration.

Geometry: three wire families A, B, C at 0/60/120 degrees on a triangular lattice.
With lattice coords (a, b): A-lines are b = i, B-lines are a = j, C-lines are a + b = k.
So a triple junction exists exactly where k = i + j.  -> only O(N^2) junctions, not N^3.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N = 12  # lines per family

# ---------- 1. geometry: count triple points ----------
pts = [(i, j, i + j) for i in range(N) for j in range(N) if i + j < N]
print(f"N={N} lines/family -> {len(pts)} triple points (N(N+1)/2 = {N*(N+1)//2}), "
      f"vs N^3 = {N**3} entries a full 3-tensor would need")

# ---------- 2. passive (two-terminal) junctions: still purely linear ----------
# Each junction = delta of 3 memristors (any Y of resistors is delta-equivalent).
# Drive A and B with voltages, hold C at virtual ground, read C currents.
gCA = {p: rng.uniform(1e-6, 1e-4) for p in pts}
gCB = {p: rng.uniform(1e-6, 1e-4) for p in pts}

def passive_out(VA, VB):
    I = np.zeros(N)
    for (i, j, k) in pts:
        I[k] += gCA[(i, j, k)] * VA[i] + gCB[(i, j, k)] * VB[j]
    return I

x1, y1, x2, y2 = (rng.normal(size=N) for _ in range(4))
lhs = passive_out(x1 + x2, y1 + y2)
rhs = passive_out(x1, y1) + passive_out(x2, y2)
print("passive superposition error:", np.max(np.abs(lhs - rhs)))  # ~1e-20: linear
# No x_i * y_j cross terms at all -> output = W1 x + W2 y (two MVMs summed)

# ---------- 3. three-terminal junctions (memtransistor-like) ----------
# A-line acts as gate, channel runs B -> C. Conductance g = g0 + beta*w*V_gate,
# with a soft saturation to mimic a real device.
g0, beta, Vsat = 5e-5, 4e-5, 1.0
w = {p: 1.0 for p in pts}  # uniform weights -> should give plain convolution

def active_out(x, y, sat=True):
    I = np.zeros(N)
    for (i, j, k) in pts:
        vg = Vsat * np.tanh(x[i] / Vsat) if sat else x[i]
        g = g0 + beta * w[(i, j, k)] * vg
        I[k] += g * y[j]
    return I

x = rng.uniform(-0.3, 0.3, N)
y = rng.uniform(-0.3, 0.3, N)
# subtract the gate-independent baseline (second read with gate at 0)
raw = active_out(x, y) - active_out(np.zeros(N), y)
est = raw / beta
true = np.convolve(x, y)[:N]  # z_k = sum_{i+j=k} x_i y_j
print("convolution rel. error (ideal device):",
      np.linalg.norm(active_out(x, y, sat=False) - active_out(0 * x, y, sat=False)
                     - beta * true) / np.linalg.norm(beta * true))
print("convolution rel. error (saturating device):",
      np.linalg.norm(est - true) / np.linalg.norm(true))

# ---------- plots ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
s3 = np.sqrt(3) / 2
for (i, j, k) in pts:
    X, Y = j + 0.5 * i, s3 * i
    ax[0].plot(X, Y, "o", color="purple", ms=4)
for i in range(N):  # A lines (horizontal)
    ax[0].plot([0.5 * i, 0.5 * i + (N - 1 - i)], [s3 * i] * 2, color="tab:red", lw=0.8)
for j in range(N):  # B lines (60 deg)
    ax[0].plot([j, j + 0.5 * (N - 1 - j)], [0, s3 * (N - 1 - j)], color="tab:blue", lw=0.8)
for k in range(N):  # C lines (120 deg): points with i+j=k
    ax[0].plot([k, 0.5 * k], [0, s3 * k], color="tab:green", lw=0.8)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: A (red), B (blue), C (green)\njunctions only where k = i + j")

ax[1].plot(true, "k-o", label="exact  x * y  (convolution)")
ax[1].plot(est, "m--s", label="tri-grid w/ gated junctions")
ax[1].set_xlabel("output line k (C family)"); ax[1].legend()
ax[1].set_title("One-shot analog convolution from the k = i + j geometry")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
