"""
Tri-grid (3-direction) resistive crossbar — nodal-analysis experiments.

Geometry (from Rachel's sketch):
  - bundle a: lines a_0..a_{N-1}   (driven inputs V_a)
  - bundle b: lines b_0..b_{N-1}   (horizontal, read out as currents I_b)
  - bundle c: lines c_0..c_{N-1}   (third direction)
Every a-line crosses every b-line and every c-line; every c-line crosses
every b-line. So one planar fabric holds THREE interleaved crossbars:
  G_ab (a-b crossings), G_cb (c-b crossings), G_ac (a-c crossings).

Experiment 1: drive a, read BOTH b and c through transimpedance amps
  (virtual grounds with finite input resistance R_tia).
  Ideal:  I_b = G_ab^T v_a   and   I_c = G_ac^T v_a   simultaneously.
  The third matrix G_cb couples the two readout buses when the virtual
  grounds are imperfect -> quantify that crosstalk vs R_tia.

Experiment 2: "concurrency" tri-grid — devices only where a_i, b_j, c_k
  meet at a *triple point*, i.e. i + k = s(j).  Program each device on
  c-line k to conductance w_k (a broadcast write along one wire!).
  Then I_b(s) = sum_{i+k=s} w_k x_i  ==  full 1-D convolution (x * w).
  The triangular geometry hardwires the Toeplitz structure.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ---------------- Experiment 1: dual readout + crosstalk ----------------
N = 4
mS = 1e-3
G_ab = rng.uniform(0.1, 1.0, (N, N)) * mS   # device a_i -- b_j
G_cb = rng.uniform(0.1, 1.0, (N, N)) * mS   # device c_k -- b_j
G_ac = rng.uniform(0.1, 1.0, (N, N)) * mS   # device a_i -- c_k
v_a  = rng.uniform(-0.2, 0.2, N)            # input vector (volts)

I_b_ideal = G_ab.T @ v_a
I_c_ideal = G_ac.T @ v_a

def solve_dual_readout(R_tia):
    """Unknowns: V_b (N), V_c (N). a-lines are ideal sources.
       Each b/c line is tied to ground through its TIA input resistance."""
    g_t = 1.0 / R_tia
    A = np.zeros((2 * N, 2 * N))
    rhs = np.zeros(2 * N)
    # b-node equations (KCL at wire b_j)
    for j in range(N):
        A[j, j] = G_ab[:, j].sum() + G_cb[:, j].sum() + g_t
        for k in range(N):
            A[j, N + k] = -G_cb[k, j]
        rhs[j] = G_ab[:, j] @ v_a
    # c-node equations (KCL at wire c_k)
    for k in range(N):
        A[N + k, N + k] = G_ac[:, k].sum() + G_cb[k, :].sum() + g_t
        for j in range(N):
            A[N + k, j] = -G_cb[k, j]
        rhs[N + k] = G_ac[:, k] @ v_a
    V = np.linalg.solve(A, rhs)
    I_b = g_t * V[:N]
    I_c = g_t * V[N:]
    return I_b, I_c

R_list = np.logspace(-2, 4, 25)   # TIA input resistance, ohms
err_b, err_c = [], []
for R in R_list:
    I_b, I_c = solve_dual_readout(R)
    err_b.append(np.linalg.norm(I_b - I_b_ideal) / np.linalg.norm(I_b_ideal))
    err_c.append(np.linalg.norm(I_c - I_c_ideal) / np.linalg.norm(I_c_ideal))

I_b_good, I_c_good = solve_dual_readout(0.01)
print("=== Experiment 1: one input bundle, TWO simultaneous MVM readouts ===")
print("I_b ideal (G_ab^T v_a):", np.array2string(I_b_ideal, precision=5))
print("I_b solved (R_tia=10mΩ):", np.array2string(I_b_good, precision=5))
print("I_c ideal (G_ac^T v_a):", np.array2string(I_c_ideal, precision=5))
print("I_c solved (R_tia=10mΩ):", np.array2string(I_c_good, precision=5))
print(f"rel. error @ R_tia=10mΩ:  b: {err_b[0]:.2e}   c: {err_c[0]:.2e}")
print(f"rel. error @ R_tia=10kΩ:  b: {err_b[-1]:.2e}   c: {err_c[-1]:.2e}")

# Also: drive a AND c, read b  ->  I_b = G_ab^T v_a + G_cb^T v_c (affine/block op)
v_c = rng.uniform(-0.2, 0.2, N)
I_b_block_ideal = G_ab.T @ v_a + G_cb.T @ v_c
g_t = 1.0 / 0.01
V_b = (G_ab.T @ v_a + G_cb.T @ v_c) / (G_ab.sum(0) + G_cb.sum(0) + g_t)
I_b_block = g_t * V_b
print("\n=== Drive a AND c, read b: block op [A^T  C^T][v_a; v_c] in one shot ===")
print("ideal :", np.array2string(I_b_block_ideal, precision=5))
print("solved:", np.array2string(I_b_block, precision=5))

# ---------------- Experiment 2: triple-point grid = convolution ----------------
Nx, Nw = 5, 5                      # input length, kernel length
x = rng.uniform(-0.3, 0.3, Nx)     # voltages on a-lines
w = np.array([1.0, -2.0, 0.5, 3.0, -1.0]) * mS  # conductances, one value per c-line
S = Nx + Nw - 1                    # number of b-lines (one per diagonal s = i+k)

I_b = np.zeros(S)
for s in range(S):                 # b-line s collects every triple point with i+k=s
    for i in range(Nx):
        k = s - i
        if 0 <= k < Nw:
            I_b[s] += w[k] * x[i]  # device a_i->b_s programmed via c-line k

conv_ref = np.convolve(x, w)
print("\n=== Experiment 2: triple-point tri-grid computes convolution ===")
print("tri-grid currents I_b :", np.array2string(I_b / mS, precision=5))
print("np.convolve(x, w)     :", np.array2string(conv_ref / mS, precision=5))
print("max |difference|      :", np.max(np.abs(I_b - conv_ref)))

# ---------------- Figure ----------------
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].loglog(R_list, err_b, "o-", label=r"$I_b$ vs $G_{ab}^T v_a$")
ax[0].loglog(R_list, err_c, "s-", label=r"$I_c$ vs $G_{ac}^T v_a$")
ax[0].set_xlabel(r"TIA input resistance $R_{tia}$  [$\Omega$]")
ax[0].set_ylabel("relative readout error")
ax[0].set_title("Dual simultaneous MVM readout\n(crosstalk through $G_{cb}$ vs ground quality)")
ax[0].legend(); ax[0].grid(True, which="both", alpha=0.3)

idx = np.arange(S)
ax[1].bar(idx - 0.18, I_b / mS, 0.36, label="tri-grid b-line currents")
ax[1].bar(idx + 0.18, conv_ref / mS, 0.36, label="np.convolve(x, w)")
ax[1].set_xlabel("b-line index  $s = i + k$")
ax[1].set_ylabel("current [a.u.]")
ax[1].set_title("Triple-point tri-grid = hardwired convolution")
ax[1].legend(); ax[1].grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150)
print("\nSaved figure: trigrid_results.png")
