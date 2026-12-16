import numpy as np
rng = np.random.default_rng(0)
N = 5
kidx = lambda i, j: i - j + 2
inside = lambda i, j: 0 <= kidx(i, j) < N

# ---------------- Regime 1: passive two-terminal memristors (delta at each node) -------------
# Each pair of families gets its own conductance matrix (zero where lines don't meet at a device site;
# here we allow devices at all 25 crossings of each pair, as in the drawing).
Gab, Gbc, Gca = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))   # Gab[i,j], Gbc[j,k], Gca[k,i]
Z = np.zeros((N, N))
# Full nodal conductance matrix over the 15 wires [a; b; c]  (a tripartite graph Laplacian)
W = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W

# (a) a held at virtual ground, drive b and c -> currents into a
Vb, Vc = rng.normal(size=N), rng.normal(size=N)
V = np.r_[np.zeros(N), Vb, Vc]
Ia = -(L @ V)[:N]
print("Regime 1a: I_a == Gab Vb + Gca^T Vc ?", np.allclose(Ia, Gab @ Vb + Gca.T @ Vc))

# (b) drive a, b at virtual ground, leave c FLOATING (I_c = 0): Kron reduction / Schur complement
Va = rng.normal(size=N)
Dc = np.diag(L[2*N:, 2*N:].diagonal())
Vc_float = np.linalg.solve(L[2*N:, 2*N:], -L[2*N:, :N] @ Va)        # c nodes settle
Ib = -(L[N:2*N, :N] @ Va + L[N:2*N, 2*N:] @ Vc_float)
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca                          # direct + two-hop path
print("Regime 1b: floating c gives I_b = (Gab^T + Gbc Dc^-1 Gca) Va ?", np.allclose(Ib, Geff @ Va))
print("  -> a matrix PRODUCT (normalised) appears in one physical settling step")

# Superposition check: output is linear in the *joint* input vector -> no x*y products possible
f = lambda vb, vc: -(L @ np.r_[np.zeros(N), vb, vc])[:N]
print("  superposition holds:", np.allclose(f(Vb, Vc), f(Vb, 0*Vc) + f(0*Vb, Vc)))

# ---------------- Regime 2: three-terminal nodes (memtransistor; c = gate, a-b = channel) -------
# Triode model: I_ds = g_ij * [ (Vg - Vt) Vds - Vds^2/2 ],  g_ij = programmable (memristive) state
Vt = 0.0
def node_current(g, Vg, Vd, Vs):
    Vds = Vd - Vs
    return g * ((Vg - Vt) * Vds - 0.5 * Vds**2)

g = np.ones((N, N))                     # uniform state first
y = rng.uniform(0, 0.2, N)              # small drive on b lines (keeps triode regime)
z = rng.uniform(0.5, 1.0, N)            # gate data on c lines

# Drive b with +y and (differential copy) -y, read a at virtual ground; subtract -> kills Vds^2 term
Ia = np.zeros(N)
for i in range(N):
    for j in range(N):
        if inside(i, j):
            k = kidx(i, j)
            Ia[i] += 0.5 * (node_current(g[i, j], z[k], y[j], 0) - node_current(g[i, j], z[k], -y[j], 0))
conv = np.convolve(y, z)                # full linear convolution, length 2N-1 = 9
print("\nRegime 2 (read a): I_a =", np.round(Ia, 4))
print("  np.convolve(y,z)[2:7] =", np.round(conv[2:7], 4), " match:", np.allclose(Ia, conv[2:7]))

# Drive a instead, read b -> cross-correlation
x = rng.uniform(0, 0.2, N)
Ib = np.zeros(N)
for i in range(N):
    for j in range(N):
        if inside(i, j):
            k = kidx(i, j)
            Ib[j] += 0.5 * (node_current(g[i, j], z[k], x[i], 0) - node_current(g[i, j], z[k], -x[i], 0))
corr = np.array([sum(x[i] * z[i - j + 2] for i in range(N) if inside(i, j)) for j in range(N)])
print("Regime 2 (read b): I_b == sum_i x_i z_(i-j+2)  (cross-correlation):", np.allclose(Ib, corr))

# With non-uniform programmed g: a 'weighted' convolution, i.e. a sparse 3-tensor T_ijk = g_ij * delta(k, i-j+2)
g = rng.uniform(0.2, 1, (N, N))
T = np.zeros((N, N, N))
for i in range(N):
    for j in range(N):
        if inside(i, j): T[i, j, kidx(i, j)] = g[i, j]
print("  programmable bilinear map I_a = T(.,y,z): tensor has", int((T > 0).sum()), "of", N**3, "entries")
