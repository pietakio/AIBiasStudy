import numpy as np
rng = np.random.default_rng(0)
N = 5
# Index rule read from the sketch: R00 lies on c2, R10 on c3, R01 on c1  ->  c = a - b + 2
nodes = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
print("triple points:", len(nodes), "of", N*N, "a-b crossings")
print("a-b crossings with no c-line:", [(a,b) for a in range(N) for b in range(N) if not 0 <= a-b+2 < N])

# ---------- 1. Passive pairwise memristors, all lines driven / virtual ground ----------
Gab, Gbc, Gca = (np.zeros((N, N)) for _ in range(3))
for a, b, c in nodes:
    Gab[a, b], Gbc[b, c], Gca[c, a] = rng.uniform(1, 10, 3)
print("\nG_ab sparsity (banded, |a-b|<=2):\n", (Gab > 0).astype(int))

# Full tripartite Laplacian (15x15)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
Va = rng.uniform(0, 1, N)
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])      # b, c at virtual ground
I = -L @ V                                                # current INTO the TIAs
print("I_b == G_ab^T Va :", np.allclose(I[N:2*N], Gab.T @ Va))
print("I_c == G_ca Va   :", np.allclose(I[2*N:], Gca @ Va))

# ---------- 2. c-lines left floating -> Schur complement (Kron reduction) ----------
Lff = L[2*N:, 2*N:]; Lfd = L[2*N:, :2*N]
Vd = np.concatenate([Va, np.zeros(N)])
Vc = -np.linalg.solve(Lff, Lfd @ Vd)
Ib_float = -(L[N:2*N, :2*N] @ Vd + L[N:2*N, 2*N:] @ Vc)
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))
Geff = Gab + Gca.T @ np.linalg.inv(Dc) @ Gbc.T
print("\nfloating c: I_b == (G_ab + G_ac D_c^-1 G_cb)^T Va :", np.allclose(Ib_float, Geff.T @ Va))
print("G_eff sparsity (no longer banded):\n", (np.abs(Geff) > 1e-12).astype(int))

# ---------- 3. Gated (memtransistor-like) devices: c-line voltage modulates G_ab ----------
# I_ab = W_ab * (g0 + k*Vc[c]) * (Va - Vb);   b at virtual ground
W = np.zeros((N, N)); 
for a, b, c in nodes: W[a, b] = 1.0       # uniform stored weights for clarity
x = rng.uniform(0, 1, N)                  # runtime vector on the c-lines
g0, k = 0.0, 1.0
Ib = np.zeros(N)
for a, b, c in nodes:
    Ib[b] += W[a, b] * (g0 + k * x[c]) * Va[a]
# Expected: I_b[j] = sum_a Va[a] * x[a - j + 2]  -> correlation of two runtime vectors
ref = np.array([sum(Va[a] * x[a - j + 2] for a in range(N) if 0 <= a - j + 2 < N) for j in range(N)])
print("\ngated: I_b[j] = sum_a Va[a] x[a-j+2] :", np.allclose(Ib, ref))
full = np.correlate(np.pad(Va, N), x, 'valid')   # full cross-correlation for comparison
print("matches central lags of np.correlate:", np.allclose(Ib, np.correlate(Va, x, 'full')[2:2+N]))
