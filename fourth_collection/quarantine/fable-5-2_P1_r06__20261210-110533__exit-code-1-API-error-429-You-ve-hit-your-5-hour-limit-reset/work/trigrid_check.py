"""Sanity checks for the tri-grid (three wire families at 0/60/120 degrees) idea."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# ---------- 1. Geometry: which (a_i, b_j, c_k) triples meet at a point? ----------
# b_j: horizontal lines y = j.  a_i: lines running upper-left -> lower-right.
# c_k: lines running lower-left -> upper-right.  Unit triangular lattice.
h = np.sqrt(3) / 2
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, h])     # triangular lattice basis
def line_intersect(p, d, q, e):                      # p + s d == q + t e
    s_, _ = np.linalg.solve(np.column_stack([d, -e]), q - p)
    return p + s_ * d
def a_b_crossing(i, j):          # a_i: through i*e1, direction e1-e2 (upper-left -> lower-right)
    return line_intersect(i * e1, e1 - e2, j * e2, e1)   # b_j: through j*e2, horizontal
def c_line_x_at(k, y):           # c_k: through (k-2)*e1, direction e2 (lower-left -> upper-right)
    return (k - 2) + y / np.tan(np.pi / 3)

triples, pair_only = [], []
for i in range(N):
    for j in range(N):
        p = a_b_crossing(i, j)
        ks = [k for k in range(N) if abs(c_line_x_at(k, p[1]) - p[0]) < 1e-9]
        (triples if ks else pair_only).append((i, j, ks[0] if ks else None))
print("1. GEOMETRY")
print(f"   a-b crossings: {N*N}, of which triple points: {len(triples)}, a-b only: {len(pair_only)}")
print("   k == i - j + 2 at every triple point:", all(k == i - j + 2 for i, j, k in triples))
print("   triple points per b-row:", [sum(1 for t in triples if t[1] == j) for j in range(N)])
print("   a-b-only crossings (i,j):", [(i, j) for i, j, _ in pair_only])
print(f"   general 3-tensor would need {N**3} couplings; formula (3N^2+1)/4 = {(3*N*N+1)//4}")

# ---------- 2. Passive two-terminal memristors between every crossing pair ----------
# Complete tripartite resistor network. Drive a, ground c, let b float.
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
def solve_passive(Va):
    n = 3 * N
    L = np.zeros((n, n))
    def add(u, v, g):
        L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
    for i in range(N):
        for j in range(N):
            add(i, N + j, Gab[i, j]); add(N + i, 2 * N + j, Gbc[i, j]); add(i, 2 * N + j, Gac[i, j])
    V = np.zeros(n); V[:N] = Va
    fl = slice(N, 2 * N)                       # floating b nodes
    V[fl] = np.linalg.solve(L[fl, fl], -L[fl, :N] @ Va)
    Ic = -(L @ V)[2 * N:]                      # current flowing into grounded c wires
    return V[fl], Ic
Va = rng.uniform(-1, 1, N)
Vb, Ic = solve_passive(Va)
D = Gab.sum(0) + Gbc.sum(1)
Geff = Gac.T + Gbc.T @ np.diag(1 / D) @ Gab.T
print("\n2. PASSIVE (two-terminal) CASE, b floating")
print("   nodal solve == (Gac^T + Gbc^T D^-1 Gab^T) Va :", np.allclose(Ic, Geff @ Va))
Va2 = rng.uniform(-1, 1, N)
print("   superposition holds (still linear):",
      np.allclose(solve_passive(Va + Va2)[1], Ic + solve_passive(Va2)[1]))

# feedback version: b at virtual ground, op-amps drive c  ->  Gab^T Va + Gbc Vc = 0
Vc = np.linalg.solve(Gbc, -Gab.T @ Va)
print("   feedback config solves Gbc Vc = -Gab^T Va, KCL residual:",
      f"{np.abs(Gab.T @ Va + Gbc @ Vc).max():.1e}")

# ---------- 3. Three-terminal device at each triple point (c = gate) ----------
a, c = rng.uniform(-1, 1, N), rng.uniform(0, 1, N)
W = np.zeros((N, N))
for i, j, k in triples: W[i, j] = 1.0
I_b = np.array([sum(W[i, j] * c[k] * a[i] for i, jj, k in triples if jj == j) for j in range(N)])
print("\n3. GATED (three-terminal) CASE, ideal multiplier, uniform weights")
print("   I_b            :", np.round(I_b, 4))
print("   correlate(a,c) :", np.round(np.correlate(a, c, mode='same'), 4))
print("   match:", np.allclose(I_b, np.correlate(a, c, mode='same')))
Wp = W * rng.uniform(0.1, 1, (N, N))
T = np.array([[c[i - j + 2] if 0 <= i - j + 2 < N else 0 for i in range(N)] for j in range(N)])
I_w = np.array([sum(Wp[i, j] * c[k] * a[i] for i, jj, k in triples if jj == j) for j in range(N)])
print("   programmable weights: I_b == (W^T o Toeplitz(c)) a :", np.allclose(I_w, (Wp.T * T) @ a))
I_q = np.array([sum(Wp[i, j] * a[k] * a[i] for i, jj, k in triples if jj == j) for j in range(N)])
I_q2 = np.array([sum(Wp[i, j] * (2*a)[k] * (2*a)[i] for i, jj, k in triples if jj == j) for j in range(N)])
print("   tie gate to input (c=a): doubling a scales output by", np.round(I_q2 / I_q, 3))

# ---------- 4. How good a multiplier is a triode-region transistor? ----------
print("\n4. TRIODE MULTIPLIER ERROR  I = beta[(Vg-Vt)Vds - Vds^2/2]")
for vds in (0.01, 0.05, 0.2):
    ov = 0.5
    print(f"   Vds={vds:4.2f} V, overdrive={ov} V -> deviation from ideal product: {vds/(2*ov)*100:.0f}%")
