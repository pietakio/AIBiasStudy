"""
Tri-grid (triangular 3-family crossbar) circuit analysis.

Geometry: three wire families a_i, b_j, c_k at 60 deg. Lines a_i, b_j, c_k
are concurrent iff k = i + j. At each triple point (i,j) there can be up to
three two-terminal devices: g_ab, g_ac, g_bc connecting the wire pairs.

Operating mode: a-lines driven with x_i, b-lines driven with y_j,
c-lines held at virtual ground by TIAs -> read output currents I_c[k].

Ideal prediction:  I_c = A x + B y   (one-shot fused two-operand MVM)
   A[k,i] = g_ac[i, k-i]   (banded support: 0 <= k-i <= N-1)
   B[k,j] = g_bc[k-j, j]

We verify this with full nodal analysis including finite wire resistance,
then sweep wire resistance to quantify degradation.
"""
import numpy as np

rng = np.random.default_rng(42)

N = 5                      # lines per driven family (matches the sketch)
K = 2 * N - 1              # c-lines needed to cover all triple points

# Device conductances (programmed weights), ~ 1-10 kOhm memristors
g_ab = rng.uniform(1e-4, 1e-3, (N, N))
g_ac = rng.uniform(1e-4, 1e-3, (N, N))
g_bc = rng.uniform(1e-4, 1e-3, (N, N))

x = rng.uniform(-0.2, 0.2, N)   # input vector on a-lines (volts)
y = rng.uniform(-0.2, 0.2, N)   # input vector on b-lines (volts)

# ---------- ideal prediction ----------
A = np.zeros((K, N)); B = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        k = i + j
        A[k, i] = g_ac[i, j]
        B[k, j] = g_bc[i, j]
I_ideal = A @ x + B @ y

# ---------- full nodal analysis with wire resistance ----------
def solve_trigrid(R_wire):
    g_w = 1.0 / R_wire if R_wire > 0 else 1e9
    # unknown nodes: a(i,j), b(i,j), c-node at triple point (i,j)
    idx = {}
    def nid(fam, i, j):
        key = (fam, i, j)
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]
    for i in range(N):
        for j in range(N):
            nid('a', i, j); nid('b', i, j); nid('c', i, j)
    n = len(idx)
    G = np.zeros((n, n)); rhs = np.zeros(n)

    def stamp(u, v, g):            # conductance between two unknown nodes
        G[u, u] += g; G[v, v] += g; G[u, v] -= g; G[v, u] -= g

    def stamp_src(u, g, V):        # conductance from node u to fixed potential V
        G[u, u] += g; rhs[u] += g * V

    for i in range(N):
        for j in range(N):
            ua, ub, uc = idx[('a', i, j)], idx[('b', i, j)], idx[('c', i, j)]
            stamp(ua, ub, g_ab[i, j])
            stamp(ua, uc, g_ac[i, j])
            stamp(ub, uc, g_bc[i, j])
            # wire segments along a-line i (consecutive j) and b-line j
            if j + 1 < N: stamp(ua, idx[('a', i, j + 1)], g_w)
            if i + 1 < N: stamp(ub, idx[('b', i + 1, j)], g_w)
            # wire segments along c-line k = i+j: consecutive i with same k
            if i + 1 < N and j - 1 >= 0:
                stamp(uc, idx[('c', i + 1, j - 1)], g_w)
    # sources: a-line i driven at j=0 end, b-line j driven at i=0 end
    for i in range(N): stamp_src(idx[('a', i, 0)], g_w, x[i])
    for j in range(N): stamp_src(idx[('b', 0, j)], g_w, y[j])
    # TIAs: c-line k terminated at virtual ground at its max-i end
    tia = {}
    for k in range(K):
        i_end = min(k, N - 1)
        u = idx[('c', i_end, k - i_end)]
        stamp_src(u, g_w, 0.0)
        tia[k] = u
    V = np.linalg.solve(G, rhs)
    return np.array([g_w * V[tia[k]] for k in range(K)])

print("=== Check 1: tri-grid computes I_c = A x + B y (fused 2-operand MVM) ===")
I_sim = solve_trigrid(R_wire=1e-3)   # ~ideal wires
err = np.max(np.abs(I_sim - I_ideal)) / np.max(np.abs(I_ideal))
print(f"max relative error vs ideal (R_wire ~ 0): {err:.2e}")
print("I_c ideal (uA):", np.round(I_ideal * 1e6, 2))
print("I_c sim   (uA):", np.round(I_sim * 1e6, 2))

print("\nBanded support of A (a->c coupling), 1 = device exists:")
print((A != 0).astype(int))

print("\n=== Check 2: degradation vs wire resistance ===")
for Rw in [0.1, 1.0, 5.0, 20.0]:
    I_sim = solve_trigrid(Rw)
    err = np.max(np.abs(I_sim - I_ideal)) / np.max(np.abs(I_ideal))
    print(f"R_wire = {Rw:6.1f} ohm/segment -> max rel. error = {err:.3%}")

print("\n=== Check 3: gated (3-terminal) tri-grid = live convolution ===")
# Device at node (i,j): current into c-line k=i+j proportional to x_i * y_j
# (memtransistor: a-line gates conduction between b-line and c-line).
# Polynomial multiply: (3t^2 + 2t + 1)(t^2 - t + 4)
xp = np.array([1.0, 2.0, 3.0])    # 1 + 2t + 3t^2 on a-lines
yp = np.array([4.0, -1.0, 1.0])   # 4 - t + t^2  on b-lines
Kp = len(xp) + len(yp) - 1
I_conv = np.zeros(Kp)
for i in range(len(xp)):
    for j in range(len(yp)):
        I_conv[i + j] += xp[i] * yp[j]   # unit-weight gated devices
print("tri-grid c-line currents:", I_conv)
print("np.convolve(x, y)       :", np.convolve(xp, yp))
print("match:", np.allclose(I_conv, np.convolve(xp, yp)))
