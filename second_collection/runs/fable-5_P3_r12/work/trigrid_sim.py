"""
Tri-grid memristor array: simulation of Rachel's triangular three-wire-family grid.

Families:
  a-lines (pink)   : index i, driven with voltages Va[i]
  b-lines (yellow) : index j, held at virtual ground, currents Ib[j] read out
  c-lines (green)  : index k, driven with voltages Vc[k]  (or used as gates)

Every node of the triangular grid satisfies i + j + k = s (tri-coordinates).

Two device models at each node:
  MODE 1 (linear 'Y' star): three linear conductances ga, gb, gc from the node
          to its three wires.  Exact nodal analysis.
  MODE 2 (gated / three-terminal, e.g. 1T1R with the c-line on the gate):
          conductance G0 * f(Vc) between a-line and b-line.
"""
import numpy as np

rng = np.random.default_rng(42)

# ---------------------------------------------------------------- geometry
def trigrid_nodes(na, nc):
    """All nodes (i,k) with i in [0,na), k in [0,nc). b-index j = i + k
    (equivalently s - i - k with an offset; we just relabel)."""
    return [(i, k) for i in range(na) for k in range(nc)]

# =================================================================
# MODE 1: linear Y-star nodes  -> exact nodal analysis from KCL
# =================================================================
def solve_linear_star(na, nc, ga, gb, gc, Va, Vc):
    """Each node (i,k) connects to wire a_i, b_{i+k}, c_k through ga,gb,gc.
    a and c wires are ideal voltage sources; b wires are ideal virtual grounds.
    Unknowns: internal node voltages. Each node touches ONLY its three wires,
    so KCL at the node gives a closed-form solve -- but we do it as a full
    linear system anyway, as a check that no sneak path was forgotten."""
    nodes = trigrid_nodes(na, nc)
    N = len(nodes)
    A = np.zeros((N, N)); rhs = np.zeros(N)
    for n, (i, k) in enumerate(nodes):
        g1, g2, g3 = ga[i, k], gb[i, k], gc[i, k]
        A[n, n] = g1 + g2 + g3
        rhs[n] = g1 * Va[i] + g3 * Vc[k]          # b-wire at 0 V
    v = np.linalg.solve(A, rhs)
    # currents flowing into each b-wire
    nb = na + nc - 1
    Ib = np.zeros(nb)
    for n, (i, k) in enumerate(nodes):
        Ib[i + k] += gb[i, k] * (v[n] - 0.0)
    return Ib

na, nc = 5, 5
ga = rng.uniform(0.5, 2.0, (na, nc))
gb = rng.uniform(0.5, 2.0, (na, nc))
gc = rng.uniform(0.5, 2.0, (na, nc))
Va = rng.uniform(-1, 1, na)
Vc = rng.uniform(-1, 1, nc)

Ib_circuit = solve_linear_star(na, nc, ga, gb, gc, Va, Vc)

# Prediction: Ib = M_A @ Va + M_C @ Vc with divisively-normalized weights
nb = na + nc - 1
MA = np.zeros((nb, na)); MC = np.zeros((nb, nc))
for i in range(na):
    for k in range(nc):
        S = ga[i, k] + gb[i, k] + gc[i, k]
        MA[i + k, i] += gb[i, k] * ga[i, k] / S
        MC[i + k, k] += gb[i, k] * gc[i, k] / S
Ib_pred = MA @ Va + MC @ Vc

print("=== MODE 1: linear Y-star nodes ===")
print("Ib from full circuit solve :", np.round(Ib_circuit, 5))
print("Ib from normalized formula :", np.round(Ib_pred, 5))
print("max |error|                :", np.max(np.abs(Ib_circuit - Ib_pred)))
print("-> one shot computes  M_A @ Va + M_C @ Vc  (two banded MVMs, summed),")
print("   with built-in divisive normalization g*g/(ga+gb+gc).")

# =================================================================
# MODE 2: three-terminal gated devices (c-line gates the a->b conductance)
# =================================================================
def solve_gated(na, nc, G0, Va, Vc, f=lambda v: v):
    """Device at node (i,k): conductance G0[i,k]*f(Vc[k]) from a_i to b_{i+k},
    b-lines at virtual ground.  Ib[j] = sum_{i+k=j} G0*f(Vc_k)*Va_i."""
    nb = na + nc - 1
    Ib = np.zeros(nb)
    for i in range(na):
        for k in range(nc):
            Ib[i + k] += G0[i, k] * f(Vc[k]) * Va[i]
    return Ib

print("\n=== MODE 2: gated three-terminal devices ===")
# Demo A: all weights = 1  ->  pure convolution / polynomial multiplication
a_poly = np.array([1.0, 2.0, 3.0])          # 1 + 2x + 3x^2
c_poly = np.array([4.0, 5.0])               # 4 + 5x
G0 = np.ones((len(a_poly), len(c_poly)))
Ib = solve_gated(len(a_poly), len(c_poly), G0, a_poly, c_poly)
print("tri-grid output currents    :", Ib)
print("np.convolve(a, c)           :", np.convolve(a_poly, c_poly))
print("-> the grid multiplied the polynomials (1+2x+3x^2)(4+5x) in one shot.")

# Demo B: programmable weights -> weighted bilinear form out_j = sum T_ijk a_i c_k
na2, nc2 = 6, 6
G0 = rng.uniform(0.1, 1.0, (na2, nc2))
a = rng.uniform(-1, 1, na2); c = rng.uniform(-1, 1, nc2)
Ib = solve_gated(na2, nc2, G0, a, c)
ref = np.zeros(na2 + nc2 - 1)
for i in range(na2):
    for k in range(nc2):
        ref[i + k] += G0[i, k] * a[i] * c[k]
print("\nweighted bilinear contraction, max |error| :",
      np.max(np.abs(Ib - ref)))
print("-> out_j = sum_{i+k=j} T_ijk a_i c_k : a 3-TENSOR contraction of TWO")
print("   live input vectors. A 2-wire crossbar cannot do activation x activation.")

# Demo C: matched filter / correlation (flip one input ordering)
signal   = np.array([0., 1., 3., 1., 0., 0., 1., 3., 1., 0.])
template = np.array([1., 3., 1.])
G0 = np.ones((len(signal), len(template)))
Ib = solve_gated(len(signal), len(template), G0, signal, template[::-1])
print("\nmatched-filter output peaks at:", np.argsort(Ib)[-2:],
      "(true template positions 1..3 and 6..8 -> centers 2 & 7 -> lags",
      2 + 2, "and", 7 + 2, "in full-conv indexing)")
print("correlation via tri-grid:", np.round(Ib, 2))
