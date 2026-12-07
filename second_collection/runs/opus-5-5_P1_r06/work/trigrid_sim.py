"""
Tri-grid toy simulation.

Triangular lattice: point (i, j) lies on line i of family A, line j of family B,
and line k = i + j of family C (lattice point i*e1 + j*e2; the third family runs
along e1 - e2, so i + j is constant on it).

Part 1: linear two-terminal devices with a floating middle layer -> still a linear map.
Part 2: three-terminal (memtransistor-like) devices at each triple point:
        A = gate (input x), B = drain (input y), C = source at virtual ground (output).
        Output current on C-line k = sum_{i+j=k} w_ij * x_i * y_j  -> weighted convolution.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------------- Part 1: linear devices, floating layer ----------------
N = 8
GAB = rng.uniform(1e-6, 1e-4, (N, N))   # conductances A_i -- B_j
GBC = rng.uniform(1e-6, 1e-4, (N, N))   # B_j -- C_k
GAC = rng.uniform(1e-6, 1e-4, (N, N))   # A_i -- C_k
VA = rng.uniform(0, 0.2, N)             # drive A, C held at virtual ground, B floats
# KCL at each floating B node
D = GAB.sum(0) + GBC.sum(1)
VB = (GAB.T @ VA) / D
IC = GAC.T @ VA + GBC.T @ VB
# Check that the whole thing is one fixed matrix M with IC = M @ VA
M = GAC.T + GBC.T @ np.diag(1 / D) @ GAB.T
print("Part 1: linear devices, floating B layer")
print("  max |IC - M VA| =", np.abs(IC - M @ VA).max(), "(still just a matrix-vector product)\n")

# ---------------- Part 2: multiplicative devices -> convolution ----------------
def trigrid_conv(x, y, k_dev, vth_dev, Vth0=0.4, gate_scale=1.0, vds_scale=0.05, differential=True):
    n = len(x)
    out = np.zeros(2 * n - 1)
    Vg = Vth0 + gate_scale * x            # gate voltages on A-lines
    Vds = vds_scale * y                   # drain voltages on B-lines (C at 0 V)
    for i in range(n):
        for j in range(n):
            def I(vg):  # square-law triode model, includes the Vds^2 nonlinearity
                ov = np.maximum(vg - vth_dev[i, j], 0)
                return k_dev[i, j] * (ov * Vds[j] - 0.5 * Vds[j] ** 2)
            cur = I(Vg[i]) - (I(Vth0) if differential else 0.0)
            out[i + j] += cur
    return out / (k_dev.mean() * gate_scale * vds_scale)

N = 32
x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
ideal = np.convolve(x, y)
def relerr(a): return np.linalg.norm(a - ideal) / np.linalg.norm(ideal)

k_nom = np.full((N, N), 1e-4)
print("Part 2: three-terminal devices, output on C-lines vs np.convolve(x, y), N =", N)
print("  ideal devices, single-ended :", f"{relerr(trigrid_conv(x, y, k_nom, np.full((N,N),0.4), differential=False)):.3e}")
print("  ideal devices, differential :", f"{relerr(trigrid_conv(x, y, k_nom, np.full((N,N),0.4))):.3e}")
for sk, sv in [(0.02, 0.005), (0.05, 0.01), (0.10, 0.03)]:
    errs = []
    for _ in range(20):
        kd = k_nom * (1 + sk * rng.standard_normal((N, N)))
        vd = 0.4 + sv * rng.standard_normal((N, N))
        errs.append(relerr(trigrid_conv(x, y, kd, vd)))
    print(f"  variation k {sk:.0%}, Vth {sv*1e3:.0f} mV (differential): mean rel err {np.mean(errs):.3f}")

# Role permutation: drive A and C, read B -> cross-correlation instead of convolution
print("\n  (Swapping which family is the output gives correlation: z_j = sum_i x_i y_{i+j}.)")
