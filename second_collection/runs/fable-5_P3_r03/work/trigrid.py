"""
Tri-grid memristor analysis — Rachel's triangular-lattice crossbar idea.

Geometry: three wire families on a triangular lattice.
  a-lines (pink):  index i = 0..N-1
  b-lines (yellow): index j = 0..N-1   (read-out, virtual ground)
  c-lines (green): index k = 0..2N-2, with the triple-point constraint k = i + j

Part 1: passive mode — each triple point holds a resistor STAR
        (g_a, g_b, g_c from each wire to an internal node).
        Verify via nodal analysis (KCL) that  I_b = A x + B y  with B shift-structured.

Part 2: gated mode — the c-line gates an a->b channel (memtransistor).
        Verify that uniform weights give  I_j = sum_i x_i z_{i+j}  = correlate(z, x).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5                      # a-lines and b-lines
M = 2 * N - 1              # c-lines needed to cover the full rhombus

# ---------------------------------------------------------------- Part 1
# Random star conductances at each node (i,j); c-index is k = i+j.
ga = rng.uniform(0.5, 2.0, (N, N))
gb = rng.uniform(0.5, 2.0, (N, N))
gc = rng.uniform(0.5, 2.0, (N, N))

x = rng.normal(size=N)     # voltages driven on a-lines
y = rng.normal(size=M)     # voltages driven on c-lines
# b-lines held at virtual ground (0 V) by read-out amplifiers.

# --- Honest circuit solve: unknowns = internal star-node voltages, KCL at each.
n_nodes = N * N
idx = lambda i, j: i * N + j
Gmat = np.zeros((n_nodes, n_nodes))
rhs = np.zeros(n_nodes)
for i in range(N):
    for j in range(N):
        k = i + j
        n = idx(i, j)
        Gmat[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
        rhs[n] = ga[i, j] * x[i] + gb[i, j] * 0.0 + gc[i, j] * y[k]
v_int = np.linalg.solve(Gmat, rhs)          # internal node voltages

# Currents flowing into each b-line (virtual ground)
I_b_circuit = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b_circuit[j] += gb[i, j] * (v_int[idx(i, j)] - 0.0)

# --- Analytic claim:  I_b = A x + B y,  with B supported on k = i + j only.
A = np.zeros((N, N))
B = np.zeros((N, M))
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        A[j, i] = gb[i, j] * ga[i, j] / s
        B[j, i + j] = gb[i, j] * gc[i, j] / s      # shift structure!
I_b_formula = A @ x + B @ y

err1 = np.max(np.abs(I_b_circuit - I_b_formula))
print("PART 1 — passive star mode")
print("  I_b (KCL circuit solve):", np.array2string(I_b_circuit, precision=4))
print("  I_b (A x + B y formula):", np.array2string(I_b_formula, precision=4))
print(f"  max |error| = {err1:.3e}")
print("  B sparsity pattern (rows j, cols k) — note the diagonal shift:")
print((np.abs(B) > 0).astype(int))

# ---------------------------------------------------------------- Part 2
# Gated mode: channel a_i -> b_j with transconductance G_ij * sigma(Vc_k), k=i+j.
# Take sigma = identity (small-signal linear transconductance region).
z = rng.normal(size=M)                     # live signal on the gate (c) lines
G_prog = rng.uniform(0.5, 2.0, (N, N))     # programmable per-tap weights

# device-level sum (what Kirchhoff gives at the virtual-ground b-lines):
I_gated = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_gated[j] += G_prog[i, j] * x[i] * z[i + j]

# uniform-weight case -> pure correlation of the two LIVE inputs
I_uniform = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_uniform[j] += x[i] * z[i + j]
corr = np.correlate(z, x, mode="valid")    # length M - N + 1 = N
err2 = np.max(np.abs(I_uniform - corr))
print("\nPART 2 — gated (memtransistor) mode, uniform weights")
print("  tri-grid output :", np.array2string(I_uniform, precision=4))
print("  correlate(z, x) :", np.array2string(corr, precision=4))
print(f"  max |error| = {err2:.3e}")
print("  -> live-signal x live-signal correlation in one analog pass,")
print("     and G_prog adds programmable per-tap weighting on top.")

# ---------------------------------------------------------------- Figure
fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.5, 5.4))

# Left: the tri-grid geometry, colored like the highlighters in the sketch
u = np.array([1.0, 0.0])
v = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])
P = lambda i, j: i * u + j * v
pink, gold, green = "#f4647e", "#d9b514", "#57a639"
for i in range(N):   # a-lines: constant i, run along v
    p0, p1 = P(i, -0.45), P(i, N - 1 + 0.45)
    axL.plot(*zip(p0, p1), color=pink, lw=2.4, zorder=1)
    axL.annotate(f"$a_{i}$", P(i, N - 0.72), color=pink, fontsize=10, ha="right")
for j in range(N):   # b-lines: constant j, run along u
    p0, p1 = P(-0.45, j), P(N - 1 + 0.45, j)
    axL.plot(*zip(p0, p1), color=gold, lw=2.4, zorder=1)
    axL.annotate(f"$b_{j}$", P(N - 0.55, j) + [0.25, 0.05], color="#9a820a", fontsize=10)
for k in range(M):   # c-lines: i + j = k, run along (v - u)
    i0, i1 = max(0, k - (N - 1)), min(N - 1, k)   # segment inside the rhombus
    p0 = P(i1 + 0.45, k - i1 - 0.45)
    p1 = P(i0 - 0.45, k - i0 + 0.45)
    axL.plot(*zip(p0, p1), color=green, lw=2.4, zorder=1)
    axL.annotate(f"$c_{k}$", p1 + np.array([-0.3, 0.1]), color=green, fontsize=9, ha="center")
for i in range(N):
    for j in range(N):
        axL.plot(*P(i, j), "o", color="black", ms=7, zorder=3)
axL.set_title("Tri-grid: device at $(i,j)$ sees lines $a_i$, $b_j$, $c_{i+j}$")
axL.set_aspect("equal"); axL.axis("off")

# Right: gated-mode output vs numpy correlation
jj = np.arange(N)
axR.stem(jj - 0.06, I_uniform, linefmt="C0-", markerfmt="C0o", basefmt="k-",
         label="tri-grid analog output $I_j$")
axR.plot(jj + 0.06, corr, "C3x", ms=11, mew=2.5, label="np.correlate(z, x)")
axR.set_title(f"Gated mode = live×live correlation  (max err {err2:.1e})")
axR.set_xlabel("output line $j$"); axR.set_ylabel("current (a.u.)")
axR.legend(); axR.grid(alpha=0.3)

fig.suptitle("Rachel's tri-grid: three wire families, one triangular lattice", y=1.0)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_analysis.png", dpi=150,
            bbox_inches="tight")
print("\nFigure saved: trigrid_analysis.png")
