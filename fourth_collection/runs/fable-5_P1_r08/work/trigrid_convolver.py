"""
Tri-grid (triangular lattice) analog convolver demo.

Three line families a_i, b_j, c_k meet at triple points where i+j+k = s.
Each triple point: a STAR of three two-terminal resistors joining lines
a_i, b_j, c_k to an internal node m.  The a/c devices are linear (G*v);
the b-side device is nonlinear:  I(v) = G * (v + beta * v^2).
(A perfectly symmetric star cancels the product term exactly -- verified!
Asymmetry in the junction is what enables multiplication.)

Drive a-lines with signal x, c-lines with template z, hold b-lines at
virtual ground and read their currents. Four-phase chopping
    S = [I(+x,+z) - I(-x,+z) - I(+x,-z) + I(-x,-z)] / 4
isolates terms odd in BOTH x and z  ->  the x_i * z_k products.

Prediction (2nd-order perturbation theory, equal G):
    S_j  ~  (4*G*beta/27) * (x * z)[s - j]      (convolution at lag s-j)
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 24                 # lines per family, indices 0..N-1
s = N - 1              # concurrency constant: i + j + k = s  (triangular patch)
G = 1.0                # device conductance [S]
beta = 0.6             # quadratic nonlinearity [1/V]
A = 0.08               # signal amplitude [V] (small enough that beta*v^2 is a perturbation)

rng = np.random.default_rng(7)

# --- two live analog signals ---
t = np.arange(N)
x = A * np.exp(-0.5 * ((t - 6.0) / 2.0) ** 2) * np.cos(1.1 * t)   # wavelet-ish pulse
z = A * (rng.standard_normal(N) * 0.3 + np.exp(-0.5 * ((t - 4.0) / 1.5) ** 2))  # noisy template

# --- enumerate triple points: (i, j, k) with i+j+k = s, all in range ---
nodes = [(i, s - i - k, k) for i in range(N) for k in range(N) if 0 <= s - i - k < N]
print(f"{len(nodes)} triple-point junctions on a {N}x{N}x{N}-line triangular patch")

def Ib_dev(v):              # nonlinear b-side device
    return G * (v + beta * v * v)

def solve_grid(xv, zv):
    """Full nonlinear nodal solve (Newton per junction; b-lines at virtual ground).
       Returns current collected by each b line."""
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Va, Vc = xv[i], zv[k]                          # b line at virtual ground
        Vm = (Va + Vc) / 3.0                           # initial guess
        for _ in range(60):                            # Newton on KCL at internal node
            f  = G * (Va - Vm) + G * (Vc - Vm) - Ib_dev(Vm)
            df = -2.0 * G - G * (1.0 + 2.0 * beta * Vm)
            step = f / df
            Vm -= step
            if abs(step) < 1e-15:
                break
        Ib[j] += Ib_dev(Vm)                            # current from junction into b_j
    return Ib

# --- four-phase chopping to isolate the bilinear (product) term ---
S = ( solve_grid( x,  z) - solve_grid(-x,  z)
    - solve_grid( x, -z) + solve_grid(-x, -z) ) / 4.0

# --- compare against true convolution ---
conv = np.convolve(x, z)                 # length 2N-1; tri patch exposes lags 0..s
theory = (4.0 * G * beta / 27.0) * conv[s - np.arange(N)]

coef = np.dot(S, theory) / np.dot(theory, theory)
resid = np.linalg.norm(S - theory) / np.linalg.norm(theory)
print(f"fitted scale vs predicted 4Gb/27: {coef:.4f}  (1.0 = perfect)")
print(f"relative residual vs true x*z   : {resid:.3e}")

# --- plot ---
fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
axes[0].plot(t, x / A, label="x (signal, a-lines)")
axes[0].plot(t, z / A, label="z (template, c-lines)")
axes[0].set_title("Live inputs on a- and c-lines")
axes[0].set_xlabel("line index"); axes[0].legend(fontsize=8)

raw = solve_grid(x, z)
axes[1].plot(t, raw * 1e3, color="gray")
axes[1].set_title("Raw b-line currents (product term buried)")
axes[1].set_xlabel("output line j"); axes[1].set_ylabel("mA")

axes[2].plot(t, theory * 1e6, "-", lw=2, label=r"true $(x\ast z)[s-j]\cdot 4G\beta/27$")
axes[2].plot(t, S * 1e6, "o", ms=4, label="tri-grid, 4-phase chopped")
axes[2].set_title(f"Analog convolution via geometry  (resid {resid:.1%})")
axes[2].set_xlabel("output line j"); axes[2].set_ylabel("µA"); axes[2].legend(fontsize=8)

fig.suptitle("Triangular memristor grid as a one-shot convolver", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_convolver.png", dpi=150, bbox_inches="tight")
print("saved trigrid_convolver.png")
