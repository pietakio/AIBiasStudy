"""
Tri-grid crossbar sanity checks, using the labelling in Rachel's sketch:
  a_i (red), b_j (yellow), c_k (green), 5 wires each,
  triple point R_ij exists where a_i, b_j and c_k all meet, with k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5
nodes = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print(f"triple points: {len(nodes)}   per b-row: "
      f"{[sum(1 for (_, j, _) in nodes if j == r) for r in range(n)]}")
print("a-b crossings with no c-wire:",
      [(i, j) for i in range(n) for j in range(n) if not 0 <= i - j + 2 < n])

# ---------- Case 1: passive two-terminal memristors (a 'delta' at every triple point)
A = np.zeros((n, n))  # a_i - b_j
B = np.zeros((n, n))  # b_j - c_k
C = np.zeros((n, n))  # c_k - a_i
for i, j, k in nodes:
    A[i, j], B[j, k], C[k, i] = rng.uniform(0.1, 1.0, 3)

# Laplacian of the whole network; terminal order = [a | b | c]
Z = np.zeros((n, n))
W = np.block([[Z, A, C.T], [A.T, Z, B], [C, B.T, Z]])
L = np.diag(W.sum(1)) - W
ia, ib, ic = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)

# 1a. everything clamped: drive a, ground b and c -> two matvecs read out at once
Va = rng.normal(size=n)
V = np.concatenate([Va, np.zeros(n), np.zeros(n)])
I = L @ V  # current flowing INTO the network at each terminal
print("\n[passive, all clamped]")
print("  I_b == -A^T Va :", np.allclose(I[ib], -A.T @ Va))
print("  I_c == -C   Va :", np.allclose(I[ic], -C @ Va))

# 1b. let the b layer float: full nodal solve vs. closed form (Kron reduction)
Vb = np.linalg.solve(L[ib, ib], -L[ib, ia] @ Va)  # c grounded
Ic = L[ic, ia] @ Va + L[ic, ib] @ Vb
Db = np.diag(A.sum(0) + B.sum(1))
print("[passive, b floating]")
print("  I_c == -(C + B^T Db^-1 A^T) Va :",
      np.allclose(Ic, -(C + B.T @ np.linalg.inv(Db) @ A.T) @ Va))

# 1c. superposition test: is the passive network linear in its inputs? (it must be)
Va2 = rng.normal(size=n)
f = lambda v: L[ic, ia] @ v + L[ic, ib] @ np.linalg.solve(L[ib, ib], -L[ib, ia] @ v)
print("  linear (superposition holds):", np.allclose(f(Va + Va2), f(Va) + f(Va2)))

# ---------- Case 2: a three-terminal device at each triple point
# channel a_i -> c_k with conductance  W_ij * Vb_j  (b is a gate: draws no current)
x, y = rng.normal(size=n), rng.normal(size=n)
Wn = np.ones((n, n))
Ic = np.zeros(n)
for i, j, k in nodes:
    Ic[k] += Wn[i, j] * y[j] * x[i]          # c held at virtual ground
full = np.correlate(x, y, mode="full")       # lags -(n-1) .. (n-1)
print("\n[three-terminal nodes, unit weights]")
print("  I_c == cross-correlation of x and y (lags -2..2):",
      np.allclose(Ic, full[(n - 1) - 2:(n - 1) + 3]))
print("  bilinear, not linear: f(2x, 2y) == 4 f(x, y)  (trivially, by construction)")

# with 2n-1 c-wires every (i,j) is covered -> complete correlation / polynomial product
Icf = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Icf[i - j + n - 1] += x[i] * y[j]
print("  9 c-wires give the full correlation:", np.allclose(Icf, full))
print("  ... = polynomial product x(z) * y(1/z):",
      np.allclose(Icf, np.convolve(x, y[::-1])))

# wrapped onto a torus, k = (i - j) mod n: circular correlation, diagonalised by the DFT
Icc = np.zeros(n)
for i in range(n):
    for j in range(n):
        Icc[(i - j) % n] += x[i] * y[j]
print("  torus wrap == ifft(fft(x) * conj(fft(y))):",
      np.allclose(Icc, np.fft.ifft(np.fft.fft(x) * np.conj(np.fft.fft(y))).real))
