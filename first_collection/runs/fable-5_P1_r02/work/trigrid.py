"""
Tri-grid (triangular) memristor array analysis.

Geometry: three line families on a triangular lattice.
  - a-lines: index i = 0..N-1   (one diagonal family, driven with voltages Va)
  - b-lines: index j = 0..N-1   (horizontal family)
  - c-lines: index k = i+j = 0..2N-2 (other diagonal family)
Lines a_i, b_j, c_k are concurrent (meet at one point) iff k = i + j.

Variant A ("fused node"): at each triple point there is a floating node u_ij,
connected to each of the three lines through its own memristor
(Ga_ij, Gb_ij, Gc_ij).  -> nodes compute conductance-weighted means
(divisive normalization / gating).

Variant B ("tied crossbar"): memristor directly between a_i and c_k at the
triple point; the b-line is used as a programming/select rail that ties all
memristors along one b-line to the same value g_b[j].
-> I_c[k] = sum_i g_b[k-i] Va[i]  = CONVOLUTION (polynomial multiplication).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5

# ----------------------------------------------------------------------
# VARIANT A: full MNA solve with resistive wires, vs closed-form formula
# ----------------------------------------------------------------------
def solve_variant_A(Ga, Gb, Gc, Va, Vc, Rwire):
    """Full nodal analysis. a- and c-lines driven by ideal sources at one end,
    b-lines held at virtual ground; wires have Rwire per segment.
    Returns currents flowing into the b-line ground terminals."""
    gw = 1.0 / Rwire
    idx = {}
    def nid(*key):
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]

    # unknown nodes: fused nodes u(i,j); wire nodes on each line at each junction
    stamps = []   # (n1, n2, G) with n = -1 meaning a fixed-voltage terminal
    fixed = {}    # terminal id -> voltage

    def stamp(n1, n2, G):
        stamps.append((n1, n2, G))

    # a-lines: source -> wa(i,0) -> wa(i,1) ... chain along j
    for i in range(N):
        prev = ('SRC_A', i)
        fixed[prev] = Va[i]
        for j in range(N):
            cur = ('wa', i, j)
            stamp(prev, cur, gw)
            stamp(cur, ('u', i, j), Ga[i, j])
            prev = cur
    # b-lines: ground -> wb(j,0) -> ... chain along i
    for j in range(N):
        prev = ('GND_B', j)
        fixed[prev] = 0.0
        for i in range(N):
            cur = ('wb', j, i)
            stamp(prev, cur, gw)
            stamp(cur, ('u', i, j), Gb[i, j])
            prev = cur
    # c-lines: k = i+j, source -> chain over the (i,j) on that line
    for k in range(2 * N - 1):
        prev = ('SRC_C', k)
        fixed[prev] = Vc[k]
        for i in range(max(0, k - N + 1), min(N, k + 1)):
            j = k - i
            cur = ('wc', k, i)
            stamp(prev, cur, gw)
            stamp(cur, ('u', i, j), Gc[i, j])
            prev = cur

    # build MNA matrix over unknown (non-fixed) nodes
    unknowns = {}
    for (n1, n2, G) in stamps:
        for n in (n1, n2):
            if n not in fixed and n not in unknowns:
                unknowns[n] = len(unknowns)
    M = len(unknowns)
    A = np.zeros((M, M))
    rhs = np.zeros(M)
    for (n1, n2, G) in stamps:
        for na, nb in ((n1, n2), (n2, n1)):
            if na in unknowns:
                ia = unknowns[na]
                A[ia, ia] += G
                if nb in unknowns:
                    A[ia, unknowns[nb]] -= G
                else:
                    rhs[ia] += G * fixed[nb]
    v = np.linalg.solve(A, rhs)

    def V(n):
        return fixed[n] if n in fixed else v[unknowns[n]]

    # current into each b ground terminal (direction: node -> ground)
    Ib = np.array([(V(('wb', j, 0)) - 0.0) * gw for j in range(N)])
    return Ib

def closed_form_A(Ga, Gb, Gc, Va, Vc):
    """Ideal-wire prediction: each fused node is an independent 3-way divider:
       u_ij = (Ga Va_i + Gc Vc_{i+j}) / (Ga + Gb + Gc)   [b at 0 V]
       Ib_j = sum_i Gb_ij * u_ij
    """
    Ib = np.zeros(N)
    for j in range(N):
        for i in range(N):
            u = (Ga[i, j] * Va[i] + Gc[i, j] * Vc[i + j]) / (
                Ga[i, j] + Gb[i, j] + Gc[i, j])
            Ib[j] += Gb[i, j] * u
    return Ib

mS = 1e-3
Ga = rng.uniform(0.05, 1.0, (N, N)) * mS
Gb = rng.uniform(0.05, 1.0, (N, N)) * mS
Gc = rng.uniform(0.05, 1.0, (N, N)) * mS
Va = rng.uniform(-0.3, 0.3, N)
Vc = rng.uniform(-0.3, 0.3, 2 * N - 1)

pred = closed_form_A(Ga, Gb, Gc, Va, Vc)
for Rw in (1e-6, 1.0, 10.0):
    Ib = solve_variant_A(Ga, Gb, Gc, Va, Vc, Rw)
    err = np.max(np.abs(Ib - pred)) / np.max(np.abs(pred))
    print(f"Variant A, Rwire={Rw:>6} ohm:  max rel. deviation from ideal formula = {err:.2e}")
print("ideal-wire closed form Ib (uA):", np.round(pred / 1e-6, 3))

# ----------------------------------------------------------------------
# VARIANT A as a programmable BLEND/GATE: node voltage = alpha*Va + (1-alpha)*Vc
# ----------------------------------------------------------------------
print("\n--- Variant A as analog gating (conductance-weighted mean) ---")
alpha = Ga / (Ga + Gb + Gc)          # a-weight of each node
beta = Gc / (Ga + Gb + Gc)           # c-weight
print("each node computes u = alpha*Va + beta*Vc with programmable alpha,beta")
print("example node (2,1): alpha=%.3f beta=%.3f" % (alpha[2, 1], beta[2, 1]))

# ----------------------------------------------------------------------
# VARIANT B: weight tying along the third family -> convolution in one shot
# ----------------------------------------------------------------------
print("\n--- Variant B: third family ties weights -> analog convolution ---")
# polynomial p(x) as voltages on a-lines, q(x) as conductances tied per b-line
p = np.array([1.0, 2.0, 0.0, -1.0, 3.0])        # p(x) = 1 + 2x - x^3 + 3x^4
q = np.array([2.0, 1.0, 4.0, 0.5, 1.0])         # q(x) coefficients (as g, mS)
# memristor between a_i and c_k exists iff a b-line passes through (j = k - i);
# program it to g_b[j] = q[j].  Read currents on grounded c-lines:
Ic = np.zeros(2 * N - 1)
for k in range(2 * N - 1):
    for i in range(max(0, k - N + 1), min(N, k + 1)):
        Ic[k] += q[k - i] * mS * p[i]            # G * V
print("tri-grid output currents Ic  :", np.round(Ic / mS, 3))
print("np.convolve(p, q) [p(x)*q(x)]:", np.round(np.convolve(p, q), 3))
print("match:", np.allclose(Ic / mS, np.convolve(p, q)))
