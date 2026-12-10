"""
Tri-grid (triangular three-family) resistive network: circuit-level verification.

Claims tested:
  1. Fused MAC: with b-lines at virtual ground, I_b = G_AB^T x + G_CB^T y  (one shot)
  2. RNN/state-space machine: h' = tanh(W h + U u) iterated entirely through the grid
     (differential conductance pairs for signed weights)
  3. Geometry => convolution: devices only at triple points i+j+k = s, programmed by
     c-index, give I_b = (h * x) read out in reverse order
  4. Sneak paths: a-c devices load the drivers; error vs source resistance, with and
     without the a-c family populated.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- nodal solver
def solve_trigrid(G_ab, G_cb, G_ac, va, vc, Rs=0.01, Rtia=0.01):
    """Full nodal analysis. Lines are nodes; Rs = driver output resistance on
    a/c lines, Rtia = TIA input resistance on b lines. Returns currents into TIAs."""
    Na, Nb = G_ab.shape
    Nc = G_cb.shape[0]
    n = Na + Nb + Nc
    L = np.zeros((n, n)); rhs = np.zeros(n)
    def stamp(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i in range(Na):
        for j in range(Nb):
            if G_ab[i, j]: stamp(i, Na + j, G_ab[i, j])
    for k in range(Nc):
        for j in range(Nb):
            if G_cb[k, j]: stamp(Na + Nb + k, Na + j, G_cb[k, j])
    for i in range(Na):
        for k in range(Nc):
            if G_ac[i, k]: stamp(i, Na + Nb + k, G_ac[i, k])
    gs, gt = 1.0 / Rs, 1.0 / Rtia
    for i in range(Na):
        L[i, i] += gs; rhs[i] += gs * va[i]
    for k in range(Nc):
        p = Na + Nb + k
        L[p, p] += gs; rhs[p] += gs * vc[k]
    for j in range(Nb):
        L[Na + j, Na + j] += gt
    V = np.linalg.solve(L, rhs)
    return V[Na:Na + Nb] * gt          # current into each TIA

# ---------------------------------------------------------- 1) fused MAC check
N = 5
G_ab = rng.uniform(10e-6, 100e-6, (N, N))     # 10-100 uS, memristive range
G_cb = rng.uniform(10e-6, 100e-6, (N, N))
G_ac = rng.uniform(10e-6, 100e-6, (N, N))     # the "parasitic" third crossbar
x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)

I_ideal = G_ab.T @ x + G_cb.T @ y
I_circ  = solve_trigrid(G_ab, G_cb, G_ac, x, y, Rs=0.01, Rtia=0.01)
err1 = np.linalg.norm(I_circ - I_ideal) / np.linalg.norm(I_ideal)
print(f"[1] fused MAC  I_b = A x + C y : rel. error (Rs=10 mOhm) = {err1:.2e}")

# ------------------------------------------------- 2) RNN / state-space machine
gsc = 100e-6                                   # differential pairs: G+- = gsc(1+-w)/2
W = rng.uniform(-1, 1, (N, N)) * 0.9           # recurrent weights (a -> b)
U = rng.uniform(-1, 1, (N, N)) * 0.9           # input weights     (c -> b)
Gp_ab, Gm_ab = gsc * (1 + W) / 2, gsc * (1 - W) / 2
Gp_cb, Gm_cb = gsc * (1 + U) / 2, gsc * (1 - U) / 2

def hw_step(h, u, Rs):
    Ip = solve_trigrid(Gp_ab, Gp_cb, G_ac, h, u, Rs=Rs)
    Im = solve_trigrid(Gm_ab, Gm_cb, G_ac, h, u, Rs=Rs)
    return np.tanh((Ip - Im) / gsc)            # tanh = output stage nonlinearity

T = 40
us = np.array([[np.sin(0.3 * t + p) for p in np.linspace(0, 2, N)] for t in range(T)])
h_ref = np.zeros(N); h_hw = np.zeros(N); h_bad = np.zeros(N)
traj_ref, traj_hw, traj_bad = [], [], []
for t in range(T):
    h_ref = np.tanh(W.T @ h_ref + U.T @ us[t])
    h_hw  = hw_step(h_hw,  us[t], Rs=0.1)      # good drivers
    h_bad = hw_step(h_bad, us[t], Rs=200.0)    # lousy drivers
    traj_ref.append(h_ref.copy()); traj_hw.append(h_hw.copy()); traj_bad.append(h_bad.copy())
traj_ref, traj_hw, traj_bad = map(np.array, (traj_ref, traj_hw, traj_bad))
print(f"[2] RNN 40 steps: rel. traj error  Rs=0.1 Ohm: "
      f"{np.linalg.norm(traj_hw-traj_ref)/np.linalg.norm(traj_ref):.2e}   "
      f"Rs=200 Ohm: {np.linalg.norm(traj_bad-traj_ref)/np.linalg.norm(traj_ref):.2e}")

# -------------------------------- 3) triple-point geometry => convolution
M = 9; s = M - 1
h_ker = np.exp(-0.5 * ((np.arange(M) - 4) / 1.2) ** 2)      # Gaussian kernel
h_ker /= h_ker.sum()
G_conv = np.zeros((M, M))
for i in range(M):
    for j in range(M):
        k = s - i - j                                       # c-line through this node
        if 0 <= k < M:
            G_conv[i, j] = gsc * h_ker[k]                   # program by c-index only
xsig = rng.uniform(-1, 1, M)
I_b = solve_trigrid(G_conv, np.zeros((M, M)), np.zeros((M, M)),
                    xsig, np.zeros(M), Rs=0.01)
conv_hw  = I_b[::-1] / gsc                                  # b_j reads (h*x)[s-j]
conv_ref = np.convolve(h_ker, xsig, mode="full")[:M]
err3 = np.linalg.norm(conv_hw - conv_ref) / np.linalg.norm(conv_ref)
print(f"[3] triangular geometry -> convolution: rel. error = {err3:.2e}")

# ------------------- 3b) gated 3-terminal nodes: bilinear signal x signal
beta = 20e-6
ysig = rng.uniform(-1, 1, M)
I_gated = np.zeros(M)
for j in range(M):
    for i in range(M):
        k = s - i - j
        if 0 <= k < M:
            I_gated[j] += (gsc + beta * ysig[k]) * xsig[i]  # G modulated by live V_c
bilin_hw  = (I_gated[::-1] - np.array([gsc * sum(xsig[i] for i in range(M) if 0 <= s-i-j < M)
                                       for j in range(M)])[::-1]) / beta
bilin_ref = np.convolve(ysig, xsig, mode="full")[:M]
err3b = np.linalg.norm(bilin_hw - bilin_ref) / np.linalg.norm(bilin_ref)
print(f"[3b] gated nodes -> signal*signal convolution (both operands live): "
      f"rel. error = {err3b:.2e}")

# ------------------------------------------ 4) sneak-path cost of a-c devices
Rs_sweep = np.logspace(-2, 3, 30)
err_with, err_without = [], []
for Rs in Rs_sweep:
    Iw  = solve_trigrid(G_ab, G_cb, G_ac,             x, y, Rs=Rs)
    Iwo = solve_trigrid(G_ab, G_cb, np.zeros((N, N)), x, y, Rs=Rs)
    err_with.append(np.linalg.norm(Iw  - I_ideal) / np.linalg.norm(I_ideal))
    err_without.append(np.linalg.norm(Iwo - I_ideal) / np.linalg.norm(I_ideal))

# ------------------------------------------------------------------- figure
fig, axes = plt.subplots(2, 2, figsize=(12.5, 10))
fig.suptitle("Tri-grid resistive network: circuit-level results", fontsize=14)

# (a) schematic
ax = axes[0, 0]
P = lambda i, j: (i + j / 2, j * np.sqrt(3) / 2)
for i in range(N):   # a-lines
    ax.plot(*zip(P(i, -0.6), P(i, N - 0.4)), color="crimson", lw=2.5, alpha=0.75)
for j in range(N):   # b-lines
    ax.plot(*zip((-0.6 + j / 2, j * np.sqrt(3) / 2), (N - 0.4 + j / 2, j * np.sqrt(3) / 2)),
            color="goldenrod", lw=2.5, alpha=0.85)
for ssum in range(2 * N - 1):  # c-lines
    pts = [P(i, ssum - i) for i in np.linspace(max(-0.5, ssum - N + 0.5),
                                               min(N - 0.5, ssum + 0.5), 2)]
    ax.plot(*zip(*pts), color="mediumseagreen", lw=2.5, alpha=0.75)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "ko", ms=5)
ax.set_title("(a) three families, triple points: $i+j+k=$ const")
ax.set_aspect("equal"); ax.axis("off")

# (b) RNN
ax = axes[0, 1]
for d, col in zip(range(3), ["#4467c4", "#c44e52", "#55a868"]):
    ax.plot(traj_ref[:, d], "-",  color=col, lw=1.8,
            label="software ref" if d == 0 else None)
    ax.plot(traj_hw[:, d],  "o",  color=col, ms=4, mfc="none",
            label=r"tri-grid, $R_s$=0.1$\Omega$" if d == 0 else None)
    ax.plot(traj_bad[:, d], "x",  color=col, ms=4, alpha=0.6,
            label=r"tri-grid, $R_s$=200$\Omega$" if d == 0 else None)
ax.set_title(r"(b) state-space machine: $h' = \tanh(Wh + Uu)$, one shot/step")
ax.set_xlabel("timestep"); ax.set_ylabel("$h$ components"); ax.legend(fontsize=8)

# (c) convolution
ax = axes[1, 0]
ax.plot(conv_ref, "k-", lw=2, label="np.convolve(h, x)")
ax.plot(conv_hw, "o", color="crimson", ms=6, mfc="none", label="tri-grid readout")
ax.set_title("(c) triple-point programming $\\Rightarrow$ convolution by geometry")
ax.set_xlabel("output index"); ax.legend(fontsize=9)

# (d) sneak paths
ax = axes[1, 1]
ax.loglog(Rs_sweep, err_with, "o-", color="crimson", label="with a-c devices")
ax.loglog(Rs_sweep, err_without, "s-", color="mediumseagreen", label="a-c crossings omitted")
ax.set_title("(d) sneak-path cost of the third coupling family")
ax.set_xlabel(r"driver resistance $R_s$ ($\Omega$)"); ax.set_ylabel("rel. error of $I_b$")
ax.legend(fontsize=9); ax.grid(True, which="both", alpha=0.3)

plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid_results.png", dpi=130)
print("figure saved: trigrid_results.png")
