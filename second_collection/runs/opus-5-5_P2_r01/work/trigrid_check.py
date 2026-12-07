"""Numerical checks for a three-family ("tri-grid") resistive array.

Line families A, B, C with N lines each. Two geometries:
  (1) Kagome-like: only pairwise crossings (A-B, B-C, C-A), two-terminal devices.
  (2) Triangular lattice: triple points where a + b + c = const.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- (1) Pairwise crossings, C lines floating -> Kron reduction ----------
GAB, GBC, GCA = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
GAC = GCA.T  # GAC[a,c]

# Full nodal analysis: drive A (voltages vA), hold B at virtual ground, C floating.
vA = rng.uniform(-0.2, 0.2, N)
# KCL at each C node: sum_a GAC[a,c](vA_a - vC) + sum_b GBC[b,c](0 - vC) = 0
DC = GAC.sum(0) + GBC.sum(0)
vC = (GAC.T @ vA) / DC
IB_full = GAB.T @ vA + GBC @ vC            # current into each virtual-ground B line
G_eff = GAB + GAC @ np.diag(1 / DC) @ GBC.T
print("(1) Kron-reduced map matches nodal solution:",
      np.allclose(IB_full, G_eff.T @ vA))
print("    Map is linear in vA; effective matrix = GAB + GAC D^-1 GCB")

# ---------- (2a) Triangular lattice, passive Y node at each triple point ----------
# Triple point (a,b) -> c = (a + b) mod N  (cyclic indexing for clarity)
def passive_Y(x, y, g):
    """A, B driven by x, y; C lines at virtual ground. Y of three conductances."""
    I = np.zeros(N)
    for a in range(N):
        for b in range(N):
            ga, gb, gc = g[a, b]
            vctr = (ga * x[a] + gb * y[b]) / (ga + gb + gc)
            I[(a + b) % N] += gc * vctr
    return I

g = rng.uniform(1e-6, 1e-4, (N, N, 3))
x, y = rng.normal(size=N), rng.normal(size=N)
lin_err = np.abs(passive_Y(x + 2 * x, y, g) - (passive_Y(x, y, g) + passive_Y(2 * x, 0 * y, g))).max()
print("(2a) Passive Y nodes: output additive in (x, y), max nonlinearity =", f"{lin_err:.2e}")

# ---------- (2b) Triangular lattice, multiplicative (gated) device ----------
# Gated device: channel conductance w*y_b (gate on B line), V_ds = x_a, drain on C line.
def gated(x, y, w):
    I = np.zeros(N)
    for a in range(N):
        for b in range(N):
            I[(a + b) % N] += w[a, b] * x[a] * y[b]
    return I

w_unif = np.ones((N, N))
circ_conv = np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(y)))
print("(2b) Uniform gated weights == circular convolution x*y:",
      np.allclose(gated(x, y, w_unif), circ_conv))

# ---------- Counting argument ----------
print(f"\nParameter count, N={N}: triple points = N^2 = {N**2}, full 3-tensor = N^3 = {N**3}")
