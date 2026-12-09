"""Sanity checks for the tri-grid (three wire families, triangular lattice) idea.
Indexing follows the sketch: R_ij sits on a-line i and b-line j; the c-line through it is k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N, OFF = 5, 2
k_of = lambda i, j: i - j + OFF

# --- 1. incidence structure ---------------------------------------------------
triple = [(i, j) for i in range(N) for j in range(N) if 0 <= k_of(i, j) < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= k_of(i, j) < N]
print("triple points:", len(triple), " formula (3N^2+1)/4 =", (3*N*N+1)//4)
print("a-b crossings with no c-line:", ["R%d%d" % p for p in ab_only])
mask = np.zeros((N, N), bool)
for i, j in triple: mask[i, j] = True

# --- 2. two-terminal devices on all three pairings: still a linear network -----
Gab = rng.uniform(.1, 1, (N, N)) * mask            # a_i -- b_j
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j in triple:
    Gac[i, k_of(i, j)] = rng.uniform(.1, 1)        # a_i -- c_k
    Gbc[j, k_of(i, j)] = rng.uniform(.1, 1)        # b_j -- c_k
A = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                          # 15x15 Laplacian of the tripartite wire graph
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)
# (i) b and c both at virtual ground: two independent MVMs from one input
V = np.zeros(3*N); V[a] = Va; I = L @ V
print("b,c grounded: I_b = -Gab^T Va ?", np.allclose(I[b], -Gab.T @ Va), "| I_c = -Gac^T Va ?", np.allclose(I[c], -Gac.T @ Va))
# (ii) b floating, c grounded: Kron reduction (Schur complement)
Lbb = L[b, b]; Vb = np.linalg.solve(Lbb, -L[b, a] @ Va)
V = np.zeros(3*N); V[a] = Va; V[b] = Vb; I = L @ V
S = L[c, a] - L[c, b] @ np.linalg.solve(Lbb, L[b, a])
print("b floating: I_c = Schur(L) Va ?", np.allclose(I[c], S @ Va), "| KCL on b:", np.allclose(I[b], 0))
print("   L_bb diagonal (no b-b devices)?", np.allclose(Lbb, np.diag(np.diag(Lbb))))
# (iii) b and c floating, drive a0 vs a1..: internal block is NOT diagonal -> passive inversion of an M-matrix
Lint = L[N:, N:]
print("b,c floating: internal block diagonal?", np.allclose(Lint, np.diag(np.diag(Lint))), "| cond =", round(np.linalg.cond(Lint + 1e-12*np.eye(2*N)), 1) if False else "(singular unless something is grounded)")

# --- 3. three-terminal multiplying device at each triple point ------------------
# I_ij = W_ij * Vc_k(i,j) * (Va_i - Vb_j), b-lines at virtual ground
W = rng.uniform(.1, 1, (N, N)) * mask
def toeplitz_of(c):
    T = np.zeros((N, N))
    for i, j in triple: T[i, j] = c[k_of(i, j)]
    return T
def out_b(a, c, W=W): return (W * toeplitz_of(c)).T @ a
av, cv = rng.normal(size=N), rng.normal(size=N)
brute = np.array([sum(W[i, j]*av[i]*cv[k_of(i, j)] for i in range(N) if mask[i, j]) for j in range(N)])
print("gated: I_b = (W o T(c))^T a ?", np.allclose(out_b(av, cv), brute))
# bilinearity
a2, c2 = rng.normal(size=N), rng.normal(size=N)
print("   bilinear in (a,c)?", np.allclose(out_b(av+a2, cv), out_b(av, cv)+out_b(a2, cv)) and np.allclose(out_b(av, cv+c2), out_b(av, cv)+out_b(av, c2)))
# uniform weights -> cross-correlation
full = np.correlate(av, cv, mode="full")           # lags -(N-1)..(N-1)
got = out_b(av, cv, W=mask.astype(float))
# I_b[j] = sum_i a_i c_{i-j+2}  -> correlation at lag (j-2)
ref = np.array([sum(av[i]*cv[i-j+OFF] for i in range(N) if 0 <= i-j+OFF < N) for j in range(N)])
lagidx = [(N-1) + (j-OFF) for j in range(N)]
print("   W=1: I_b = cross-correlation(a,c) at lags -2..2 ?", np.allclose(got, ref) and np.allclose(got, full[lagidx]))
# one-hot c -> shift
for k in range(N):
    e = np.zeros(N); e[k] = 1
    o = out_b(np.arange(1, N+1.), e, W=mask.astype(float))
    print(f"   c = e_{k}: a=[1..5] ->", o.astype(int))
# sneak-path check: with one c-line enabled, does any a- or b-line carry >1 enabled device?
ok = all(max((toeplitz_of(np.eye(N)[k]) * mask).sum(0).max(), (toeplitz_of(np.eye(N)[k]) * mask).sum(1).max()) <= 1 for k in range(N))
print("   single c-line enabled => at most one live device per a-line and per b-line?", ok)

# --- 4. cyclic (torus) version: circulant, diagonalised by the DFT ---------------
M = 7
def cyc(a, c): return np.array([sum(a[i]*c[(i-j) % M] for i in range(M)) for j in range(M)])
x, y = rng.normal(size=M), rng.normal(size=M)
viafft = np.real(np.fft.ifft(np.fft.fft(x) * np.conj(np.fft.fft(y))))
print("cyclic: output = IFFT(FFT(a) conj FFT(c)) ?", np.allclose(cyc(x, y), viafft))
