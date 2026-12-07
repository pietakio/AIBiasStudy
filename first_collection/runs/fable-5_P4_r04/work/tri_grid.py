"""
Rachel's tri-grid: three wire families (a, b, c) on a triangular lattice.

Geometry:
  - a-lines: i = 0..n-1   (input voltages V_a = x)
  - c-lines: k = 0..n-1   (second family)
  - b-lines: j = 0..2n-2  (third family, threading the lattice)
  - A node exists at each (i, k); the b-line through it has index j = i + k.
    (trilinear constraint: i + k - j = 0)

Electrical model at each node: a "delta" of up to three memristors
  g_ab[i,k] between a_i and b_{i+k}
  g_bc[i,k] between b_{i+k} and c_k
  g_ac[i,k] between a_i and c_k

We simulate the FULL resistive network with finite wire resistance
(each wire = chain of segments, conductance gw per segment), sources
driving the a-line ends, and transimpedance (virtual-ground) readout
at the b-line and c-line ends. Then we compare to the ideal formulas.
"""
import numpy as np
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve

def solve_trigrid(n, x, g_ab, g_bc, g_ac, gw=1e4):
    """Full Kirchhoff solve. Returns (I_b, I_c) read at virtual grounds.
    Terminals: 3 per node: (i,k,layer) layer 0=a,1=b,2=c."""
    nb = 2*n - 1
    idx = lambda i, k, l: (i*n + k)*3 + l
    N = 3*n*n
    G = lil_matrix((N, N)); rhs = np.zeros(N)

    def add(p, q, g):            # conductance between two unknowns
        G[p,p]+=g; G[q,q]+=g; G[p,q]-=g; G[q,p]-=g
    def add_fix(p, g, V):        # conductance from unknown p to fixed V
        G[p,p]+=g; rhs[p]+=g*V

    for i in range(n):
        for k in range(n):
            if g_ab[i,k]: add(idx(i,k,0), idx(i,k,1), g_ab[i,k])
            if g_bc[i,k]: add(idx(i,k,1), idx(i,k,2), g_bc[i,k])
            if g_ac[i,k]: add(idx(i,k,0), idx(i,k,2), g_ac[i,k])

    # wire segments
    for i in range(n):           # a-wire i: nodes ordered by k; source at k=0 end
        add_fix(idx(i,0,0), gw, x[i])
        for k in range(n-1): add(idx(i,k,0), idx(i,k+1,0), gw)
    for k in range(n):           # c-wire k: nodes ordered by i; virtual gnd at i end
        add_fix(idx(n-1,k,2), gw, 0.0)
        for i in range(n-1): add(idx(i,k,2), idx(i+1,k,2), gw)
    for j in range(nb):          # b-wire j: nodes with i+k=j; virtual gnd at far end
        nodes = [(i, j-i) for i in range(n) if 0 <= j-i < n]
        add_fix(idx(*nodes[-1],1), gw, 0.0)
        for (p, q) in zip(nodes, nodes[1:]): add(idx(*p,1), idx(*q,1), gw)

    V = spsolve(csr_matrix(G), rhs)
    I_c = np.array([gw*(V[idx(n-1,k,2)] - 0.0) for k in range(n)])
    I_b = np.zeros(nb)
    for j in range(nb):
        nodes = [(i, j-i) for i in range(n) if 0 <= j-i < n]
        I_b[j] = gw*(V[idx(*nodes[-1],1)] - 0.0)
    return I_b, I_c

rng = np.random.default_rng(7)
n = 5
x = rng.uniform(-1, 1, n)                      # input signal on a-lines (volts)
gz = np.zeros((n, n))

print("="*64)
print("DEMO 1 - structural convolution (devices a->b, kernel h on c-lines)")
h = rng.uniform(0.1, 1.0, n)                   # kernel, programmed so that
g_ab = np.tile(h, (n, 1))                      # g_ab[i,k] = h[k]
I_b, I_c = solve_trigrid(n, x, g_ab, gz, gz)
conv = np.convolve(x, h)
print("  I_b (analog, mA-ish):", np.round(I_b, 4))
print("  np.convolve(x, h)  :", np.round(conv, 4))
print("  max rel. error with finite wire R:",
      f"{np.max(np.abs(I_b-conv))/np.max(np.abs(conv)):.2e}")

print("="*64)
print("DEMO 2 - one programmed array, TWO simultaneous projections")
g_ab = rng.uniform(0.1, 1, (n, n)); g_ac = rng.uniform(0.1, 1, (n, n))
I_b, I_c = solve_trigrid(n, x, g_ab, gz, g_ac)
ideal_c = g_ac.T @ x                                       # ordinary MVM (a->c)
ideal_b = np.array([sum(g_ab[i, j-i]*x[i] for i in range(n) if 0 <= j-i < n)
                    for j in range(2*n-1)])                # anti-diagonal MVM (a->b)
print("  I_c vs G_ac^T x  max err:", f"{np.max(np.abs(I_c-ideal_c)):.2e}")
print("  I_b vs diag-proj max err:", f"{np.max(np.abs(I_b-ideal_b)):.2e}")
print("  -> same input, same grid, two different linear maps AT ONCE")

print("="*64)
print("DEMO 3 - bilinear mode: b-lines as GATES (1T1R, transistor ohmic)")
# effective a->c conductance at node (i,k):  g[i,k] * y[i+k]
y = rng.uniform(0.2, 1.0, 2*n-1)               # second LIVE input on b-lines
g_ac_eff = np.fromfunction(lambda i, k: 1.0, (n, n)) * y[np.add.outer(np.arange(n), np.arange(n))]
I_b, I_c = solve_trigrid(n, x, gz, gz, g_ac_eff)
corr = np.array([sum(x[i]*y[i+k] for i in range(n)) for k in range(n)])
print("  I_c (analog)        :", np.round(I_c, 4))
print("  sliding dot <x,y>   :", np.round(corr, 4))
print("  max err:", f"{np.max(np.abs(I_c-corr)):.2e}")
print("  -> cross-correlation of two LIVE signals, zero reprogramming")
