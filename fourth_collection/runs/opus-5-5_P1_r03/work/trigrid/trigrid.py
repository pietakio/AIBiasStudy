import numpy as np
rng = np.random.default_rng(0)
N = 5
# Triple points from the drawing: a-line i, b-line j, c-line k meet where k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), "of", N*N, "a-b crossings")
print("a-b only crossings (no c line):", [(i, j) for i in range(N) for j in range(N) if not 0 <= i-j+2 < N])

def laplacian(edges, n):
    L = np.zeros((n, n))
    for p, q, g in edges:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    return L
A = lambda i: i; B = lambda j: N + j; C = lambda k: 2*N + k

# ---- 1. Delta cell: memristors a-b, b-c, c-a at each triple point ----
gab, gbc, gca = (rng.uniform(0.1, 1, len(nodes)) for _ in range(3))
edges = []
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    edges += [(A(i), B(j), gab[n]), (B(j), C(k), gbc[n]), (C(k), A(i), gca[n])]
    Gab[i, j] = gab[n]; Gbc[j, k] = gbc[n]; Gac[i, k] = gca[n]
L = laplacian(edges, 3*N)
print("\nSparsity of G_ab (rows a, cols b):\n", (Gab > 0).astype(int))
print("Sparsity of G_bc (rows b, cols c):\n", (Gbc > 0).astype(int))
print("Sparsity of G_ac (rows a, cols c):\n", (Gac > 0).astype(int))

def solve(L, V_fixed):  # V_fixed: dict node->voltage; others float (zero net current)
    n = L.shape[0]; fx = list(V_fixed); fl = [m for m in range(n) if m not in V_fixed]
    V = np.zeros(n); V[fx] = list(V_fixed.values())
    if fl:
        V[fl] = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, fx)] @ V[fx])
    return V, L @ V   # L@V = current injected by sources into each terminal

Va = rng.uniform(0, 1, N)
# (a) drive a, ground b and c -> two matvecs at once
V, I = solve(L, {**{A(i): Va[i] for i in range(N)}, **{B(j): 0 for j in range(N)}, **{C(k): 0 for k in range(N)}})
print("\n(a) I_b == G_ab^T Va:", np.allclose(-I[N:2*N], Gab.T @ Va),
      "| I_c == G_ac^T Va:", np.allclose(-I[2*N:], Gac.T @ Va))
# (b) drive a, ground b, let c float -> direct path + two-hop product
V, I = solve(L, {**{A(i): Va[i] for i in range(N)}, **{B(j): 0 for j in range(N)}})
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
W_eff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("(b) floating c: I_b == [G_ab^T + G_bc D_c^-1 G_ac^T] Va:", np.allclose(-I[N:2*N], W_eff @ Va))
print("    effective matrix is dense?", (np.abs(W_eff) > 1e-12).all())
# linearity check: whatever you do, it's linear
V2 = rng.uniform(0, 1, N)
f = lambda v: -solve(L, {**{A(i): v[i] for i in range(N)}, **{B(j): 0 for j in range(N)}})[1][N:2*N]
print("    superposition holds:", np.allclose(f(Va + 2*V2), f(Va) + 2*f(V2)))

# ---- 2. Star (Y) cell: floating island joined to a, b, c by three memristors ----
ga, gb, gc = (rng.uniform(0.1, 1, len(nodes)) for _ in range(3))
edges = []
for n, (i, j, k) in enumerate(nodes):
    m = 3*N + n
    edges += [(A(i), m, ga[n]), (B(j), m, gb[n]), (C(k), m, gc[n])]
LY = laplacian(edges, 3*N + len(nodes))
t, s = np.arange(3*N), np.arange(3*N, LY.shape[0])
Lkron = LY[np.ix_(t, t)] - LY[np.ix_(t, s)] @ np.linalg.solve(LY[np.ix_(s, s)], LY[np.ix_(s, t)])
S = ga + gb + gc
GabY = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes): GabY[i, j] = ga[n]*gb[n]/S[n]
print("\nY-cell Kron-reduced a-b block == ga*gb/(ga+gb+gc):", np.allclose(-Lkron[:N, N:2*N], GabY))

# ---- 3. Gated cell (memtransistor / FeFET): c line is the gate of an a->b channel ----
# small-signal linear region: I = k_ij * (Vc - Vth_ij) * Va  -> bilinear in two *runtime* inputs
x = rng.uniform(0, 1, N); z = rng.uniform(0, 1, N)
kij = np.ones(len(nodes)); Vth = np.zeros(len(nodes))
Ib = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    Ib[j] += kij[n] * (z[k] - Vth[n]) * x[i]
ref = np.array([sum(x[i]*z[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
full = np.correlate(z, x, mode="full")  # lags -4..4
print("\nGated tri-grid with uniform weights: I_b[j] = sum_i x_i z_(i-j+2)")
print("  matches cross-correlation lags +2..-2:", np.allclose(Ib, ref), np.allclose(Ib, full[2:7][::-1]))
