import numpy as np
rng = np.random.default_rng(0)
N = 5; off = 2
# Node (i,j) on a_i x b_j; c-line through it: k = i - j + 2 (read from sketch)
nodes = [(i, j, i-j+off) for i in range(N) for j in range(N) if 0 <= i-j+off < N]
print("triple-intersection nodes:", len(nodes), "of", N*N, "a-b crossings")
print("a-b crossings without a c-line:", [(i,j) for i in range(N) for j in range(N) if not 0<=i-j+off<N])

# Each node: star (Y) of three conductances to a, b, c -> equivalent delta
def star_to_delta(ga, gb, gc):
    s = ga+gb+gc
    return ga*gb/s, gb*gc/s, ga*gc/s
Gab = np.zeros((N,N)); Gbc = np.zeros((N,N)); Gac = np.zeros((N,N))
for i,j,k in nodes:
    ga, gb, gc = rng.uniform(1e-5, 1e-4, 3)
    dab, dbc, dac = star_to_delta(ga, gb, gc)
    Gab[i,j] += dab; Gbc[j,k] += dbc; Gac[i,k] += dac

# Full 15-terminal Laplacian
Z = np.zeros((N,N))
G = np.block([[Z, Gab, Gac],[Gab.T, Z, Gbc],[Gac.T, Gbc.T, Z]])
L = np.diag(G.sum(1)) - G

# Mode A: drive a and c, b at virtual ground -> I_b = Gab^T Va + Gbc Vc (sum of two sparse MVMs)
Va = rng.uniform(-.2,.2,N); Vc = rng.uniform(-.2,.2,N)
V = np.r_[Va, np.zeros(N), Vc]
Ib = -(L @ V)[N:2*N]
print("Mode A check:", np.allclose(Ib, Gab.T@Va + Gbc@Vc))

# Mode B: drive a, b virtual ground, c floating -> Schur complement (Kron reduction)
A = [*range(N)]; B = [*range(N,2*N)]; C = [*range(2*N,3*N)]
idx = A+B
Lred = L[np.ix_(idx,idx)] - L[np.ix_(idx,C)] @ np.linalg.solve(L[np.ix_(C,C)], L[np.ix_(C,idx)])
Geff = -Lred[:N, N:]
print("Effective a->b matrix with c floating (zero = no path):")
print((Geff > 1e-12).astype(int))
print("Direct a-b support:"); print((Gab > 0).astype(int))

# Mode C: multiplicative 3-terminal cell (c line gates the a-b conductance):
# I_b[j] = sum_i W[i,j] * x[i] * u[i-j+2]  -> correlation of two runtime vectors
x = rng.normal(size=N); u = rng.normal(size=N); W = np.ones((N,N))
I = np.array([sum(W[i,j]*x[i]*u[i-j+off] for i in range(N) if 0<=i-j+off<N) for j in range(N)])
corr = np.correlate(np.r_[np.zeros(N), u, np.zeros(N)], x, 'valid')  # brute-force reference
ref = np.array([sum(x[i]*u[i-j+off] for i in range(N) if 0<=i-j+off<N) for j in range(N)])
print("Mode C = windowed cross-correlation of x and u (lags -2..+2):", np.allclose(I, ref))
print("lags:", [ (j-off) for j in range(N)], "-> I_b:", np.round(I,3))
