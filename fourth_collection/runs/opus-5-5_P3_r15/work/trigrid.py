"""
Tri-grid (triangular-lattice) resistive array -- quick physics sandbox.

Geometry (matches Richard's sketch, N=5 lines per family):
  a_i : red lines (down-right),  b_j : yellow (horizontal),  c_k : green (up-right)
  Triple junctions exist where |i-j| <= 2, and the green line through (i,j) is k = i - j + 2.
  -> 19 nodes (a hexagon), each a_i/b_j/c_k pair meets at most once.

Model A (passive, linear): every node holds a Delta of 3 memristors (a-b, a-c, b-c).
  (Any Y/star cell is equivalent to some Delta by the Y-Delta transform.)
Model B (active): every node is a 3-terminal multiplier (memtransistor-like):
  current into c_k  = w_ij * x_i * y_j    (gate on a, drain on b, source on c)
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N, H = 5, 2
nodes = [(i, j, i - j + H) for i in range(N) for j in range(N) if abs(i - j) <= H]
print(f"{len(nodes)} triple junctions from {3*N} wires (a {N}x{N} crossbar has {N*N} from {2*N})")

# ---------- Model A: passive Delta cells ----------
gab, gac, gbc = (rng.uniform(0.1, 1.0, len(nodes)) for _ in range(3))
Gab, Gac, Gbc = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    Gab[i, j], Gac[i, k], Gbc[j, k] = gab[n], gac[n], gbc[n]

# Full 15x15 Laplacian over wire potentials (wires = a0..a4, b0..b4, c0..c4)
A, B, C = range(0, N), range(N, 2*N), range(2*N, 3*N)
L = np.zeros((3*N, 3*N))
def link(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for n, (i, j, k) in enumerate(nodes):
    link(A[i], B[j], gab[n]); link(A[i], C[k], gac[n]); link(B[j], C[k], gbc[n])

def solve(fixed, V_fixed):
    """Kirchhoff: wires in `fixed` held at V_fixed, others float. Returns (V, currents into fixed)."""
    fixed = np.array(fixed); free = np.setdiff1d(np.arange(3*N), fixed)
    V = np.zeros(3*N); V[fixed] = V_fixed
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V_fixed)
    I = L @ V           # net current injected by sources into each wire
    return V, I

x = rng.uniform(-1, 1, N)

# 1) drive a, hold b and c at virtual ground  -> two MVMs in one shot
V, I = solve(list(A) + list(B) + list(C), np.concatenate([x, np.zeros(2*N)]))
print("\n[1] a driven, b & c sensed:")
print("   I_b == -Gab^T x :", np.allclose(I[list(B)], -Gab.T @ x))
print("   I_c == -Gac^T x :", np.allclose(I[list(C)], -Gac.T @ x))

# 2) drive a, sense b, let c FLOAT -> Kron reduction = physical 'hidden layer'
V, I = solve(list(A) + list(B), np.concatenate([x, np.zeros(N)]))
D = np.diag(Gac.sum(0) + Gbc.sum(0))       # total conductance hanging on each c wire
W_eff = Gab.T + Gbc @ np.linalg.inv(D) @ Gac.T
print("\n[2] a driven, b sensed, c floating:")
print("   I_b == -(Gab^T + Gbc D^-1 Gac^T) x :", np.allclose(I[list(B)], -W_eff @ x))
print("   floating c voltages (convex mixes of inputs):", np.round(V[list(C)], 3))

# 3) superposition: no trilinear term can ever appear in a passive linear network
y = rng.uniform(-1, 1, N)
f = lambda v: solve(list(A)+list(B)+list(C), np.concatenate([v, np.zeros(2*N)]))[1]
print("\n[3] superposition holds (f(x+y)=f(x)+f(y)):", np.allclose(f(x+y), f(x)+f(y)))

# ---------- Model B: 3-terminal multiplying nodes ----------
w = np.ones(len(nodes))
xa = rng.uniform(0, 1, N); yb = rng.uniform(0, 1, N)
z = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    z[k] += w[n] * xa[i] * yb[j]
ref = np.correlate(xa, yb, mode="full")[N-1-H:N+H]   # lags -2..+2
print("\n[4] multiplier nodes, uniform w: c-wire currents = cross-correlation of x and y")
print("   z  :", np.round(z, 4)); print("   ref:", np.round(ref, 4)); print("   match:", np.allclose(z, ref))

# ---------- picture ----------
fig, ax = plt.subplots(figsize=(6, 5.5))
pos = lambda i, j: (i - 0.5*j, j*np.sqrt(3)/2)          # triangular lattice coordinates
for i in range(N):
    p = np.array([pos(i, -0.6), pos(i, N-0.4)]); ax.plot(*p.T, c="tab:red", lw=2, alpha=.6)
for j in range(N):
    p = np.array([pos(-2.5+j*0.5, j), pos(N+.5+j*.5, j)]); ax.plot(*p.T, c="gold", lw=2, alpha=.8)
for k in range(N):
    d = k - H; p = np.array([pos(d-0.6, -0.6), pos(d+N-0.4, N-0.4)]); ax.plot(*p.T, c="tab:green", lw=2, alpha=.6)
for (i, j, k) in nodes:
    ax.plot(*pos(i, j), "ko", ms=6); ax.annotate(f"{i}{j}", pos(i, j), (4, 4), textcoords="offset points", fontsize=7)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: node (i,j) sits on green line k = i - j + 2\n=> green wires sum along diagonals (correlation lags)")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=140)
print("\nsaved trigrid_lattice.png")
