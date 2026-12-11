"""Sanity checks for the tri-grid (3-family triangular crossbar) idea.
Wire families a, b, c with N wires each. From the sketch: c_k passes through
the a_i/b_j crossing when k = i - j + (N-1)/2."""
import numpy as np
rng = np.random.default_rng(0)
N, off = 5, 2

# --- 1. geometry: how many crossings are true triple points?
triples = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(triples), "| pairwise crossings:", 3 * N * N)

# --- 2. two-terminal (linear) devices between every crossing pair -> K_{N,N,N}
Gab, Gbc, Gac = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
n = 3 * N
A = np.zeros((n, n))
A[:N, N:2*N] = Gab; A[N:2*N, 2*N:] = Gbc; A[:N, 2*N:] = Gac
A = A + A.T
L = np.diag(A.sum(1)) - A                      # network Laplacian, I = L V
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, n)

# mode: drive a, float b, hold c at virtual ground, read currents into c
Va = rng.normal(size=N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)   # KCL on floating wires
Ic = -(L[c, a] @ Va + L[c, b] @ Vb)            # current delivered to c
Db = np.diag(A[b].sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("float-b mode matches  (Gca + Gcb Db^-1 Gba) Va :", np.allclose(Ic, Geff @ Va))

# mode: drive a, float b AND c, read voltages -> passive linear solve
f = slice(N, n)
Vf = np.linalg.solve(L[f, f], -L[f, a] @ Va)
P = np.linalg.solve(L[f, f], -L[f, a])
print("float-b,c: transfer matrix rows sum to 1 (absorption probs):",
      np.allclose(P.sum(1), 1), "| all entries >= 0:", (P >= 0).all())
print("  cond(L_ff) =", round(np.linalg.cond(L[f, f]), 2), " (a genuinely non-diagonal 10x10 solve)")

# --- 3. three-terminal multiplying device at each triple point
x, g = rng.normal(size=N), rng.normal(size=N)
out = np.zeros(N)
for i, j, k in triples:
    out[j] += x[i] * g[k]                      # unit weights
print("3-terminal mode == cross-correlation:", np.allclose(out, np.correlate(x, g, 'same')[::-1]),
      "/", np.allclose(out, np.correlate(x, g, 'same')))
