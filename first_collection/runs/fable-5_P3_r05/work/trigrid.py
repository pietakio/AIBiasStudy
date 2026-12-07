"""
Tri-grid (triangular) memristor crossbar — full Kirchhoff nodal analysis.

Geometry: three wire families a_i, b_j, c_k. Lines a_i, b_j, c_k are
concurrent iff i + j = k (triple points). At each triple point (i,j) we
place a 'delta' of three memristors: g_ab, g_ac, g_bc.

We model every wire as a resistive chain (terminal + one node per triple
point, segment resistance r_w), so this is an honest circuit solve, not
the idealized formula.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5                      # a-lines and b-lines; c-lines number 2N-1
rng = np.random.default_rng(7)
r_w = 1e-4                 # wire segment resistance (ohms)
gw = 1.0 / r_w

def build_and_solve(g_ab, g_ac, g_bc, x, y, vc=None):
    """Solve the full network. a-terminals driven at x, b-terminals at y,
    c-terminals at vc (default: virtual ground, i.e. TIA readout).
    Returns current flowing INTO each c terminal."""
    nodes = {}
    def nid(name):
        if name not in nodes:
            nodes[name] = len(nodes)
        return nodes[name]

    edges = []
    # a-wires: terminal Ta_i -> crossings (a,i,j) for j=0..N-1
    for i in range(N):
        chain = [('Ta', i)] + [('a', i, j) for j in range(N)]
        for u, v in zip(chain[:-1], chain[1:]):
            edges.append((nid(u), nid(v), gw))
    # b-wires
    for j in range(N):
        chain = [('Tb', j)] + [('b', i, j) for i in range(N)]
        for u, v in zip(chain[:-1], chain[1:]):
            edges.append((nid(u), nid(v), gw))
    # c-wires: c_k passes through triple points with i+j=k
    for k in range(2 * N - 1):
        pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
        chain = [('Tc', k)] + [('c', i, j) for (i, j) in pts]
        for u, v in zip(chain[:-1], chain[1:]):
            edges.append((nid(u), nid(v), gw))
    # device delta at each triple point
    for i in range(N):
        for j in range(N):
            na, nb, nc = nid(('a', i, j)), nid(('b', i, j)), nid(('c', i, j))
            if g_ab[i, j] > 0: edges.append((na, nb, g_ab[i, j]))
            if g_ac[i, j] > 0: edges.append((na, nc, g_ac[i, j]))
            if g_bc[i, j] > 0: edges.append((nb, nc, g_bc[i, j]))

    M = len(nodes)
    G = np.zeros((M, M))
    for n1, n2, g in edges:
        G[n1, n1] += g; G[n2, n2] += g
        G[n1, n2] -= g; G[n2, n1] -= g

    if vc is None:
        vc = np.zeros(2 * N - 1)
    fixedV = {}
    for i in range(N): fixedV[nid(('Ta', i))] = x[i]
    for j in range(N): fixedV[nid(('Tb', j))] = y[j]
    for k in range(2 * N - 1): fixedV[nid(('Tc', k))] = vc[k]

    fix = np.array(sorted(fixedV))
    free = np.array([n for n in range(M) if n not in fixedV])
    V = np.zeros(M)
    V[fix] = [fixedV[n] for n in fix]
    V[free] = np.linalg.solve(G[np.ix_(free, free)],
                              -G[np.ix_(free, fix)] @ V[fix])

    I_c = np.zeros(2 * N - 1)
    for k in range(2 * N - 1):
        pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
        first = nid(('c', pts[0][0], pts[0][1]))
        I_c[k] = (V[first] - fixedV[nid(('Tc', k))]) * gw
    return I_c

# ---------------------------------------------------------------
# EXPERIMENT 1: fused dual MVM  I_c = A x + B y  in one shot
# ---------------------------------------------------------------
g_ab = rng.uniform(0.05, 0.2, (N, N))
g_ac = rng.uniform(0.05, 0.2, (N, N))
g_bc = rng.uniform(0.05, 0.2, (N, N))
x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)

I_c = build_and_solve(g_ab, g_ac, g_bc, x, y)

# ideal prediction: I_c[k] = sum over triple points on c_k
A = np.zeros((2 * N - 1, N))   # maps x -> I_c
B = np.zeros((2 * N - 1, N))   # maps y -> I_c
for k in range(2 * N - 1):
    for i in range(N):
        j = k - i
        if 0 <= j < N:
            A[k, i] = g_ac[i, j]
            B[k, j] = g_bc[i, j]
I_pred = A @ x + B @ y

print("EXPERIMENT 1: one-shot fused operation I_c = A x + B y")
print("  circuit solve :", np.array2string(I_c, precision=5))
print("  A x + B y     :", np.array2string(I_pred, precision=5))
print("  max rel. error: %.2e  (nonzero due to finite wire resistance)"
      % (np.max(np.abs(I_c - I_pred)) / np.max(np.abs(I_pred))))

# ---------------------------------------------------------------
# EXPERIMENT 2: native convolution via broadcast-programmed kernel
# g_ac(i,j) = g0 * w[j]  (every device on line b_j programmed in ONE
# parallel write pulse using b_j as the program line)
# ---------------------------------------------------------------
w = np.array([0.1, 0.3, 1.0, 0.3, 0.1])     # kernel, stored on b-lines
sig = np.array([0.2, -0.5, 1.0, 0.7, -0.3]) # input signal on a-lines
g0 = 0.1
g_ac2 = g0 * np.tile(w, (N, 1))             # g_ac[i,j] = g0*w[j]
zero = np.zeros((N, N))

I_conv = build_and_solve(zero, g_ac2, zero, sig, np.zeros(N))
ideal = g0 * np.convolve(sig, w)

print("\nEXPERIMENT 2: convolution read out on the c-lines")
print("  circuit I_c     :", np.array2string(I_conv, precision=5))
print("  g0*(sig * w)    :", np.array2string(ideal, precision=5))
print("  max rel. error  : %.2e"
      % (np.max(np.abs(I_conv - ideal)) / np.max(np.abs(ideal))))

# ---------------------------------------------------------------
# Figure: the tri-grid geometry + convolution result
# ---------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))

u = np.array([1.0, 0.0])
v = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: i * u + j * v
for i in range(N):   # a-lines (constant i)
    p0, p1 = P(i, -0.7), P(i, N - 0.3)
    ax1.plot(*zip(p0, p1), color='crimson', lw=2, alpha=0.75)
    ax1.annotate(f'$a_{i}$', p1 + [0, .15], color='crimson', ha='center')
for j in range(N):   # b-lines (constant j)
    p0, p1 = P(-0.7, j), P(N - 0.3, j)
    ax1.plot(*zip(p0, p1), color='goldenrod', lw=2, alpha=0.85)
    ax1.annotate(f'$b_{j}$', p1 + [0.25, 0], color='goldenrod', va='center')
for k in range(2 * N - 1):  # c-lines (i+j = k)
    pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
    d = u - v
    p0 = P(*pts[0]) - 0.45 * d
    p1 = P(*pts[-1]) + 0.45 * d
    ax1.plot(*zip(p0, p1), color='seagreen', lw=2, alpha=0.75)
    ax1.annotate(f'$c_{k}$', p1 + [0.1, -0.12], color='seagreen', fontsize=8)
for i in range(N):
    for j in range(N):
        ax1.plot(*P(i, j), 'ko', ms=6)
ax1.set_title('Tri-grid: $a_i,b_j,c_k$ concurrent $\\Leftrightarrow$ $i+j=k$\n'
              '(black dots = triple points, one device delta each)')
ax1.set_aspect('equal'); ax1.axis('off')

kk = np.arange(2 * N - 1)
ax2.bar(kk - 0.18, I_conv, width=0.36, color='seagreen',
        label='circuit: $I_{c_k}$ (full Kirchhoff solve)')
ax2.bar(kk + 0.18, ideal, width=0.36, color='gray', alpha=0.6,
        label='ideal: $g_0\\,(x * w)_k$')
ax2.set_xlabel('c-line index $k$'); ax2.set_ylabel('current (A)')
ax2.set_title('One-shot analog convolution read on the $c$ family')
ax2.legend(); ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig('trigrid_results.png', dpi=140)
print("\nsaved figure -> trigrid_results.png")
