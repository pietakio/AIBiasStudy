"""Tri-grid crossbar: sanity checks for the 5-5-5 layout in the sketch.

Index convention taken from the drawing: node R_ij is where a_i crosses b_j,
and the c-line through that point is k = i - j + 2 (c2 runs along R00..R44).
"""
import numpy as np

rng = np.random.default_rng(0)
N, OFF = 5, 2

# ---------- 1. geometry ----------
crossings = [(i, j, i - j + OFF) for i in range(N) for j in range(N)]
triple = [(i, j, k) for i, j, k in crossings if 0 <= k < N]
print(f"a-b crossings: {len(crossings)}, triple points: {len(triple)}, "
      f"a-b only: {len(crossings) - len(triple)}")
print("a-b only:", [f"R{i}{j}" for i, j, k in crossings if not 0 <= k < N])

# ---------- 2. passive two-terminal devices (three per node) ----------
Gab, Gbc, Gca = (np.zeros((N, N)) for _ in range(3))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

A = np.zeros((3 * N, 3 * N))
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
A[a, b], A[b, c], A[c, a] = Gab, Gbc, Gca
A = A + A.T
L = np.diag(A.sum(1)) - A          # terminal currents = L @ terminal voltages

Va = rng.normal(size=N)

# 2a. a driven, b and c at virtual ground: two matrix products at once
V = np.concatenate([Va, np.zeros(2 * N)])
I = -L @ V                         # current delivered into grounded lines
print("\nfan-out  I_b = Gab^T Va :", np.allclose(I[b], Gab.T @ Va))
print("fan-out  I_c = Gca Va   :", np.allclose(I[c], Gca @ Va))

# 2b. a driven, c grounded, b floating: full nodal solve vs closed form
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_solve = -(L @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating b: I_c = (Gca + Gbc^T Db^-1 Gab^T) Va :",
      np.allclose(Ic_solve, Ic_formula))
P = np.linalg.inv(Db) @ Gab.T
print("floating b-lines sit at a weighted average, row sums of P <= 1:",
      np.round(P.sum(1), 3))

# ---------- 3. multiplicative (gated) node ----------
# a_i gates the b_j -> c_k channel: i_node = W_ij * a_i * (b_j - c_k), c at 0
va, vb = rng.normal(size=N), rng.normal(size=N)


def gated_Ic(W, nodes, n_c):
    Ic = np.zeros(n_c)
    for i, j, k in nodes:
        Ic[k] += W[i, j] * va[i] * vb[j]
    return Ic


Ic = gated_Ic(np.ones((N, N)), triple, N)
corr = np.correlate(va, vb, "full")        # lag = i - j, index = lag + N - 1
print("\ngated, W=1: I_c[k] = cross-correlation at lag k-2 :",
      np.allclose(Ic, corr[OFF:OFF + N]))
print("centre line c2 = dot product a.b :", np.isclose(Ic[2], va @ vb))

W = rng.uniform(0.1, 1.0, (N, N))
Ic_w = gated_Ic(W, triple, N)
diag_sums = np.array([np.trace(W * np.outer(va, vb), offset=-(k - OFF))
                      for k in range(N)])
print("gated, general W: I_c[k] = k-th diagonal sum of W o (a b^T) :",
      np.allclose(Ic_w, diag_sums))

# parallelogram patch: all 25 crossings, 2N-1 c-lines -> full correlation
para = [(i, j, i - j + N - 1) for i in range(N) for j in range(N)]
Ic_full = gated_Ic(np.ones((N, N)), para, 2 * N - 1)
print("parallelogram (9 c-lines): full correlation :",
      np.allclose(Ic_full, corr))

# tie c-lines whose lags agree mod N -> circular correlation
circ = np.zeros(N)
for k, val in enumerate(Ic_full):
    circ[(k - (N - 1)) % N] += val
fft = np.fft.ifft(np.fft.fft(va) * np.conj(np.fft.fft(vb))).real
print("tie c_k to c_(k+N): circular correlation (matches FFT) :",
      np.allclose(circ, fft))
