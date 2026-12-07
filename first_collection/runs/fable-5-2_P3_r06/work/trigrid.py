"""Tri-grid memristor array: quick checks of what the topology computes.
Indexing follows Rachel's sketch: a_i (red), b_j (yellow), c_k (green),
node R_ij sits on c-line k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(nodes), "of", N * N, "a-b crossings")

# ---------- 1. passive linear star (Y) at every triple point ----------
M = len(nodes); nW = 3 * N
g = rng.uniform(0.5, 2.0, size=(M, 3))           # g_a, g_b, g_c per node
L = np.zeros((nW + M, nW + M))
for m, (i, j, k) in enumerate(nodes):
    for wire, gg in zip((i, N + j, 2 * N + k), g[m]):
        c = nW + m
        L[wire, wire] += gg; L[c, c] += gg; L[wire, c] -= gg; L[c, wire] -= gg
# Kron-reduce the floating star centres -> 15-terminal network
Lw = L[:nW, :nW] - L[:nW, nW:] @ np.linalg.solve(L[nW:, nW:], L[nW:, :nW])
# compare with Y-Delta formula
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for m, (i, j, k) in enumerate(nodes):
    ga, gb, gc = g[m]; s = ga + gb + gc
    Gab[i, j] = ga * gb / s; Gbc[j, k] = gb * gc / s; Gac[i, k] = ga * gc / s
print("Y-Delta matches Kron reduction:",
      np.allclose(-Lw[:N, N:2*N], Gab) and np.allclose(-Lw[N:2*N, 2*N:], Gbc) and np.allclose(-Lw[:N, 2*N:], Gac))
print("no a-a / b-b / c-c coupling:", all(np.allclose(B - np.diag(np.diag(B)), 0)
      for B in (Lw[:N, :N], Lw[N:2*N, N:2*N], Lw[2*N:, 2*N:])))

def Ib(Va, Vc):                                  # b-lines at virtual ground
    V = np.concatenate([Va, np.zeros(N), Vc]); return -(Lw @ V)[N:2*N]
Va, Vc = rng.normal(size=N), rng.normal(size=N)
print("superposition holds (no a*c cross term):", np.allclose(Ib(Va, Vc), Ib(Va, 0*Vc) + Ib(0*Va, Vc)))
print("  and I_b = Gab^T Va + Gbc Vc:", np.allclose(Ib(Va, Vc), Gab.T @ Va + Gbc @ Vc))

# floating c family: effective a->b matrix is a Schur complement
Dc = np.diag(Lw[2*N:, 2*N:])
Geff = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
idx = list(range(2 * N)); c = list(range(2 * N, 3 * N))
Lred = Lw[np.ix_(idx, idx)] - Lw[np.ix_(idx, c)] @ np.linalg.solve(Lw[np.ix_(c, c)], Lw[np.ix_(c, idx)])
print("floating-c: G_eff = Gab + Gac Dc^-1 Gcb:", np.allclose(-Lred[:N, N:], Geff))

# ---------- 2. multiplicative node: c-line gates the a-b memristor ----------
def gated(W, x, z, wrap=False):
    y = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = i - j + off
            if wrap: k %= N
            if 0 <= k < N: y[j] += W[i, j] * x[i] * z[k]
    return y
x, z = rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
print("hexagon, W=1  ->  'same' convolution of x with reversed z:",
      np.allclose(gated(ones, x, z), np.convolve(x, z[::-1], mode="same")))
circ = np.real(np.fft.ifft(np.fft.fft(x) * np.conj(np.fft.fft(np.roll(z, -off)))))
print("wrapped c-lines, W=1 -> circular correlation (FFT check):", np.allclose(gated(ones, x, z, wrap=True), circ))
W = rng.uniform(0.5, 2, size=(N, N))
T = np.array([[z[i - j + off] if 0 <= i - j + off < N else 0 for j in range(N)] for i in range(N)])
print("general W: y = (W o Toeplitz(z))^T x:", np.allclose(gated(W, x, z), (W * T).T @ x))
print("Toeplitz(z) set by the c-lines:\n", np.round(T, 2))
