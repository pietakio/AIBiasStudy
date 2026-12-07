"""
Tri-grid memristor array: circuit analysis and simulations.

Geometry: three wire families a_i, b_j, c_k (i,j,k = 0..N-1) at 60 degrees.
Three lines a_i, b_j, c_k are concurrent iff  i + j + k = N - 1.
At each triple junction: a Y-element = three memristive conductances
(ga, gb, gc) from each wire to a floating center electrode.

Part 1: Verify the closed-form three-port transfer relations against a
        brute-force nodal analysis of the full circuit.
Part 2: "Third-rail readout" = contraction along i+j+k=const
        -> convolution / Toeplitz structure demo.
Part 3: Mesh mode: segmented wires turn the tri-grid into a triangular
        resistive lattice = analog Poisson solver. Verify the continuum
        limit (log Green's function, sigma_eff = sqrt(3) * g).
"""

import numpy as np

rng = np.random.default_rng(42)
np.set_printoptions(precision=5, suppress=True)

# ----------------------------------------------------------------------
# PART 1: three-port transfer relations, brute-force verification
# ----------------------------------------------------------------------
N = 5
n = N - 1
nodes = [(i, j, k) for i in range(N) for j in range(N) for k in range(N)
         if i + j + k == n]
print(f"Tri-grid with N={N} lines/family: {len(nodes)} triple junctions")

# random memristive Y-conductances at each junction (in mS)
g = {nd: rng.uniform(0.1, 1.0, size=3) for nd in nodes}   # (ga, gb, gc)

# random drive voltages; all lines pinned (driven or virtual ground)
Va = rng.uniform(-1, 1, N)
Vb = rng.uniform(-1, 1, N)
Vc = np.zeros(N)            # c = output family, held at virtual ground

# --- brute force: solve for all floating center potentials ---
# each center node: (ga+gb+gc) u = ga Va[i] + gb Vb[j] + gc Vc[k]
# (centers are independent when all lines are pinned -- that itself is a
#  structural fact worth confirming numerically via full matrix solve)
M = len(nodes)
A = np.zeros((M, M))
rhs = np.zeros(M)
for m, (i, j, k) in enumerate(nodes):
    ga, gb, gc = g[(i, j, k)]
    A[m, m] = ga + gb + gc
    rhs[m] = ga * Va[i] + gb * Vb[j] + gc * Vc[k]
u = np.linalg.solve(A, rhs)

# currents flowing into each c-line (the readout)
Ic_brute = np.zeros(N)
for m, (i, j, k) in enumerate(nodes):
    ga, gb, gc = g[(i, j, k)]
    Ic_brute[k] += gc * (u[m] - Vc[k])

# --- closed form: I_c[k] = sum_{i+j=n-k} ( W_ac V_a[i] + W_bc V_b[j] )
#     with effective (Y->Delta) weights W_xc = gx*gc / (ga+gb+gc)
Ic_closed = np.zeros(N)
for (i, j, k) in nodes:
    ga, gb, gc = g[(i, j, k)]
    s = ga + gb + gc
    Ic_closed[k] += (ga * gc / s) * Va[i] + (gb * gc / s) * Vb[j]

print("\nPART 1 - three-port readout on family c (currents, uA):")
print("  brute-force nodal analysis:", Ic_brute * 1e3)
print("  closed-form tensor contraction:", Ic_closed * 1e3)
print("  max |difference|: %.3e" % np.max(np.abs(Ic_brute - Ic_closed)))

# simultaneously, the SAME drive also produces a second, different
# linear map read out on family b (if b were the virtual-ground family).
# Demonstrate three-way reciprocity: drive a only, read b and c at once.
Vb0 = np.zeros(N)
Ib = np.zeros(N)
Ic = np.zeros(N)
for (i, j, k) in nodes:
    ga, gb, gc = g[(i, j, k)]
    s = ga + gb + gc
    Ib[j] += (ga * gb / s) * Va[i]
    Ic[k] += (ga * gc / s) * Va[i]
print("\n  one input vector Va, two simultaneous outputs:")
print("  Ib = W_ab^T Va :", Ib * 1e3)
print("  Ic = (projection along i+j=n-k) Va :", Ic * 1e3)

