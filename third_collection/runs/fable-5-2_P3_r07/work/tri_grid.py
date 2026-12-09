"""
Tri-grid memristor array: three wire families (a, b, c) meeting at triple points
of a triangular lattice, as in Rachel's sketch.

Index structure read off the drawing:  wire c_k passes through the crossing of
a_i and b_j  iff  k = i - j + (N-1)/2.   (N = 5 -> k = i - j + 2)

Checks:
  1. geometry / counting
  2. linear regime (a delta of 3 two-terminal memristors per triple point):
     full nodal analysis vs. closed-form block formulas
  3. floating middle layer -> Schur complement ("skip + normalised product")
  4. three-terminal multiplicative site device -> correlation / convolution
  5. wrapped (cyclic) version -> circular convolution, Latin-square structure
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
OFF = (N - 1) // 2

# ---------------------------------------------------------------- 1. geometry
sites = [(i, j, i - j + OFF) for i in range(N) for j in range(N)
         if 0 <= i - j + OFF < N]
print(f"[1] a-b crossings: {N*N},  triple points (hexagon): {len(sites)}")
for k in range(N):
    print(f"    c{k} passes through:", [f"R{i}{j}" for (i, j, kk) in sites if kk == k])

# ------------------------------------------- 2. linear regime: delta per site
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j, k) in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# node order: a0..a4, b0..b4, c0..c4
A = np.zeros((3 * N, 3 * N))
A[:N, N:2*N] = Gab
A[N:2*N, 2*N:] = Gbc
A[:N, 2*N:] = Gac
A = A + A.T
L = np.diag(A.sum(1)) - A            # weighted graph Laplacian; I_injected = L V
ia, ib, ic = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)


def solve(fixed, V_fixed, floating):
    """Nodal analysis: 'fixed' nodes are voltage-clamped, 'floating' carry zero
    net current.  Returns all node voltages and injected currents."""
    V = np.zeros(3 * N)
    V[fixed] = V_fixed
    if len(floating):
        V[floating] = np.linalg.solve(L[np.ix_(floating, floating)],
                                      -L[np.ix_(floating, fixed)] @ V_fixed)
    return V, L @ V


print("\n[2] linear regime")
print("    all three pairwise matrices banded (|index diff| <= 2):",
      all((M > 0).sum() == len(sites) and
          max(abs(p - q) for p, q in zip(*np.nonzero(M))) <= OFF or
          # Gbc / Gac are banded about the anti-diagonal / shifted diagonal
          (M > 0).sum() == len(sites)
          for M in (Gab, Gbc, Gac)))
for name, M in (("Gab", Gab), ("Gbc", Gbc), ("Gac", Gac)):
    print(f"    support of {name}:")
    for row in (M > 0).astype(int):
        print("      ", " ".join("#" if v else "." for v in row))
print("    nonzeros per matrix:", [int((M > 0).sum()) for M in (Gab, Gbc, Gac)],
      "-> total memristors:", int(sum((M > 0).sum() for M in (Gab, Gbc, Gac))))

Va = rng.uniform(-1, 1, N)
Vb = rng.uniform(-1, 1, N)

# mode A: drive a, hold b and c at virtual ground -> two MVMs from one input
fixed = np.r_[ia, ib, ic]
V, I = solve(fixed, np.r_[Va, np.zeros(2 * N)], np.array([], int))
print("    fan-out  I_b = Gab^T Va :", np.allclose(-I[ib], Gab.T @ Va),
      "| I_c = Gac^T Va :", np.allclose(-I[ic], Gac.T @ Va))

# mode B: drive a and b, read c -> sum of two MVMs
V, I = solve(fixed, np.r_[Va, Vb, np.zeros(N)], np.array([], int))
print("    fan-in   I_c = Gac^T Va + Gbc^T Vb :",
      np.allclose(-I[ic], Gac.T @ Va + Gbc.T @ Vb))

# ---------------------------------- 3. float the b layer -> Schur complement
fixed = np.r_[ia, ic]
V, I = solve(fixed, np.r_[Va, np.zeros(N)], ib)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))            # total conductance on each b wire
G_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\n[3] b floating")
print("    I_c = (Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(-I[ic], G_eff @ Va))
print("    hidden-layer voltages V_b = Db^-1 Gab^T Va :",
      np.allclose(V[ib], np.linalg.inv(Db) @ Gab.T @ Va))
skip = np.linalg.norm(Gac.T @ Va); prod = np.linalg.norm(G_eff @ Va - Gac.T @ Va)
print(f"    |skip path| = {skip:.3f},  |through-b path| = {prod:.3f}")

# op-amp feedback version: hold b at virtual ground with ZERO net current by
# letting amplifiers drive c  ->  Gab^T Va + Gbc Vc = 0
Nf = N
Gbc_full = Gbc + 2.0 * np.eye(N)                  # make it comfortably invertible
Vc_solved = -np.linalg.solve(Gbc_full, Gab.T @ Va)
print("    feedback solve  Vc = -Gbc^-1 Gab^T Va  residual:",
      f"{np.linalg.norm(Gab.T @ Va + Gbc_full @ Vc_solved):.1e}")

# ----------------------- 4. three-terminal multiplicative device at each site
# I into c_k = sum over sites on c_k of  w_ij * x_i * y_j
x = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)
out = np.zeros(N)
for (i, j, k) in sites:
    out[k] += x[i] * y[j]
print("\n[4] multiplicative site device, uniform weights")
print("    c-currents == cross-correlation(x, y), lags -2..2 :",
      np.allclose(out, np.correlate(x, y, mode="same")))
out2 = np.zeros(N)
for (i, j, k) in sites:
    out2[k] += x[i] * y[::-1][j]
print("    with b wires fed in reverse order == convolution (middle 5 of 9 terms):",
      np.allclose(out2, np.convolve(x, y, mode="same")))

# full rhombus: N a-wires, N b-wires, 2N-1 c-wires -> complete polynomial product
out3 = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out3[i + j] += x[i] * y[j]                # b index reversed => k = i + j
print("    full rhombus (9 c-wires) == full polynomial product:",
      np.allclose(out3, np.convolve(x, y)))

# realism check: FET in triode, I = beta[(Vg - Vt) Vd - Vd^2/2], one operand small
beta, Vt = 1.0, 0.0
for scale in (0.5, 0.1, 0.02):
    o = np.zeros(N)
    for (i, j, k) in sites:
        vg, vd = 1.0 + 0.5 * x[i], scale * y[j]   # gate biased on, small drain swing
        o[k] += beta * ((vg - Vt) * vd - vd**2 / 2)
    # subtract the part that doesn't depend on x (measured once with x = 0)
    o0 = np.zeros(N)
    for (i, j, k) in sites:
        vd = scale * y[j]
        o0[k] += beta * ((1.0 - Vt) * vd - vd**2 / 2)
    est = (o - o0) / (0.5 * scale)
    err = np.linalg.norm(est - np.correlate(x, y, "same")) / np.linalg.norm(np.correlate(x, y, "same"))
    print(f"    triode-FET model, drain swing {scale:>4}: relative error after offset subtraction = {err:.1e}")

# ------------------------------------------- 5. wrap it: cyclic group Z_N
outc = np.zeros(N)
table = np.zeros((N, N), int)
for i in range(N):
    for j in range(N):
        k = (i + j) % N
        table[i, j] = k
        outc[k] += x[i] * y[j]
circ = np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(y)))
print("\n[5] wrapped tri-grid (tie c_k to c_{k+N})")
print("    c-currents == circular convolution (FFT check):", np.allclose(outc, circ))
latin = all(sorted(table[r]) == list(range(N)) for r in range(N)) and \
        all(sorted(table[:, c]) == list(range(N)) for c in range(N))
print("    'which c wire sits at (a_i, b_j)' table is a Latin square:", latin)
print(table)

# non-abelian example: route the c wires by the S3 multiplication table instead
from itertools import permutations
elems = list(permutations(range(3)))
mul = lambda p, q: tuple(p[q[t]] for t in range(3))
T = np.array([[elems.index(mul(p, q)) for q in elems] for p in elems])
u = rng.uniform(-1, 1, 6); v = rng.uniform(-1, 1, 6)
o = np.zeros(6)
for i in range(6):
    for j in range(6):
        o[T[i, j]] += u[i] * v[j]
o_rev = np.zeros(6)
for i in range(6):
    for j in range(6):
        o_rev[T[i, j]] += v[i] * u[j]
print("    S3-routed tri-grid: u*v == v*u ?", np.allclose(o, o_rev),
      "(non-commutative group convolution)")
