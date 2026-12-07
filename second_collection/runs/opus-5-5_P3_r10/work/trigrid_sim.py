"""
Tri-grid crossbar explorations.

Geometry: triangular patch of a triangular lattice. Lattice points (i,j,k) with
i+j+k = n. Three line families: A_i (i=const), B_j (j=const), C_k (k=const).
Every lattice point lies on exactly one line of each family.

Part 1: PASSIVE tri-grid. Each point has a central node joined to A_i, B_j, C_k
        by three programmable conductances (a "Y" of memristors). Solve Kirchhoff
        exactly and test whether the input->output map is linear.
Part 2: GATED tri-grid. The B family drives a gate (memtransistor / 1T1R style),
        so the cell current is ~ w_ijk * x_i * y_j. Show the output is a
        (weighted) discrete convolution.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 6
pts = [(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]
L = n + 1  # lines per family


# ---------------------------------------------------------------- Part 1
def passive_response(xA, gA, gB, gC, B_mode="ground"):
    """Drive A lines with voltages xA, hold C lines at 0 V (virtual ground),
    and either ground the B lines or leave them floating. Return the currents
    into the C lines."""
    # unknown nodes: one centre node per point (+ B lines if floating)
    P = len(pts)
    nb = L if B_mode == "float" else 0
    N = P + nb
    Gm = np.zeros((N, N))
    rhs = np.zeros(N)
    for p, (i, j, k) in enumerate(pts):
        # centre node p: links to A_i (fixed xA[i]), B_j, C_k (0 V)
        Gm[p, p] += gA[p] + gB[p] + gC[p]
        rhs[p] += gA[p] * xA[i]
        if B_mode == "float":
            b = P + j
            Gm[p, b] -= gB[p]; Gm[b, p] -= gB[p]; Gm[b, b] += gB[p]
    v = np.linalg.solve(Gm, rhs)
    Iout = np.zeros(L)
    for p, (i, j, k) in enumerate(pts):
        Iout[k] += gC[p] * v[p]  # current from centre into C_k (at 0 V)
    return Iout


g = [rng.uniform(0.1, 1.0, len(pts)) for _ in range(3)]
x1, x2 = rng.normal(size=L), rng.normal(size=L)
a, b = 1.7, -0.4
print("=== Part 1: passive tri-grid ===")
for mode in ("ground", "float"):
    lhs = passive_response(a * x1 + b * x2, *g, B_mode=mode)
    rhs = a * passive_response(x1, *g, B_mode=mode) + b * passive_response(x2, *g, B_mode=mode)
    print(f"B lines {mode:6s}: superposition error = {np.max(np.abs(lhs - rhs)):.2e}")

# Extract the effective A->C matrix (grounded B) and show its sparsity
M = np.column_stack([passive_response(np.eye(L)[c], *g) for c in range(L)])
print("Effective A->C matrix sparsity pattern (rows=C_k, cols=A_i):")
for row in M:
    print("   " + " ".join("#" if abs(v) > 1e-12 else "." for v in row))

# ---------------------------------------------------------------- Part 2
print("\n=== Part 2: gated tri-grid (B family = gates) ===")
x = rng.normal(size=L)   # voltages on A lines
y = rng.normal(size=L)   # gate signals on B lines
w = np.ones((L, L))      # programmed memristor weights (uniform here)
I = np.zeros(L)
for (i, j, k) in pts:
    I[k] += w[i, j] * x[i] * y[j]          # ideal gated cell: w * x * y
conv = np.convolve(x, y)[: n + 1]          # entries m = i+j <= n
print("output C_k, k=n-m:", np.round(I[::-1], 4))
print("np.convolve(x,y): ", np.round(conv, 4))
print("max diff =", np.max(np.abs(I[::-1] - conv)))
