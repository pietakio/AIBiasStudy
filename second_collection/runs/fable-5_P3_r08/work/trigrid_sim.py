"""
Tri-grid memristor array — simulation of Rachel's triangular-grid idea.

Three wire families on a triangular lattice:
  a-lines (pink, index i), b-lines (yellow, index j), c-lines (green, index k)
Triple concurrency: a_i, b_j, c_k meet at one point iff i + j = k (with suitable indexing).

Experiments:
  1. Full nodal analysis of the tripartite resistive network (finite wire resistance,
     op-amp virtual grounds on b) -> check one-shot affine map  y = A^T x + B^T u.
  2. Frequency multiplexing: drive a-family at f1 and c-family at f2 simultaneously,
     lock-in demodulate the shared b-line outputs -> recover BOTH matrix-vector
     products at once on the same wires.
  3. Gated crosspoints (memtransistor mode): c-line k = i+j gates the a-b device
     -> geometry enforces index sum rule -> native correlation/convolution.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5                      # lines per driven family (matches the sketch)
M = 2 * N - 1              # c-lines needed for full coverage of the a-b grid

# conductances in mS-ish units (memristor range ~ 10 uS .. 1 mS)
A_cond = rng.uniform(0.01, 1.0, (N, N)) * 1e-3   # a_i -- b_j devices
B_cond = rng.uniform(0.01, 1.0, (M, N)) * 1e-3   # c_k -- b_j devices

x = rng.uniform(-0.2, 0.2, N)   # voltages on a-lines
u = rng.uniform(-0.2, 0.2, M)   # voltages on c-lines

# ---------------------------------------------------------------- Experiment 1
# Ideal target
y_ideal = A_cond.T @ x + B_cond.T @ u

# Full nodal analysis with wire segment resistance R_w per segment.
# Model: each b-line j is a chain of nodes (one per crossing: N a-crossings then
# M c-crossings), connected by wire resistance, terminated in a virtual ground
# (ideal transimpedance input, 0 V) at the far end where I_bj is measured.
# a- and c-lines are driven stiffly (ideal sources) for simplicity.
def solve_grid(Rw):
    n_nodes = N * (N + M)             # nodes along all b-lines
    Gmat = np.zeros((n_nodes, n_nodes))
    Ivec = np.zeros(n_nodes)
    gw = 1.0 / Rw
    def idx(j, s):                     # node s along b-line j
        return j * (N + M) + s
    for j in range(N):
        # devices from a-lines (segments 0..N-1) and c-lines (segments N..N+M-1)
        for s in range(N + M):
            n = idx(j, s)
            if s < N:
                g = A_cond[s, j];  Vsrc = x[s]
            else:
                g = B_cond[s - N, j];  Vsrc = u[s - N]
            Gmat[n, n] += g
            Ivec[n]   += g * Vsrc
            # wire segment to next node (or to the virtual ground at the end)
            if s < N + M - 1:
                m = idx(j, s + 1)
                Gmat[n, n] += gw; Gmat[m, m] += gw
                Gmat[n, m] -= gw; Gmat[m, n] -= gw
            else:
                Gmat[n, n] += gw      # last segment into the 0 V summing node
    V = np.linalg.solve(Gmat, Ivec)
    I_out = np.array([V[idx(j, N + M - 1)] * gw for j in range(N)])
    return I_out

print("=== Experiment 1: one-shot affine map  y = A^T x + B^T u ===")
print("ideal:", np.array2string(y_ideal * 1e6, precision=2), "uA")
for Rw in [1e-3, 1.0, 10.0]:
    y_sim = solve_grid(Rw)
    err = np.linalg.norm(y_sim - y_ideal) / np.linalg.norm(y_ideal)
    print(f"R_wire = {Rw:6.3f} ohm/segment  ->  relative error {err:.2e}")

# ---------------------------------------------------------------- Experiment 2
print("\n=== Experiment 2: frequency-multiplexed dual MVM on shared outputs ===")
f1, f2, T = 1000.0, 1300.0, 0.05
t = np.linspace(0, T, 20000, endpoint=False)
Va = np.outer(x, np.sin(2 * np.pi * f1 * t))          # (N, t)
Vc = np.outer(u, np.sin(2 * np.pi * f2 * t))          # (M, t)
Ib = A_cond.T @ Va + B_cond.T @ Vc                    # instantaneous (linear network)
# lock-in demodulation
y1 = (2 / T) * Ib @ np.sin(2 * np.pi * f1 * t) * (t[1] - t[0])
y2 = (2 / T) * Ib @ np.sin(2 * np.pi * f2 * t) * (t[1] - t[0])
print("A^T x  recovery error:", np.linalg.norm(y1 - A_cond.T @ x) / np.linalg.norm(A_cond.T @ x))
print("B^T u  recovery error:", np.linalg.norm(y2 - B_cond.T @ u) / np.linalg.norm(B_cond.T @ u))

# ---------------------------------------------------------------- Experiment 3
print("\n=== Experiment 3: gated crosspoints -> native correlation ===")
# Memtransistor mode: device (i,j) has conductance W[i,j] * g(Vc[i+j]).
# With uniform W, output j is  I_j = w * sum_i x_i h[i+j]  = correlation(h, x).
w = 1e-3
h = rng.uniform(0.0, 1.0, M)                    # gate pattern on c-lines, h = g(Vc)
Geff = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        Geff[i, j] = w * h[i + j]               # geometry: k = i + j
I_b = Geff.T @ x
ref = w * np.correlate(h, x, mode="valid")      # ref[j] = w * sum_i h[i+j] x[i]
print("tri-grid output :", np.array2string(I_b * 1e6, precision=3), "uA")
print("np.correlate    :", np.array2string(ref * 1e6, precision=3), "uA")
print("max |diff|      :", np.max(np.abs(I_b - ref)))

# ---------------------------------------------------------------- Figure
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))

# (1) geometry: three line families through common lattice points
ax = axes[0]
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3) / 2])
for i in range(N):   # a-lines: constant i, along e2
    p0, p1 = i * e1 + 0 * e2, i * e1 + (N - 1) * e2
    ax.plot(*zip(p0, p1), color="#e8637c", lw=2.2, zorder=1)
for j in range(N):   # b-lines: constant j, along e1
    p0, p1 = 0 * e1 + j * e2, (N - 1) * e1 + j * e2
    ax.plot(*zip(p0, p1), color="#d9a900", lw=2.2, zorder=1)
for k in range(M):   # c-lines: i + j = k, along e1 - e2
    pts = [i * e1 + (k - i) * e2 for i in range(N) if 0 <= k - i < N]
    if len(pts) > 1:
        ax.plot(*zip(*pts), color="#5cb85c", lw=2.2, zorder=1)
for i in range(N):
    for j in range(N):
        ax.plot(*(i * e1 + j * e2), "ko", ms=5, zorder=2)
ax.set_title("Tri-grid: $a_i, b_j, c_k$ concurrent iff $i{+}j{=}k$")
ax.set_aspect("equal"); ax.axis("off")

# (2) lock-in recovery
ax = axes[1]
w_ = 0.35; pos = np.arange(N)
ax.bar(pos - w_/2, (A_cond.T @ x) * 1e6, w_, label=r"ideal $A^{\sf T}x$", color="#e8637c")
ax.bar(pos + w_/2, y1 * 1e6, w_, label=r"lock-in @ $f_1$", color="#e8637c", alpha=0.45, hatch="//")
ax.bar(pos - w_/2, (B_cond.T @ u) * 1e6, w_, bottom=None, label=r"ideal $B^{\sf T}u$",
       color="#5cb85c", edgecolor="k", lw=0.4, fill=False)
ax.plot(pos, y2 * 1e6, "s", color="#5cb85c", label=r"lock-in @ $f_2$")
ax.set_title("Two MVMs at once on shared $b$-wires")
ax.set_xlabel("output line $j$"); ax.set_ylabel(r"current ($\mu$A)"); ax.legend(fontsize=8)

# (3) gated-crosspoint correlation
ax = axes[2]
ax.plot(ref * 1e6, "o-", color="#d9a900", lw=2, ms=8, label="np.correlate(h, x)")
ax.plot(I_b * 1e6, "k^", ms=7, label="tri-grid currents")
ax.set_title("Gated tri-grid = hard-wired correlation")
ax.set_xlabel("output line $j$"); ax.set_ylabel(r"current ($\mu$A)"); ax.legend(fontsize=9)

fig.suptitle("Triangular memristor grid — three experiments", y=1.02, fontsize=13)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("\nsaved trigrid_results.png")
