"""
Tri-grid (triangular / tripartite) memristor array — circuit-level verification.

Model
-----
Three families of wires: A (N lines), B (N lines), C (N lines).
Geometry (from Rachel's sketch): three families of parallel lines at 60 deg.
Each pair of non-parallel lines crosses exactly once, and in the ideal
triangular lattice the three lines a_i, b_j, c_k are CONCURRENT exactly when
i + j + k = const (cube coordinates of the triangular grid).

Electrically, with two-terminal memristors each triple point is a "delta" of
three devices: g_ab(i,j), g_bc(j,k), g_ca(k,i). Equivalently: three crossbars
A-B, B-C, C-A folded into one planar lattice -> a complete tripartite
conductance graph. We verify the operating modes by exact nodal analysis:
treat each LINE as a circuit node (ideal wires), build the graph Laplacian,
solve KCL.

Modes verified:
  1. Two-operand MVM:   drive A=x, C=y, sense B at virtual ground
                        -> I_b = Gab^T x + Gcb y          (Wx + Uy in one shot)
  2. Signed weights:    drive C = -x  -> I_b = (Gab^T - Gcb P) x
  3. Floating 3rd rail: C floating -> Schur complement
                        -> I_b = (Gab^T + Gcb D^-1 Gca^T... ) x
                        i.e. a one-shot NORMALIZED MATRIX-MATRIX product term
  4. Convolution mode (3-terminal junction devices, e.g. memtransistors):
                        triple-point constraint i+j+k=0 => output on C is the
                        convolution of the two input vectors on A and B.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # matches the 5x5x5 sketch

# Random programmed conductances (memristor states), in units of G0 (e.g. uS)
Gab = rng.uniform(0.05, 1.0, (N, N))   # device between a_i and b_j
Gbc = rng.uniform(0.05, 1.0, (N, N))   # device between b_j and c_k
Gca = rng.uniform(0.05, 1.0, (N, N))   # device between c_k and a_i

def solve_network(Va=None, Vb=None, Vc=None):
    """Exact nodal analysis of the tripartite network.
    Each of Va,Vb,Vc is either an array of forced node voltages (driven rail)
    or None (floating family). Returns (V_all, I_into_each_line_from_source).
    Node ordering: a_0..a_{N-1}, b_0.., c_0..  (3N nodes).
    """
    n = 3 * N
    # Build weighted adjacency
    W = np.zeros((n, n))
    W[0:N, N:2*N] = Gab;            W[N:2*N, 0:N] = Gab.T          # A-B
    W[N:2*N, 2*N:3*N] = Gbc;        W[2*N:3*N, N:2*N] = Gbc.T      # B-C
    W[2*N:3*N, 0:N] = Gca;          W[0:N, 2*N:3*N] = Gca.T        # C-A
    L = np.diag(W.sum(1)) - W                                      # Laplacian

    forced = np.full(n, np.nan)
    for off, V in ((0, Va), (N, Vb), (2*N, Vc)):
        if V is not None:
            forced[off:off+N] = V
    f = ~np.isnan(forced)          # driven nodes
    V = forced.copy()
    if (~f).any():                 # solve for floating nodes: L_ff V_f = -L_fd V_d
        V[~f] = np.linalg.solve(L[np.ix_(~f, ~f)], -L[np.ix_(~f, f)] @ V[f])
    I = L @ V                      # current each source must inject per line
    return V, I

x = rng.uniform(-1, 1, N)   # input vector on A
y = rng.uniform(-1, 1, N)   # second operand on C

print("=" * 72)
print("MODE 1: two-operand MVM  (A driven = x, C driven = y, B virtual gnd)")
_, I = solve_network(Va=x, Vb=np.zeros(N), Vc=y)
Ib = -I[N:2*N] * -1  # current injected by the virtual-ground TIAs on B
pred = Gab.T @ x + Gbc @ y
print("  I_b (circuit) :", np.round(-I[N:2*N], 6))
print("  Gab^T x + Gbc y:", np.round(pred, 6))
print("  max |error|   :", np.abs(-I[N:2*N] - pred).max())

print("=" * 72)
print("MODE 2: signed weights  (C driven = -x  => effective W = Gab^T - Gcb')")
_, I = solve_network(Va=x, Vb=np.zeros(N), Vc=-x)
pred = (Gab.T - Gbc) @ x     # here Gbc[j,k] pairs b_j with c_k carrying -x_k
print("  max |error|   :", np.abs(-I[N:2*N] - pred).max())
print("  -> signed weights WITHOUT doubling columns (diff. pair = geometry)")

print("=" * 72)
print("MODE 3: floating third family  (A = x, B = 0V, C FLOATING)")
V, I = solve_network(Va=x, Vb=np.zeros(N), Vc=None)
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))          # total conductance on each c_k
pred = (Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca) @ x   # Schur complement
print("  I_b (circuit)        :", np.round(-I[N:2*N], 6))
print("  Schur-complement pred:", np.round(pred, 6))
print("  max |error|          :", np.abs(-I[N:2*N] - pred).max())
print("  Floating-layer voltages V_c =", np.round(V[2*N:], 4))
print("  NB: V_c = D^-1 Gca x  -> normalized similarity-weighted average of x")
print("      (row-stochastic if Gbc were removed): a linear-attention read.")
row = (np.linalg.inv(np.diag(Gca.sum(1))) @ Gca).sum(1)
print("  row sums of D^-1 Gca (Gca-only case) ->", np.round(row, 4))

print("=" * 72)
print("MODE 4: convolution via triple-point constraint i+j+k = 0 (mod N)")
# 3-terminal junction at each triple point: current driven into line c_k
# proportional to product of local A and B line voltages (e.g. memtransistor:
# gate on a_i, channel b_j -> c_k), with programmable gain w[i,j].
w = np.ones((N, N))                      # uniform kernel -> pure convolution
Ic = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = (-i - j) % N                 # the UNIQUE c-line through (a_i, b_j)
        Ic[k] += w[i, j] * x[i] * y[j]
conv = np.array([sum(x[i] * y[(s - i) % N] for i in range(N)) for s in range(N)])
print("  I_c (triple-point devices):", np.round(Ic, 6))
print("  circular conv x*y, s=-k   :", np.round(conv[[(-k) % N for k in range(N)]], 6))
print("  max |error|               :",
      np.abs(Ic - conv[[(-k) % N for k in range(N)]]).max())

print("=" * 72)
print("STRUCTURE: all-driven mode is I = L V with L the SYMMETRIC tripartite")
print("Laplacian; crossbar = bipartite special case. Tri-grid closes the")
print("A->B->C->A cycle (odd cycle => non-bipartite spectrum).")
# density bookkeeping
for m in (2, 3):
    dev = (m * (m - 1) // 2) * N * N
    pins = m * N
    print(f"  m={m} families: {dev} devices / {pins} pins "
          f"= {dev/pins:.1f} devices per I/O pin (N={N})")
