"""
Tri-grid analog computing simulation.
Three wire families: a-lines (index i), b-lines (index j), c-lines (index k).
Triangular geometry => node (i,j) lies on c-line k = i + j.

Part 1: PASSIVE network (two-terminal resistive legs at each node, Y-connection
        to the three rails). Full nodal analysis. Shows what linearity allows.
Part 2: ACTIVE network (three-terminal device at each node, e.g. gated memristor
        / ECRAM / triode transistor: I(a->c) ~ g * V_a * V_b). Shows the
        convolution property with BOTH operands as live inputs.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5  # 5 a-lines, 5 b-lines  -> c-lines k = 0..8

# ----------------------------------------------------------------------
# Part 1: passive tri-grid, modified nodal analysis
# ----------------------------------------------------------------------
# Unknowns: node potentials u[i,j] (N*N), plus c-rail potentials v[k] if floating.
# Each node connects: g_a to rail a_i (driven at x_i),
#                     g_b to rail b_j (virtual ground, current measured),
#                     g_c to rail c_{i+j}.

def solve_passive(x, w=None, ga=1.0, gb=1.0, gc=1.0):
    """x: a-line voltages (N,). w: c-line voltages (2N-1,) or None->floating.
    Returns I_b (N,) currents into the virtual-ground b-lines."""
    nn = N * N
    nk = 2 * N - 1
    floating = w is None
    dim = nn + (nk if floating else 0)
    A = np.zeros((dim, dim))
    rhs = np.zeros(dim)
    idx = lambda i, j: i * N + j
    for i in range(N):
        for j in range(N):
            n = idx(i, j)
            k = i + j
            A[n, n] = ga + gb + gc
            rhs[n] += ga * x[i]            # a-rail drive
            # b-rail is at 0 V -> no rhs term
            if floating:
                A[n, nn + k] -= gc         # coupling to unknown v_k
            else:
                rhs[n] += gc * w[k]
    if floating:
        for k in range(nk):
            for i in range(N):
                j = k - i
                if 0 <= j < N:
                    A[nn + k, nn + k] += gc
                    A[nn + k, idx(i, j)] -= gc
    sol = np.linalg.solve(A, rhs)
    u = sol[:nn].reshape(N, N)
    I_b = gb * u.sum(axis=0)               # current into each b_j (from all i)
    return I_b

# Transfer matrices by probing with unit vectors (linearity check implicit)
M_float = np.column_stack([solve_passive(np.eye(N)[i]) for i in range(N)])      # I_b = M x, c floating
zeros = np.zeros(N)
Nmat = np.column_stack([solve_passive(zeros, np.eye(2*N-1)[k]) for k in range(2*N-1)])  # I_b = N w, a grounded

# Superposition check: random x and w together vs sum of parts
x = rng.normal(size=N); w = rng.normal(size=2*N-1)
together = solve_passive(x, w)
apart = (np.column_stack([solve_passive(np.eye(N)[i], np.zeros(2*N-1)) for i in range(N)]) @ x) + Nmat @ w
print("Passive network is linear (superposition holds):", np.allclose(together, apart))
print("\nM (a->b transfer, c floating):\n", np.round(M_float, 4))
print("\nN (c->b transfer): note dependence on k-j only (Toeplitz / shift structure):\n", np.round(Nmat, 4))

# ----------------------------------------------------------------------
# Part 2: active tri-grid: three-terminal devices, c-lines at virtual ground
# I_c[k] = sum over nodes on c_k of  g * x_i * y_j   =  g * (x conv y)[k]
# ----------------------------------------------------------------------
def trigrid_active(x, y, g=None):
    """x on a-lines, y on b-lines (gates). Device at (i,j) injects g_ij*x_i*y_j
    into c-line i+j (virtual ground summation)."""
    n = len(x)
    if g is None:
        g = np.ones((n, n))
    I_c = np.zeros(2 * n - 1)
    for i in range(n):
        for j in range(n):
            I_c[i + j] += g[i, j] * x[i] * y[j]
    return I_c

# Test 1: polynomial multiplication  (1 + 2t + 3t^2)(4 + 5t)
p = np.array([1, 2, 3, 0, 0.]); q = np.array([4, 5, 0, 0, 0.])
print("\nPolynomial product via tri-grid:", trigrid_active(p, q)[:5])
print("numpy convolve reference:       ", np.convolve(p, q)[:5])

# Test 2: two live waveforms, larger grid
n2 = 32
t = np.arange(n2)
sig = np.exp(-0.5 * ((t - 10) / 3.0) ** 2) * np.sin(1.2 * t)   # a wavelet
kern = np.exp(-0.3 * t) * (t < 12)                              # a live "kernel"
I_c = trigrid_active(sig, kern)
ref = np.convolve(sig, kern)
print("\nLive x live convolution matches numpy:", np.allclose(I_c, ref))

# Test 3: with device nonuniformity (5% mismatch) -- realism check
gmis = 1 + 0.05 * rng.normal(size=(n2, n2))
I_mis = trigrid_active(sig, kern, gmis)
err = np.linalg.norm(I_mis - ref) / np.linalg.norm(ref)
print(f"Relative error with 5% device mismatch: {err:.3%}")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
ax = axes[0, 0]
im = ax.imshow(M_float, cmap="viridis")
ax.set_title("Passive: a$\\to$b transfer M (c floating)\n(c-rails mix anti-diagonals)")
ax.set_xlabel("a-line i"); ax.set_ylabel("b-line j"); plt.colorbar(im, ax=ax)

ax = axes[0, 1]
im = ax.imshow(Nmat, cmap="viridis", aspect="auto")
ax.set_title("Passive: c$\\to$b transfer N\nToeplitz: geometry hard-wires shift structure")
ax.set_xlabel("c-line k"); ax.set_ylabel("b-line j"); plt.colorbar(im, ax=ax)

ax = axes[1, 0]
ax.plot(sig, label="x (a-lines)", lw=1.5)
ax.plot(kern, label="y (b-lines, live!)", lw=1.5)
ax.set_title("Active tri-grid inputs — both are live signals")
ax.legend(); ax.set_xlabel("line index")

ax = axes[1, 1]
ax.plot(ref, "k-", lw=2.5, label="numpy convolve")
ax.plot(I_c, "c--", lw=1.5, label="tri-grid $I_{c,k}$ (ideal)")
ax.plot(I_mis, "r:", lw=1.5, label="tri-grid, 5% mismatch")
ax.set_title("Output currents on c-lines = $x \\circledast y$ in one step")
ax.legend(); ax.set_xlabel("c-line k")
plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid_results.png", dpi=130)
print("\nSaved figure: trigrid_results.png")
