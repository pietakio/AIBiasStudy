"""
Tri-grid (3-rail) memristor crossbar demo
-----------------------------------------
Geometry: planar triangular grid, three wire families a, b, c.
Node (i,j) is the meeting point of a_i, b_j and c_{i+j}.

Device model per node:
  - memristor G[i,j] from a_i to b_j      (the classic crossbar device)
  - memristor H[i,j] from a_i to c_{i+j}  (the NEW third-rail device)

Operation: drive a-lines with voltages x_i, hold all b- and c-lines at
virtual ground (transimpedance readout). Then:
  I_b[j] = sum_i G[i,j] x[i]              -> ordinary matrix-vector product
  I_c[k] = sum_{i+j=k} H[i,j] x[i]        -> an ANTI-DIAGONAL sum
If H[i,j] = h[j] (constant along each b-line), the c-rail output is exactly
the convolution (x * h).

Part 2 adds finite wire resistance along the a-lines and solves full KCL,
to see how badly reality bends the ideal picture.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5                      # a-lines and b-lines: 0..4, c-lines: 0..8

x = rng.uniform(-1, 1, N)              # input voltages on a-lines
G = rng.uniform(0.1, 1.0, (N, N))      # a-b memristors (arbitrary matrix), mS
h = rng.uniform(0.1, 1.0, N)           # kernel taps, programmed along b-lines
H = np.tile(h, (N, 1))                 # H[i,j] = h[j]

# ---------- Part 1: ideal virtual grounds ----------
I_b = G.T @ x                                          # MVM on b-rails
I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += H[i, j] * x[i]                   # c-rail collects diagonals

conv_ref = np.convolve(x, h)                           # ground truth convolution
print("=== Part 1: ideal tri-grid ===")
print("I_b (b-rails)      :", np.round(I_b, 4))
print("G^T x (reference)  :", np.round(G.T @ x, 4))
print("I_c (c-rails)      :", np.round(I_c, 4))
print("np.convolve(x, h)  :", np.round(conv_ref, 4))
print("max |I_c - conv|   : %.2e" % np.max(np.abs(I_c - conv_ref)))
print("-> one drive of the a-rails produces BOTH outputs simultaneously\n")

# ---------- Part 2: finite wire resistance on a-lines ----------
# Each a-line i: driver -- Rw -- node(i,0) -- Rw -- node(i,1) -- ... node(i,N-1)
# Each node (i,j) leaks to ground (virtual grounds on b and c) through
# G[i,j] + H[i,j].  b/c lines decouple the a-lines, so solve each a-line alone.
def solve_with_wire_R(Rw_ohms):
    gw = 1.0 / (Rw_ohms * 1e-3)        # wire conductance in mS units
    Ib = np.zeros(N)
    Ic = np.zeros(2 * N - 1)
    for i in range(N):
        gleak = G[i] + H[i]            # per-node leak to grounds, mS
        A = np.zeros((N, N)); rhs = np.zeros(N)
        for j in range(N):
            A[j, j] += gleak[j]
            if j == 0:
                A[j, j] += gw; rhs[j] += gw * x[i]     # driver side
            if j > 0:
                A[j, j] += gw; A[j, j-1] -= gw
                A[j-1, j-1] += gw; A[j-1, j] -= gw
        v = np.linalg.solve(A, rhs)    # node voltages along a-line i
        Ib += G[i] * v
        for j in range(N):
            Ic[i + j] += H[i, j] * v[j]
    return Ib, Ic

print("=== Part 2: finite wire resistance (devices ~ 0.1-1 mS = 1-10 kOhm) ===")
for Rw in [1, 10, 100]:
    Ib_w, Ic_w = solve_with_wire_R(Rw)
    eb = np.max(np.abs(Ib_w - I_b)) / np.max(np.abs(I_b))
    ec = np.max(np.abs(Ic_w - I_c)) / np.max(np.abs(I_c))
    print(f"Rw = {Rw:>3} Ohm/segment ->  MVM rel.err {eb:6.2%}   conv rel.err {ec:6.2%}")

# ---------- Part 3: the learning angle ----------
# Gradient of a convolution w.r.t. its kernel is a CORRELATION:
#   dL/dh[j] = sum_k e[k] x[k-j]  where e = error at c-rails.
# Outer-product-style update: pulse x on a-rails, e on c-rails; device (i,j)
# sits between a_i and c_{i+j}, so it sees the pair (x[i], e[i+j]).
# Summing the resulting updates along b-line j:
grad_hw = np.array([sum(x[i] * conv_ref[i + j] for i in range(N)) for j in range(N)])
grad_ref = np.array([sum(conv_ref[k] * x[k - j] for k in range(len(conv_ref))
                         if 0 <= k - j < N) for j in range(N)])
print("\n=== Part 3: per-b-line aggregated outer-product update ===")
print("hardware diagonal sums :", np.round(grad_hw, 4))
print("correlation gradient   :", np.round(grad_ref, 4))
print("max diff               : %.2e" % np.max(np.abs(grad_hw - grad_ref)))
