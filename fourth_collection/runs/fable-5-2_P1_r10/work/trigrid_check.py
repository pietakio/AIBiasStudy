"""Sanity checks for the tri-grid (three wire families on a triangular lattice).
Labels follow the sketch: a_i (red), b_j (yellow, horizontal), c_k (green), N=5 each."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: where do three wires actually meet? -----------------------
# a_i crosses row b_j at x = i - 1 - j/2 (reads off the sketch: R00, R02, R24 ... )
# c lines run up-right, so they are level sets of x - j/2 = i - 1 - j.
pts = {(i, j): (i - 1 - j / 2, (j - 2) * np.sqrt(3) / 2) for i in range(N) for j in range(N)}
triple = [(i, j, i - j + 2) for (i, j) in pts if 0 <= i - j + 2 < N]
print("a x b crossings:", len(pts), "| triple points (a,b,c all meet):", len(triple))
print("a x b crossings with no c wire:", sorted(f"R{i}{j}" for (i, j) in pts if not 0 <= i - j + 2 < N))

# --- 2. Linear two-terminal devices (a delta at every triple point) ---------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
print("\nG_ab sparsity (banded, |i-j|<=2):\n", (Gab > 0).astype(int))

# full nodal conductance matrix of the 15-wire network
W = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
Y = np.diag(W.sum(1)) - W
print("Y symmetric:", np.allclose(Y, Y.T), "| rows sum to 0:", np.allclose(Y.sum(1), 0),
      "| min eigenvalue:", f"{np.linalg.eigvalsh(Y).min():.1e}")

# mode: drive A, float B, read C at virtual ground -> Kron reduction
Va = rng.normal(size=N)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)          # KCL on floating wires
Ic_circuit = -(Y[C, A] @ Va + Y[C, B] @ Vb)           # current sunk by C virtual grounds
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Weff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("float-B mode matches  I_c = (Gac^T + Gbc^T Db^-1 Gab^T) V_a :", np.allclose(Ic_circuit, Weff @ Va))
print("floating B voltages are weighted averages (inside [min,max] of neighbours):",
      bool(np.all(Vb <= max(Va.max(), 0)) and np.all(Vb >= min(Va.min(), 0))))

# --- 3. Multiplicative (gated) vertex: channel a_i -> c_k, gate b_j ----------
x = rng.integers(-3, 4, N).astype(float); y = rng.integers(-3, 4, N).astype(float)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += x[i] * y[j]                               # unit weights
full_corr = np.correlate(x, y, mode="full")            # lags -(N-1)..(N-1)
print("\nhexagon, unit weights: I_c =", Ic)
# numpy: full_corr[m] = sum_n x[n + L] y[n] with lag L = m - (N-1); wire c_k collects lag L = i - j = k - 2
print("central 5 lags (L = -2..2) of cross-correlation(x,y):", full_corr[N - 3:N + 2],
      "| match:", np.allclose(Ic, full_corr[N - 3:N + 2]))

# full parallelogram (all 25 a x b crossings) needs 2N-1 = 9 c wires; flip b labels -> convolution
Ic9 = np.zeros(2 * N - 1)
for i in range(N):
    for jp in range(N):                                # jp = 4 - j
        Ic9[i + jp] += x[i] * y[jp]
print("parallelogram, 9 c-wires = polynomial product:", np.allclose(Ic9, np.convolve(x, y)))
# tie c_k to c_{k+N}: cyclic convolution, and every c wire meets every a and b wire once (Latin square)
print("c wires tied mod N = cyclic convolution:",
      np.allclose(Ic9[:N] + np.append(Ic9[N:], 0), np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(y)))))