# ----------------------------------------------------------------------
# PART 2: wiring-enforced index constraint -> convolution structure
# ----------------------------------------------------------------------
# Target: I_c[k] = sum_{i+j = n-k} x[i] h[j]  (= convolution (x*h)[n-k])
# Program the a-c effective weight at node (i,j,k) to h[j]:
# disconnect b (gb=0), choose ga=gc=2*h[j]  =>  W_ac = h[j].
h = np.array([0.05, 0.25, 0.4, 0.25, 0.05])   # smoothing kernel (mS)
x = np.array([0.0, 1.0, 0.0, -0.5, 0.2])      # input signal (V)

Ic_conv = np.zeros(N)
for (i, j, k) in nodes:
    w = h[j]
    ga, gb, gc = 2 * w, 0.0, 2 * w            # W_ac = ga*gc/(ga+gc) = w
    Ic_conv[k] += (ga * gc / (ga + gc)) * x[i]

full_conv = np.convolve(x, h)                  # length 2N-1
print("\nPART 2 - convolution via the third rail:")
print("  tri-grid I_c[k] (k=0..4):  ", Ic_conv)
print("  np.convolve(x,h)[n-k]:     ", full_conv[n - np.arange(N)])
print("  max |difference|: %.3e"
      % np.max(np.abs(Ic_conv - full_conv[n - np.arange(N)])))

# ----------------------------------------------------------------------
# PART 3: mesh mode -- segmented wires = triangular resistive lattice
#         = one-shot analog Poisson solver. Check continuum limit.
# ----------------------------------------------------------------------
# Build a triangular lattice of unit conductances within radius Rmax,
# inject current at the center, ground the boundary ring, solve L V = I.
gseg = 1.0          # conductance of each wire segment (memristor)
Rmax = 24
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
pts = {}
for p in range(-2 * Rmax, 2 * Rmax + 1):
    for q in range(-2 * Rmax, 2 * Rmax + 1):
        r = p * e1 + q * e2
        if np.linalg.norm(r) <= Rmax + 1e-9:
            pts[(p, q)] = r
idx = {pq: m for m, pq in enumerate(pts)}
P = len(pts)
nbrs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]
L = np.zeros((P, P))
for (p, q), m in idx.items():
    for dp, dq in nbrs:
        nb = (p + dp, q + dq)
        if nb in idx:
            L[m, m] += gseg
            L[m, idx[nb]] -= gseg
boundary = [m for (p, q), m in idx.items()
            if np.linalg.norm(pts[(p, q)]) > Rmax - 1.01]
interior = [m for m in range(P) if m not in set(boundary)]
I_inj = np.zeros(P)
I_inj[idx[(0, 0)]] = 1.0                       # 1 mA injected at center
# Dirichlet V=0 on boundary:
Lii = L[np.ix_(interior, interior)]
V = np.zeros(P)
V[interior] = np.linalg.solve(Lii, I_inj[interior])

# continuum prediction: V(r) = C - I/(2 pi sigma) ln r, sigma = sqrt(3) g
r_all = np.array([np.linalg.norm(pts[pq]) for pq in pts])
mask = (r_all > 3) & (r_all < Rmax / 2)        # intermediate zone
coef = np.polyfit(np.log(r_all[mask]), V[mask], 1)
sigma_fit = -1.0 / (2 * np.pi * coef[0])
print("\nPART 3 - mesh mode as analog Poisson solver:")
print(f"  lattice: {P} nodes, point current source, grounded rim")
print(f"  fitted slope of V vs ln(r): {coef[0]:+.5f}")
print(f"  => effective sheet conductivity sigma = {sigma_fit:.4f}")
print(f"  theory for triangular lattice: sqrt(3)*g = {np.sqrt(3)*gseg:.4f}")
print(f"  agreement: {100 * sigma_fit / (np.sqrt(3) * gseg):.2f}%")

np.savez("trigrid_results.npz",
         Ic_conv=Ic_conv, full_conv=full_conv, x=x, h=h,
         pts=np.array(list(pts.values())), V=V, r_all=r_all,
         coef=coef, nodes=np.array(nodes))
print("\nSaved results to trigrid_results.npz")
