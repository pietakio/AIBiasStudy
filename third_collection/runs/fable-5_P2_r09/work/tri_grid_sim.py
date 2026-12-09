"""
Tri-grid (three-line-family) resistive network analysis.
Dr. Vance / tri-layer memristor crossbar idea.

Three experiments:
  A) "Three superimposed crossbars": devices at a-b, b-c, c-a crossings.
     Claim: with b-lines at virtual ground,  I_b = Gab^T x + Gbc y
     (sum of two matrix-vector products in one shot).
  B) Concurrent-junction wiring (k = i+j mod N), series elements b->c.
     Claim: with conductances chosen per-diagonal, I_c = circular conv(w, x),
     i.e. the geometry hardwires circulant operators.
  C) No-go demonstration: drive two families, read third; show the output
     is exactly additive (superposition) -- no bilinear x_i*y_j terms,
     for ANY passive conductance assignment.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# ---------------------------------------------------------------- Experiment A
print("=" * 70)
print("A) Three superimposed crossbars (devices at a-b, b-c, c-a crossings)")
print("=" * 70)

Gab = rng.uniform(0.1, 1.0, (N, N))   # conductance a_i -- b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # conductance b_j -- c_k
Gca = rng.uniform(0.1, 1.0, (N, N))   # conductance c_k -- a_i  (sneak block)

x = rng.uniform(-1, 1, N)             # V_a inputs
y = rng.uniform(-1, 1, N)             # V_c inputs
# b-lines held at 0 V (virtual ground by transimpedance amps)

# Full 3N-node weighted Laplacian, nodes ordered [a(0..N-1), b, c]
L = np.zeros((3 * N, 3 * N))
def add(L, p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(L, i,         N + j,     Gab[i, j])
for j in range(N):
    for k in range(N):
        add(L, N + j,     2 * N + k, Gbc[j, k])
for k in range(N):
    for i in range(N):
        add(L, 2 * N + k, i,         Gca[k, i])

V = np.concatenate([x, np.zeros(N), y])
I_inject = L @ V                      # current each source must inject
I_b_measured = -I_inject[N:2 * N]     # current INTO the virtual grounds

I_b_predicted = Gab.T @ x + Gbc @ y
print("I_b measured :", np.round(I_b_measured, 6))
print("Gab^T x+Gbc y:", np.round(I_b_predicted, 6))
print("match:", np.allclose(I_b_measured, I_b_predicted))

# Input-side loading through the direct a-c crossbar (sneak block):
I_a_no_sneak = (Gab * x[:, None]).sum(axis=1)   # what a-sources supply w/o Gca
I_a_actual = I_inject[:N]
print("extra source current drawn by a-lines due to a-c sneak block:",
      np.round(I_a_actual - I_a_no_sneak, 4))

# ---------------------------------------------------------------- Experiment B
print()
print("=" * 70)
print("B) Concurrent junctions k=(i+j) mod N  ->  hardwired circulant operator")
print("=" * 70)
# At junction (i,j) a series pair b_j --[2w_i]-- internal node --[2w_i]-- c_k,
# k=(i+j)%N. Effective conductance w_i depends only on the a-diagonal index i.
w = rng.uniform(0.1, 1.0, N)          # kernel, programmed into conductances
x = rng.uniform(0.0, 1.0, N)          # input on b-lines; c-lines virtual gnd

# Full KCL solve including the N^2 internal junction nodes (no shortcuts):
n_int = N * N
# internal node (i,j): connected to b_j (V=x_j) via g=2w_i, to c_k (V=0) via 2w_i
A = np.zeros((n_int, n_int)); rhs = np.zeros(n_int)
for i in range(N):
    for j in range(N):
        p = i * N + j
        g = 2 * w[i]
        A[p, p] = g + g
        rhs[p] = g * x[j]             # from b side; c side is 0 V
v_int = np.linalg.solve(A, rhs)

I_c = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = (i + j) % N
        I_c[k] += 2 * w[i] * v_int[i * N + j]

conv = np.real(np.fft.ifft(np.fft.fft(w) * np.fft.fft(x)))
print("I_c (KCL solve)   :", np.round(I_c, 6))
print("circular conv(w,x):", np.round(conv, 6))
print("match:", np.allclose(I_c, conv))

# ---------------------------------------------------------------- Experiment C
print()
print("=" * 70)
print("C) No-go: passive tri-grid output is additive -- no bilinear terms")
print("=" * 70)
# Y-junctions: internal node at (i,j,k=(i+j)%N) connects to all three lines.
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

def solve_Ic(u, xx):
    """Drive a-lines with u, b-lines with xx, read currents at grounded c."""
    A = np.zeros((n_int, n_int)); rhs = np.zeros(n_int)
    for i in range(N):
        for j in range(N):
            p = i * N + j
            A[p, p] = ga[i, j] + gb[i, j] + gc[i, j]
            rhs[p] = ga[i, j] * u[i] + gb[i, j] * xx[j]
    v = np.linalg.solve(A, rhs)
    Ic = np.zeros(N)
    for i in range(N):
        for j in range(N):
            Ic[(i + j) % N] += gc[i, j] * v[i * N + j]
    return Ic

u = rng.uniform(-1, 1, N); xx = rng.uniform(-1, 1, N)
lhs = solve_Ic(u, xx)
rhs_ = solve_Ic(u, np.zeros(N)) + solve_Ic(np.zeros(N), xx)
print("I_c(u,x) - I_c(u,0) - I_c(0,x) =", np.round(lhs - rhs_, 12))
print("strictly additive (no x_i*y_j products possible):",
      np.allclose(lhs, rhs_))
