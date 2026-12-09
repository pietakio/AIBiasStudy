"""
Tri-grid (3-wire-family) crossbar analysis.

Geometry: three families of wires, like Rachel's sketch:
  a-lines (pink, index i), b-lines (yellow, index j), c-lines (green, index k).
In a triangular grid, lines a_i, b_j, c_k pass through a COMMON point
iff i + j + k = const (here we use k = i + j, i.e. const absorbed).

So every junction is labeled by (i, j) and automatically sits on c-line k = i+j.
For N a-lines and N b-lines you need K = 2N-1 c-lines to cover all N^2 junctions.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
K = 2 * N - 1

# ---------------------------------------------------------------
# MODE 1 (passive memristors, delta junctions):
# drive a-lines with voltages x, hold b- and c-lines at virtual ground (TIAs).
# Each junction (i,j) has g_ab, g_ac (and g_bc, which connects two grounded
# wires -> carries no current -> invisible in this mode).
# ---------------------------------------------------------------
x   = rng.normal(size=N)
Gab = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))

# Full nodal bookkeeping (ideal wires, ideal virtual grounds):
Ib = np.zeros(N)
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ib[j]     += Gab[i, j] * (x[i] - 0.0)   # current into b-line j
        Ic[i + j] += Gac[i, j] * (x[i] - 0.0)   # current into c-line k=i+j

# Closed forms:
Ib_expected = Gab.T @ x                           # ordinary crossbar MVM
Ic_expected = np.array([sum(Gac[i, k - i] * x[i]
                            for i in range(max(0, k - N + 1), min(N, k + 1)))
                        for k in range(K)])       # anti-diagonal fold

print("MODE 1: drive a, read b and c simultaneously")
print("  I_b = Gab^T x        :", np.allclose(Ib, B := Ib_expected))
print("  I_c = antidiag-fold  :", np.allclose(Ic, Ic_expected))

# Special programming: g_ac(i,j) = w_j  (constant along each b-line!)
w = rng.uniform(0.1, 1.0, N)
Ic_conv = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_conv[i + j] += w[j] * x[i]
print("  with g_ac(i,j)=w_j, I_c == convolve(x, w):",
      np.allclose(Ic_conv, np.convolve(x, w)))

# ---------------------------------------------------------------
# MODE 2 (passive): drive a-lines with x AND b-lines with y, read c-lines.
# Fused multiply-accumulate: I_c = fold(Gac) x + fold(Gbc) y in ONE step.
# ---------------------------------------------------------------
y   = rng.normal(size=N)
Gbc = rng.uniform(0.1, 1.0, (N, N))
Ic2 = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic2[i + j] += Gac[i, j] * x[i] + Gbc[i, j] * y[j]
A_fold = np.zeros((K, N)); B_fold = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        A_fold[i + j, i] += Gac[i, j]
        B_fold[i + j, j] += Gbc[i, j]
print("\nMODE 2: drive a and b, read c (fused MAC)")
print("  I_c = A x + B y in one shot:", np.allclose(Ic2, A_fold @ x + B_fold @ y))

# ---------------------------------------------------------------
# MODE 3 (three-terminal junction devices, e.g. gated memristor / FET-like):
# junction current into c-line ~ g_ij * V_a(i) * V_b(j)  (triode-ish regime).
# This is BILINEAR in the two live inputs -> true signal*signal multiply.
# ---------------------------------------------------------------
g = np.ones((N, N))   # all gains equal -> pure polynomial multiplication
z = np.zeros(K)
for i in range(N):
    for j in range(N):
        z[i + j] += g[i, j] * x[i] * y[j]
print("\nMODE 3: gated (3-terminal) junctions, drive a with x and b with y")
print("  I_c == convolve(x, y) of two LIVE signals:",
      np.allclose(z, np.convolve(x, y)))

# weighted bilinear form: z_k = sum_{i+j=k} g_ij x_i y_j  (programmable)
g2 = rng.uniform(0.1, 1.0, (N, N))
z2 = np.zeros(K)
for i in range(N):
    for j in range(N):
        z2[i + j] += g2[i, j] * x[i] * y[j]
check = np.array([sum(g2[i, k - i] * x[i] * y[k - i]
                      for i in range(max(0, k - N + 1), min(N, k + 1)))
                  for k in range(K)])
print("  programmable weighted bilinear fold:", np.allclose(z2, check))
print("\nJunction count:", N * N, "| c-lines needed for full coverage:", K,
      "| triple-points if only N c-lines (central band):",
      sum(1 for i in range(N) for j in range(N) if N//2 <= i+j <= N//2 + N - 1))
