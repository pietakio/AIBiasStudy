"""
Tri-grid (triangular, 3-wire-family) memristor array — properties & operating modes.

Families: A (pink), B (yellow), C (green). Lines indexed i, j, k.
Triple points exist iff i + j + k = N  (triangular-lattice incidence).

Mode 1: B at virtual ground  -> I_b = M_ab^T V_a + M_cb^T V_c   (two-operand MVM)
Mode 2: B floating, C at virtual ground
        -> I_c = (M_ac^T + M_bc^T D_b^{-1} M_ab^T) V_a          (one-shot matrix *product*!)
Mode 3: multiplicative (3-terminal) junctions
        -> I_b(j) = sum_{i+k=N-j} w_ik V_a(i) V_c(k)            (one-shot convolution)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# Geometry: n lines per family, triple points where i+j+k = N
# ----------------------------------------------------------------------
n = 5
N = 6  # central choice -> hexagonal active region
points = [(i, j, k) for i in range(n) for j in range(n) for k in range(n)
          if i + j + k == N]
print(f"Lines per family: {n}  (3n = {3*n} wires total)")
print(f"Triple points with i+j+k={N}: {len(points)}  "
      f"(vs {n*n} = {n**2} crosspoints in a standard crossbar)")

# Delta junction at each triple point: three conductances g_ab, g_bc, g_ca
g_ab = {p: rng.uniform(0.1, 1.0) for p in points}
g_bc = {p: rng.uniform(0.1, 1.0) for p in points}
g_ca = {p: rng.uniform(0.1, 1.0) for p in points}

# Stored matrices (support limited to the anti-diagonal band)
M_ab = np.zeros((n, n)); M_cb = np.zeros((n, n)); M_ac = np.zeros((n, n))
for (i, j, k) in points:
    M_ab[i, j] += g_ab[(i, j, k)]
    M_cb[k, j] += g_bc[(i, j, k)]
    M_ac[i, k] += g_ca[(i, j, k)]

print("\nSupport pattern of M_ab (X = device exists, . = geometrically absent):")
for i in range(n):
    print("   " + " ".join("X" if M_ab[i, j] > 0 else "." for j in range(n)))
print("-> banded along anti-diagonals: locality / Toeplitz-Hankel structure built in.")

# ----------------------------------------------------------------------
# Full-circuit ground truth via Kirchhoff (node = each wire; ideal wires)
# Node order: a_0..a_{n-1}, b_0.., c_0..
# ----------------------------------------------------------------------
def build_laplacian():
    L = np.zeros((3 * n, 3 * n))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for (i, j, k) in points:
        add(i, n + j, g_ab[(i, j, k)])
        add(n + j, 2 * n + k, g_bc[(i, j, k)])
        add(2 * n + k, i, g_ca[(i, j, k)])
    return L

L = build_laplacian()
V_a = rng.uniform(-1, 1, n)
V_c = rng.uniform(-1, 1, n)

def solve_circuit(fixed_idx, fixed_V):
    """Fix voltages on fixed_idx, let the rest float; return all node V and
    the current injected at each fixed node."""
    V = np.zeros(3 * n)
    free = [m for m in range(3 * n) if m not in fixed_idx]
    V[fixed_idx] = fixed_V
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed_idx)] @ fixed_V)
    I = L @ V  # injected current at every node (0 at floating nodes)
    return V, I

# ---- Mode 1: drive A and C, hold B at virtual ground, read I_b ----
idx = list(range(n)) + list(range(n, 2 * n)) + list(range(2 * n, 3 * n))
_, I = solve_circuit(np.array(idx), np.concatenate([V_a, np.zeros(n), V_c]))
I_b_circuit = -I[n:2 * n]  # current flowing out of the array into the TIAs
I_b_formula = M_ab.T @ V_a + M_cb.T @ V_c
print("\n[Mode 1] B grounded:  I_b = M_ab^T V_a + M_cb^T V_c")
print("   max |circuit - formula| =", np.max(np.abs(I_b_circuit - I_b_formula)))

# ---- Mode 2: B floating (hidden layer!), C at virtual ground, drive A ----
fixed = np.array(list(range(n)) + list(range(2 * n, 3 * n)))
_, I = solve_circuit(fixed, np.concatenate([V_a, np.zeros(n)]))
I_c_circuit = -I[2 * n:]
D_b = np.diag(M_ab.sum(axis=0) + M_cb.sum(axis=0))
M_eff = M_ac.T + M_cb @ np.linalg.inv(D_b) @ M_ab.T   # Schur complement
I_c_formula = M_eff @ V_a
print("\n[Mode 2] B floating:  I_c = (M_ac^T + M_cb D_b^-1 M_ab^T) V_a")
print("   -> one passive settle computes a SUM + MATRIX PRODUCT (2-layer linear net)")
print("   max |circuit - formula| =", np.max(np.abs(I_c_circuit - I_c_formula)))

# ----------------------------------------------------------------------
# Mode 3: multiplicative 3-terminal junctions -> one-shot convolution
# polynomial multiply: a(x)*c(x), coefficients appear on the b lines
# ----------------------------------------------------------------------
na = nc = 4
nb = na + nc - 1          # 7 b-lines catch the full product
Nc = na + nc - 2          # i+j+k = 6 with j = Nc - i - k
a_coeff = np.array([1.0, -2.0, 0.5, 3.0])     # a(x) coefficients
c_coeff = np.array([2.0, 1.0, -1.0, 0.5])     # c(x) coefficients
I_b3 = np.zeros(nb)
for i in range(na):
    for k in range(nc):
        j = Nc - i - k      # which b-line this triple point feeds
        I_b3[j] += a_coeff[i] * c_coeff[k]     # unit weights w_ik = 1
expected = np.convolve(a_coeff, c_coeff)[::-1]  # product coeffs, reversed index
print("\n[Mode 3] multiplicative junctions: I_b vs reversed np.convolve(a,c):")
print("   I_b       =", np.round(I_b3, 6))
print("   convolve  =", np.round(expected, 6))
print("   max diff  =", np.max(np.abs(I_b3 - expected)))

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))

# (1) geometry
ax = axes[0]
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, k: i * e1 + k * e2
for i in range(n):   # A lines (pink): constant i, run along e2
    p0, p1 = P(i, -0.6), P(i, n - 0.4)
    ax.plot(*zip(p0, p1), color="#e8537a", lw=2, alpha=0.8)
for k in range(n):   # C lines (green): constant k, run along e1
    p0, p1 = P(-0.6, k), P(n - 0.4, k)
    ax.plot(*zip(p0, p1), color="#5cb85c", lw=2, alpha=0.8)
jvals = sorted({j for (_, j, _) in points})
for j in jvals:      # B lines (yellow): i + k = N - j
    s = N - j
    lo, hi = max(0, s - (n - 1)) - 0.5, min(n - 1, s) + 0.5
    p0, p1 = P(lo, s - lo), P(hi, s - hi)
    ax.plot(*zip(p0, p1), color="#e0b000", lw=3, alpha=0.85)
for (i, j, k) in points:
    ax.plot(*P(i, k), "ko", ms=7)
ax.plot(*P(2, 2), "ko", ms=7)
ax.set_title(f"Tri-grid: triple points need  i+j+k = {N}\n"
             f"({len(points)} devices, hexagonal active region)")
ax.set_aspect("equal"); ax.axis("off")

# (2) support of M_ab
ax = axes[1]
ax.imshow((M_ab > 0).astype(float), cmap="RdPu", vmin=0, vmax=1.4)
ax.set_title("Support of stored matrix $M_{ab}$\n(anti-diagonal band = built-in locality)")
ax.set_xlabel("b line  j"); ax.set_ylabel("a line  i")
ax.set_xticks(range(n)); ax.set_yticks(range(n))

# (3) convolution demo
ax = axes[2]
x = np.arange(nb); w = 0.38
ax.bar(x - w / 2, I_b3, width=w, label="tri-grid currents $I_{b_j}$", color="#e0b000")
ax.bar(x + w / 2, expected, width=w, label="np.convolve(a, c) (reversed)",
       color="#5cb85c")
ax.set_title("Mode 3: one-shot polynomial multiplication\n"
             "$a(x)\\,c(x)$ read out on the yellow lines")
ax.set_xlabel("b line  j"); ax.set_ylabel("current")
ax.legend(); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("trigrid_results.png", dpi=130)
print("\nSaved figure: trigrid_results.png")
