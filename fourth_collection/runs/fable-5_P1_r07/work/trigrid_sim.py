"""Simulation of the triangular ('tri-grid') three-wire memristor lattice.

Geometry: wire families a_i, b_j, c_k; a node exists for each (i,j) with k=i+j.
Each node carries a Y-star of conductances (ga, gb, gc) to the three wires.

Demo 1: Exact nodal analysis of the linear tri-grid. Checks
        (a) external behaviour equals an equivalent 2-layer crossbar (Y-Delta),
        (b) programming per-c-wire (per-diagonal) conductances yields a
            Toeplitz/Hankel map => convolution with O(N) programming lines.
Demo 2: Three-terminal (memtransistor-like) nodes, I = beta * V_gate * V_drain,
        collected on the c wires => live analog convolution x * y.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5  # a-lines i=0..4, b-lines j=0..4, c-lines k=0..8

nodes = [(i, j) for i in range(N) for j in range(N)]  # k = i+j

# ---------------- Demo 1: linear Y-star tri-grid, exact nodal analysis -------
def solve_trigrid(Va, Vc, ga, gb, gc):
    """b-wires held at virtual ground (TIA). Returns currents into each b wire.
    ga,gb,gc: dicts node->conductance. Node voltage from KCL at the star point.
    """
    Ib = np.zeros(N)
    for (i, j) in nodes:
        k = i + j
        g1, g2, g3 = ga[(i, j)], gb[(i, j)], gc[(i, j)]
        v_node = (g1 * Va[i] + g2 * 0.0 + g3 * Vc[k]) / (g1 + g2 + g3)
        Ib[j] += g2 * v_node          # current node -> b_j (held at 0 V)
    return Ib

# random star conductances
ga = {n: rng.uniform(0.1, 1.0) for n in nodes}
gb = {n: rng.uniform(0.1, 1.0) for n in nodes}
gc = {n: rng.uniform(0.1, 1.0) for n in nodes}

# (a) Superposition / crossbar-equivalence check:
# predicted equivalent pairwise (Y->Delta) conductances
A_eq = np.zeros((N, N))           # a_i -> b_j coupling
C_eq = np.zeros((2 * N - 1, N))   # c_k -> b_j coupling
for (i, j) in nodes:
    k = i + j
    s = ga[(i, j)] + gb[(i, j)] + gc[(i, j)]
    A_eq[i, j] += ga[(i, j)] * gb[(i, j)] / s
    C_eq[k, j] += gc[(i, j)] * gb[(i, j)] / s

x = rng.normal(size=N)
y = rng.normal(size=2 * N - 1)
Ib_full = solve_trigrid(x, y, ga, gb, gc)
Ib_pred = A_eq.T @ x + C_eq.T @ y
print("Demo 1a: tri-grid vs equivalent crossbar  max|err| =",
      np.max(np.abs(Ib_full - Ib_pred)))

# (b) weight sharing: choose node conductances so that the effective a->b
# coupling depends only on the diagonal k=i+j (programmed via the c wires).
kernel = rng.uniform(0.2, 1.0, size=2 * N - 1)   # one tap per c wire
ga_t = {n: 2.0 for n in nodes}
gb_t = {n: 2.0 for n in nodes}
# pick gc so that ga*gb/(ga+gb+gc) = kernel[k]  (c wires floating during compute)
gc_t = {(i, j): (2.0 * 2.0 / kernel[i + j]) - 4.0 for (i, j) in nodes}

def solve_trigrid_cfloat(Va, ga, gb, gc):
    """c wires floating during compute: solve for c-wire voltages too (full MNA)."""
    # unknowns: node voltages (N*N) + c wire voltages (2N-1)
    nn, nc = len(nodes), 2 * N - 1
    M = np.zeros((nn + nc, nn + nc)); rhs = np.zeros(nn + nc)
    idx = {n: p for p, n in enumerate(nodes)}
    for (i, j) in nodes:
        p, k = idx[(i, j)], i + j
        g1, g2, g3 = ga[(i, j)], gb[(i, j)], gc[(i, j)]
        M[p, p] = g1 + g2 + g3
        M[p, nn + k] = -g3
        rhs[p] = g1 * Va[i]            # b at 0 V
        # KCL on floating c wire k
        M[nn + k, nn + k] += g3
        M[nn + k, p] -= g3
    sol = np.linalg.solve(M, rhs)
    Ib = np.zeros(N)
    for (i, j) in nodes:
        Ib[j] += gb[(i, j)] * sol[idx[(i, j)]]
    return Ib

Ib_conv = solve_trigrid_cfloat(x, ga_t, gb_t, gc_t)
# expected Hankel map: Ib[j] = sum_i kernel[i+j] x[i]  (= correlation of x with kernel)
expected = np.array([sum(kernel[i + j] * x[i] for i in range(N)) for j in range(N)])
print("Demo 1b: per-diagonal-programmed tri-grid vs Hankel/convolution map")
print("  Ib        =", np.round(Ib_conv, 6))
print("  expected  =", np.round(expected, 6))
print("  max|err|  =", np.max(np.abs(Ib_conv - expected)))

# ---------------- Demo 2: three-terminal nodes -> live analog convolution ----
beta = 1.0
x2 = rng.normal(size=N)        # drive on a (gates)
y2 = rng.normal(size=N)        # drive on b (drains)
Ic = np.zeros(2 * N - 1)
for (i, j) in nodes:
    Ic[i + j] += beta * x2[i] * y2[j]   # memtransistor: I ~ beta*Vg*Vd into c_{i+j}
print("\nDemo 2: memtransistor tri-grid vs np.convolve(x, y)")
print("  Ic          =", np.round(Ic, 6))
print("  np.convolve =", np.round(np.convolve(x2, y2), 6))
print("  max|err|    =", np.max(np.abs(Ic - np.convolve(x2, y2))))

# sanity: polynomial multiplication reading
px, py = np.polynomial.Polynomial(x2), np.polynomial.Polynomial(y2)
print("  poly-product match:", np.allclose((px * py).coef, Ic))
