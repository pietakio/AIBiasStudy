"""
Tri-grid (three wire families at 60 degrees) analog array simulation.

Geometry: families a (x=i), b (y=j), c (x+y=k). Lines a_i, b_j, c_k are
concurrent iff i+j=k  ->  junctions are the slice {i+j=k} of the index cube.

Part 1: passive linear mode, ideal virtual grounds -> dual MVM from shared input.
Part 2: sneak-path error when the c family is left floating during an a->b read.
Part 3: bilinear mode -- nonlinear Y-junction, drive a with x and b with y,
        read currents on c. Exact per-junction Kirchhoff solve, then 4-pass
        subtraction to extract the bilinear part. Compare with np.convolve.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5                      # lines per family a, b;  c needs 2N-1 lines
K = 2 * N - 1

# ---------------------------------------------------------------- Part 1
print("=" * 70)
print("Part 1: passive linear mode (b, c at virtual ground), drive a with x")
G_ab = rng.uniform(0.1, 1.0, (N, N))     # junction (i,j): element a_i -> b_j
G_ac = rng.uniform(0.1, 1.0, (N, N))     # junction (i,j): element a_i -> c_{i+j}
G_bc = rng.uniform(0.1, 1.0, (N, N))     # junction (i,j): element b_j -> c_{i+j}
x = rng.uniform(-1, 1, N)

I_b = G_ab.T @ x                                   # standard MVM
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c[i + j] += G_ac[i, j] * x[i]            # anti-diagonal MVM
print("I_b (MVM #1)        :", np.round(I_b, 4))
print("I_c (MVM #2, shared input, anti-diagonal wiring):", np.round(I_c, 4))
fan_in = [sum(1 for i in range(N) for j in range(N) if i + j == k) for k in range(K)]
print("fan-in per c-line (edge effect):", fan_in)

# ---------------------------------------------------------------- Part 2
print("=" * 70)
print("Part 2: sneak paths when c-lines float during an a->b read")
# Each c_k floats; KCL on c_k:  sum_{i+j=k} [G_ac (x_i - Vc_k) + G_bc (0 - Vc_k)] = 0
Vc = np.zeros(K)
num = np.zeros(K); den = np.zeros(K)
for i in range(N):
    for j in range(N):
        k = i + j
        num[k] += G_ac[i, j] * x[i]
        den[k] += G_ac[i, j] + G_bc[i, j]
Vc = num / den
I_b_sneak = I_b.copy()
for i in range(N):
    for j in range(N):
        I_b_sneak[j] += G_bc[i, j] * Vc[i + j]     # parasitic a->c->b current
err = np.linalg.norm(I_b_sneak - I_b) / np.linalg.norm(I_b)
print("relative error on I_b from floating c-family: {:.1%}".format(err))
print("(=> all three families must be driven or virtually grounded)")

# ---------------------------------------------------------------- Part 3
print("=" * 70)
print("Part 3: bilinear mode -- quadratic Y-junction, x on a, y on b, read c")
g = 1.0        # linear divider conductances a->center, b->center
alpha = 0.2    # square-law element center->c :  I = alpha * u^2  (even!)

def junction_current(xi, yj):
    """Exact KCL at the junction center node u (c-line at virtual ground):
       g(xi-u) + g(yj-u) - alpha*u^2 = 0.  Solve for u, return I into c."""
    u = (xi + yj) / 2.0                      # initial guess (ideal divider)
    for _ in range(60):                      # Newton iteration
        f  = g * (xi - u) + g * (yj - u) - alpha * u * u
        fp = -2 * g - 2 * alpha * u
        u -= f / fp
    return alpha * u * u

def read_c(xv, yv):
    I = np.zeros(K)
    for i in range(N):
        for j in range(N):
            I[i + j] += junction_current(xv[i], yv[j])
    return I

xsig = rng.uniform(-0.5, 0.5, N)             # live signal
ker  = rng.uniform(-0.5, 0.5, N)             # live kernel (just a voltage!)

R_xy = read_c(xsig, ker)
R_x0 = read_c(xsig, np.zeros(N))
R_0y = read_c(np.zeros(N), ker)
R_00 = read_c(np.zeros(N), np.zeros(N))
bilinear = R_xy - R_x0 - R_0y + R_00         # 4-pass extraction

scale = alpha / 2.0                          # ideal: alpha/4 * [(x+y)^2-x^2-y^2] = alpha*x*y/2
measured = bilinear / scale
reference = np.convolve(xsig, ker)
rel = np.linalg.norm(measured - reference) / np.linalg.norm(reference)
print("np.convolve(x, y) :", np.round(reference, 4))
print("tri-grid output   :", np.round(measured, 4))
print("relative error (device loading, nonideal divider): {:.2%}".format(rel))

fig, ax = plt.subplots(figsize=(7, 4))
kk = np.arange(K)
ax.bar(kk - 0.17, reference, width=0.34, label="np.convolve(x, y)")
ax.bar(kk + 0.17, measured, width=0.34, label="tri-grid analog readout")
ax.set_xlabel("output line $c_k$   (k = i + j)")
ax.set_ylabel("$(x * y)_k$")
ax.set_title("One-shot convolution on a triangular tri-grid (N = 5)")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_convolution.png", dpi=150)
print("saved plot: trigrid_convolution.png")
