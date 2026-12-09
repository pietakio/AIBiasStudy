"""Numerical checks for the tri-grid (three wire families at 60 degrees) crossbar.

Wire labels follow the sketch: a_i, b_j, c_k with i, j, k in 0..N-1 (N = 5).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2  # = 2 for the sketch

# ---------------------------------------------------------------- 1. incidence
# In the sketch, c_0 passes through R02, R13, R24 and c_4 through R20, R31, R42,
# i.e. the c-wire through the a_i/b_j crossing is k = i - j + off (if 0 <= k < N).
triple = [(i, j, i - j + off) for i in range(N) for j in range(N)
          if 0 <= i - j + off < N]
print(f"[1] a-b crossings: {N*N}, of which triple points: {len(triple)}, "
      f"pairwise-only: {N*N - len(triple)}")
print(f"    closed form (3N^2+1)/4 = {(3*N*N + 1)//4}")
print(f"    distinct crossing sites in total: {len(triple) + 3*(N*N - len(triple))}")

# ------------------------------------------- 2. linear two-terminal devices
# One two-terminal conductance per wire pair of different families (K_{N,N,N}).
Gab = rng.uniform(0.1, 1.0, (N, N))   # a_i - b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # b_j - c_k
Gac = rng.uniform(0.1, 1.0, (N, N))   # a_i - c_k

# Full nodal (Laplacian) matrix, node order [a, b, c]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
sa, sb, sc = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

Va = rng.normal(size=N)
Vc = rng.normal(size=N)

# (2a) a and c driven, b held at virtual ground: current collected on b
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = -(L @ V)[sb]                      # current flowing into the b amplifiers
Ib_formula = Gab.T @ Va + Gbc @ Vc     # = [Gab^T | Gbc] [Va; Vc]
print(f"[2a] b grounded: max |I_b - (Gab^T Va + Gbc Vc)| = "
      f"{np.abs(Ib - Ib_formula).max():.2e}")

# (2b) a driven, c at virtual ground, b floating (Kron reduction over b)
Lbb = L[sb, sb]
Vb = np.linalg.solve(Lbb, -(L[sb, sa] @ Va))   # KCL at floating b nodes, Vc = 0
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[sc]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print(f"[2b] b floating: max |I_c - (Gac^T + Gbc^T Db^-1 Gab^T) Va| = "
      f"{np.abs(Ic - Ic_formula).max():.2e}")

# ----------------------------------- 3. three-terminal multiplying devices
# Idealised gated device at each triple point: I = G_ij * Va_i * Vc_k -> b_j
G = np.zeros((N, N))
for i, j, k in triple:
    G[i, j] = rng.uniform(0.1, 1.0)

def trigrid_bilinear(G, x, z):
    y = np.zeros(N)
    for i, j, k in triple:
        y[j] += G[i, j] * x[i] * z[k]
    return y

x, z = rng.normal(size=N), rng.normal(size=N)

# (3a) uniform weights -> cross-correlation of the two live input vectors
U = np.zeros((N, N))
for i, j, k in triple:
    U[i, j] = 1.0
y = trigrid_bilinear(U, x, z)
xc = np.correlate(z, x, mode="same")   # lags -2..2
print(f"[3a] uniform G: max |I_b - xcorr(z, x)[::-1]| = "
      f"{np.abs(y - xc[::-1]).max():.2e}")

# (3b) a and c driven by the same vector -> autocorrelation
y = trigrid_bilinear(U, x, x)
ac = np.correlate(x, x, mode="same")
print(f"[3b] x = z:     max |I_b - autocorr(x)[::-1]| = "
      f"{np.abs(y - ac[::-1]).max():.2e}")

# (3c) all b wires summed, programmable G -> banded quadratic/bilinear form x^T H z
H = np.zeros((N, N))
for i, j, k in triple:
    H[i, k] = G[i, j]
print(f"[3c] sum_j I_b = x^T H z: diff = "
      f"{abs(trigrid_bilinear(G, x, z).sum() - x @ H @ z):.2e}; "
      f"H bandwidth = {max(abs(i-k) for i, j, k in triple)}, "
      f"nonzeros = {np.count_nonzero(H)} of {N*N}")

# (3d) tensor support: how much of a general N x N x N tensor is reachable?
print(f"[3d] programmable entries of T_ijk: {len(triple)} of {N**3} "
      f"({100*len(triple)/N**3:.1f} %)")

# ------------------------------------- 4. completing the net / cyclic closure
# Parallelogram layout: N a-wires, N b-wires, 2N-1 c-wires covers all N^2 sites.
full = [(i, j, i - j + (N - 1)) for i in range(N) for j in range(N)]
print(f"[4a] N x N x (2N-1) layout: {len(full)} triple points "
      f"using {len({k for _, _, k in full})} c-wires")
# Tie c_k to c_{k+N} externally -> N c-wires, k = (i - j) mod N: a Latin square
Lsq = np.array([[(i - j) % N for j in range(N)] for i in range(N)])
latin = all(len(set(r)) == N for r in Lsq) and all(len(set(c)) == N for c in Lsq.T)
print(f"[4b] cyclic closure gives a Latin square: {latin}")
xp, zp = rng.normal(size=N), rng.normal(size=N)
y = np.array([sum(xp[i] * zp[(i - j) % N] for i in range(N)) for j in range(N)])
circ = np.real(np.fft.ifft(np.fft.fft(xp) * np.conj(np.fft.fft(zp))))
print(f"[4c] cyclic uniform tri-grid = circular correlation (FFT check): "
      f"{np.abs(y - circ).max():.2e}")
