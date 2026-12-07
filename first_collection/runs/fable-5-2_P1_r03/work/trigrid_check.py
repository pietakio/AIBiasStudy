"""Sanity checks for the tri-grid (three wire families a, b, c) crossbar idea.
Indexing follows the sketch: wire c_k passes through the a_i/b_j crossing when k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
kof = lambda i, j: i - j + 2

# 1. geometry: which a-b crossings are true triple points?
triple = [(i, j, kof(i, j)) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= kof(i, j) < N]
print("triple points:", len(triple), " a-b-only crossings:", pair_only)

# 2. two-terminal devices on every pair at each triple point (a delta of 3 memristors per site)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
# full Laplacian, node order a, b, c
A = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
Va = rng.uniform(-1, 1, N)
# a driven, c at virtual ground, b floating: solve KCL on b
Lbb = L[N:2*N, N:2*N]; Lba = L[N:2*N, :N]
Vb = np.linalg.solve(Lbb, -Lba @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_full = -(L @ V)[2*N:]                      # current flowing into the c wires
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Meff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("floating-b: max |I_c(nodal) - (Gac^T + Gbc^T D^-1 Gab^T) Va| =", np.abs(Ic_full - Meff @ Va).max())
print("each floating b wire sits at a conductance-weighted average: Vb in [%.3f, %.3f], Va in [%.3f, %.3f]"
      % (Vb.min(), Vb.max(), min(Va.min(), 0), max(Va.max(), 0)))

# 3. one three-terminal (gated) device per triple point: channel a_i -> b_j, gate on c_k
def Ib(a, c, w=None, ideal=True, Vt=0.0):
    out = np.zeros(N)
    for i, j, k in triple:
        wij = 1.0 if w is None else w[i, j]
        if ideal:
            out[j] += wij * c[k] * a[i]
        else:  # square-law FET in triode, source = b wire at 0 V
            vov = max(c[k] - Vt, 0.0); vds = a[i]
            out[j] += wij * (vov * vds - 0.5 * vds**2) if vds < vov else wij * 0.5 * vov**2
    return out
a = rng.uniform(0, 1, N); c = rng.uniform(0, 1, N)
full = np.correlate(c, a, mode="full")        # lags -(N-1)..(N-1)
# I_b[j] = sum_i a_i c_{i-j+2}  ->  cross-correlation at lag (2 - j)
ref = np.array([sum(a[i] * c[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("gated, ideal: I_b =", np.round(Ib(a, c), 4))
print("xcorr(a,c) lags 2..-2 =", np.round(ref, 4), "| matches np.correlate:", np.allclose(ref, full[N-1+2::-1][:N]))
# one-hot in, one-hot out: the lattice is an addition/subtraction table
for i, k in [(1, 3), (4, 2), (2, 0)]:
    e_a = np.eye(N)[i]; e_c = np.eye(N)[k]
    print(f"one-hot a_{i}, c_{k} -> b index", int(np.argmax(Ib(e_a, e_c))), "(expected j = i-k+2 =", i - k + 2, ")")
# reading on a while driving b and c gives a true convolution: i = j + k - 2
conv = np.convolve(a, c)                      # reuse a as 'b' drive for the check
Ia = np.array([sum(a[j] * c[i - j + 2] for j in range(N) if 0 <= i - j + 2 < N) for i in range(N)])
print("drive b,c / read a = central part of convolution:", np.allclose(Ia, conv[2:2+N]))
# realistic device: how small must the signal be for the product to stay clean?
for scale in (0.5, 0.1, 0.02):
    a_s = a * scale; c_s = 0.5 + 0.5 * c       # gate overdrive 0.5..1 V, drain signal scaled
    err = np.abs(Ib(a_s, c_s, ideal=False) - Ib(a_s, c_s)).max() / np.abs(Ib(a_s, c_s)).max()
    print(f"square-law FET, drain signal <= {scale:4.2f} V: worst-case deviation from ideal product = {100*err:.1f}%")
