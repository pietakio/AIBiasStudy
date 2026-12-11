"""
Tri-grid (triangular lattice) resistive array — Richard's three-family crossbar.

Geometry:
  - N  a-lines (indexed i), N c-lines (indexed j).
  - Node (i,j) is where a_i crosses c_j.
  - b-lines run along anti-diagonals: b_m passes through all nodes with i+j = m.
    => M = 2N-1 b-lines cover the full rhombus (Richard's 5 b-lines = central band).
  - INCIDENCE CONSTRAINT: a_i, b_m, c_j are concurrent iff m = i + j.

Devices: at each node (i,j), up to three two-terminal memristors:
  g_ab[i,j] between a_i and b_{i+j}
  g_cb[i,j] between c_j and b_{i+j}
  g_ac[i,j] between a_i and c_j

Lines are ideal conductors => each line is one electrical node.
Solve the line-level Laplacian for arbitrary drive/float/virtual-ground configs.
"""
import numpy as np

rng = np.random.default_rng(42)

N = 5
M = 2 * N - 1           # b-lines m = 0..2N-2
NL = N + M + N          # total lines: [a_0..a_4 | b_0..b_8 | c_0..c_4]

def idx_a(i): return i
def idx_b(m): return N + m
def idx_c(j): return N + M + j

def build_laplacian(g_ab, g_cb, g_ac):
    L = np.zeros((NL, NL))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for j in range(N):
            m = i + j
            add(idx_a(i), idx_b(m), g_ab[i, j])
            add(idx_c(j), idx_b(m), g_cb[i, j])
            add(idx_a(i), idx_c(j), g_ac[i, j])
    return L

def solve(L, driven):   # driven: dict {line_index: voltage}
    """Returns (V, I) with I[k] = current the network DELIVERS INTO line k
    (what a transimpedance amp at virtual ground would measure)."""
    d = sorted(driven); f = [k for k in range(NL) if k not in driven]
    V = np.zeros(NL)
    vd = np.array([driven[k] for k in d])
    V[d] = vd
    if f:
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, d)] @ vd)
    I = -(L @ V)        # current absorbed by the source holding each line
    return V, I

# random device states
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_cb = rng.uniform(0.1, 1.0, (N, N))
g_ac = rng.uniform(0.1, 1.0, (N, N))
L = build_laplacian(g_ab, g_cb, g_ac)

x = rng.normal(size=N)   # input on a-lines
u = rng.normal(size=N)   # input on c-lines

# Effective line-to-line matrices implied by the geometry:
A = np.zeros((M, N));  C = np.zeros((M, N))     # b <- a   and   b <- c
for i in range(N):
    for j in range(N):
        A[i + j, i] += g_ab[i, j]
        C[i + j, j] += g_cb[i, j]

print("=" * 70)
print("MODE 1: fused multiply-add  I_b = A x + C u   (drive a & c, read b at 0V)")
drv = {idx_a(i): x[i] for i in range(N)}
drv.update({idx_c(j): u[j] for j in range(N)})
drv.update({idx_b(m): 0.0 for m in range(M)})
_, I = solve(L, drv)
Ib = np.array([I[idx_b(m)] for m in range(M)])
print("  max |I_b - (A x + C u)| =", np.max(np.abs(Ib - (A @ x + C @ u))))

print("\nMODE 1b: readout orthogonality — scramble all a<->c devices g_ac")
L2 = build_laplacian(g_ab, g_cb, rng.uniform(0.1, 1.0, (N, N)))
_, I2 = solve(L2, drv)
Ib2 = np.array([I2[idx_b(m)] for m in range(M)])
print("  change in I_b after scrambling g_ac:", np.max(np.abs(Ib - Ib2)))

print("\nMODE 2: signed weights per node (drive c with -x): I_b = (A - C') x")
drv2 = {idx_a(i): x[i] for i in range(N)}
drv2.update({idx_c(j): -x[j] for j in range(N)})
drv2.update({idx_b(m): 0.0 for m in range(M)})
_, I = solve(L, drv2)
Ib = np.array([I[idx_b(m)] for m in range(M)])
print("  max |I_b - (A - C) x| =", np.max(np.abs(Ib - (A @ x - C @ x))))

print("\nMODE 3: native convolution — program g_ab[i,j] = h[j] (constant along")
print("        each c-line => each tap h_k lives on ONE green wire)")
h = rng.normal(size=N) ** 2 + 0.05          # positive taps (use Mode 2 for signed)
g_conv = np.tile(h, (N, 1))                  # g_ab[i,j] = h[j]
Lc = build_laplacian(g_conv, np.zeros((N, N)), np.zeros((N, N)))
drv3 = {idx_a(i): x[i] for i in range(N)}
drv3.update({idx_b(m): 0.0 for m in range(M)})
drv3.update({idx_c(j): 0.0 for j in range(N)})   # ground unused lines
_, I = solve(Lc, drv3)
Ib = np.array([I[idx_b(m)] for m in range(M)])
print("  I_b            =", np.round(Ib, 6))
print("  np.convolve    =", np.round(np.convolve(h, x), 6))
print("  max error      =", np.max(np.abs(Ib - np.convolve(h, x))))

print("\nMODE 4: fan-out — one input, two projections at once (drive a; read b & c)")
drv4 = {idx_a(i): x[i] for i in range(N)}
drv4.update({idx_b(m): 0.0 for m in range(M)})
drv4.update({idx_c(j): 0.0 for j in range(N)})
_, I = solve(L, drv4)
Ib = np.array([I[idx_b(m)] for m in range(M)])
Ic = np.array([I[idx_c(j)] for j in range(N)])
print("  max |I_b - A x|      =", np.max(np.abs(B := Ib - A @ x)))
print("  max |I_c - G_ac^T x| =", np.max(np.abs(Ic - g_ac.T @ x)))

print("\nMODE 5: cyclic use of the SAME array as three different matrices")
for name, dIn, dOut, expect in [
    ("a->b", [idx_a(i) for i in range(N)], [idx_b(m) for m in range(M)], A @ x),
    ("c->b", [idx_c(j) for j in range(N)], [idx_b(m) for m in range(M)], C @ x),
    ("a->c", [idx_a(i) for i in range(N)], [idx_c(j) for j in range(N)], g_ac.T @ x),
]:
    drv5 = {k: x[q] for q, k in enumerate(dIn)}
    drv5.update({k: 0.0 for k in range(NL) if k not in dIn})  # all others grounded
    _, I = solve(L, drv5)
    out = np.array([I[k] for k in dOut])
    print(f"  {name}: max error = {np.max(np.abs(out - expect)):.3e}")
