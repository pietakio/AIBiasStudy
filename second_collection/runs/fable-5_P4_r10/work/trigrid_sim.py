"""
Tri-grid analog computer simulation
-----------------------------------
Three wire families a, b, c meeting at triple points (i, j, k=i+j),
per Rachel's triangular-grid sketch.

Part 1: Delta-memristor tri-grid, ideal clamping  -> I_b = G_ab^T V_a + G_bc V_c
Part 2: Full nodal analysis WITH wire resistance  -> how the ideal law degrades
Part 3: Gated (3-terminal) mode                   -> live-signal convolution /
                                                     polynomial multiplication
"""
import numpy as np

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- geometry
Na, Nb = 5, 5
Nc = Na + Nb - 1          # 9 c-lines fully cover all 25 triple points

# ---------------------------------------------------------------- devices
# conductances in Siemens: 0.1-1 mS, i.e. device R ~ 1-10 kOhm (realistic ReRAM)
mS = 1e-3
g_ab = rng.uniform(0.1, 1.0, (Na, Nb)) * mS   # a_i <-> b_j      at point (i,j)
g_bc = rng.uniform(0.1, 1.0, (Na, Nb)) * mS   # b_j <-> c_{i+j}  at point (i,j)
g_ac = rng.uniform(0.1, 1.0, (Na, Nb)) * mS   # a_i <-> c_{i+j}  at point (i,j)

Va = rng.uniform(-1, 1, Na)
Vc = rng.uniform(-1, 1, Nc)

# =================================================================
# Part 1 -- ideal three-port law
# =================================================================
# Effective b<->c matrix B[j,k]: banded support, k = i+j
B = np.zeros((Nb, Nc))
for i in range(Na):
    for j in range(Nb):
        B[j, i + j] = g_bc[i, j]

Ib_ideal = g_ab.T @ Va + B @ Vc
print("=== Part 1: ideal tri-grid three-port ===")
print("I_b = G_ab^T V_a + B V_c  (mA):")
print(np.array2string(Ib_ideal / mS, precision=4))
band_frac = np.count_nonzero(B) / B.size
print(f"B support: {np.count_nonzero(B)}/{B.size} entries (banded, k-j in [0,{Na-1}])")

# =================================================================
# Part 2 -- full MNA with wire resistance
# =================================================================
def solve_trigrid(R_wire, g_ac=g_ac):
    """Full nodal analysis. Each line is segmented: one node per crossing,
    consecutive crossings joined by R_wire, driver/readout terminal at one end.
    a,c lines: driven (Dirichlet). b lines: terminal held at 0 V (virtual gnd);
    measured current = current flowing into that terminal."""
    g_w = 1.0 / R_wire
    nodes = {}
    def nid(tag):
        if tag not in nodes:
            nodes[tag] = len(nodes)
        return nodes[tag]

    edges = []  # (n1, n2, g)

    # along-line wire segments + terminals
    for i in range(Na):                                   # a-line i: nodes at j
        for j in range(Nb - 1):
            edges.append((nid(('A', i, j)), nid(('A', i, j + 1)), g_w))
        edges.append((nid(('A', i, 0)), nid(('TA', i)), g_w))        # driver end
    for j in range(Nb):                                   # b-line j: nodes at i
        for i in range(Na - 1):
            edges.append((nid(('B', j, i)), nid(('B', j, i + 1)), g_w))
        edges.append((nid(('B', j, Na - 1)), nid(('TB', j)), g_w))   # readout end
    cpts = {k: [(i, k - i) for i in range(Na) if 0 <= k - i < Nb] for k in range(Nc)}
    for k in range(Nc):                                   # c-line k
        pts = cpts[k]
        for p, q in zip(pts[:-1], pts[1:]):
            edges.append((nid(('C', k) + p), nid(('C', k) + q), g_w))
        edges.append((nid(('C', k) + pts[0]), nid(('TC', k)), g_w))  # driver end

    # devices at triple points
    for i in range(Na):
        for j in range(Nb):
            k = i + j
            edges.append((nid(('A', i, j)), nid(('B', j, i)), g_ab[i, j]))
            edges.append((nid(('B', j, i)), nid(('C', k, i, j)), g_bc[i, j]))
            edges.append((nid(('A', i, j)), nid(('C', k, i, j)), g_ac[i, j]))

    n = len(nodes)
    L = np.zeros((n, n))
    for n1, n2, g in edges:
        L[n1, n1] += g; L[n2, n2] += g
        L[n1, n2] -= g; L[n2, n1] -= g

    # Dirichlet terminals
    fixed = {}
    for i in range(Na):
        fixed[nodes[('TA', i)]] = Va[i]
    for k in range(Nc):
        fixed[nodes[('TC', k)]] = Vc[k]
    for j in range(Nb):
        fixed[nodes[('TB', j)]] = 0.0

    fid = np.array(sorted(fixed))
    vfix = np.array([fixed[x] for x in fid])
    free = np.setdiff1d(np.arange(n), fid)
    Vfree = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fid)] @ vfix)
    V = np.zeros(n); V[fid] = vfix; V[free] = Vfree

    # current into each b readout terminal
    Ib = np.array([g_w * (V[nodes[('B', j, Na - 1)]] - 0.0) for j in range(Nb)])
    return Ib

print("\n=== Part 2: nodal analysis with wire resistance ===")
print("(device conductances ~0.1-1 mS, i.e. ~1-10 kOhm)")
for Rw in [1e-3, 0.1, 1.0, 10.0, 100.0]:
    Ib = solve_trigrid(Rw)
    err = np.linalg.norm(Ib - Ib_ideal) / np.linalg.norm(Ib_ideal)
    print(f"  R_wire = {Rw:7.3f} Ohm/segment : rel. error = {err:.3e}")

# how much error comes from the a<->c devices loading the driven lines?
for Rw in [1.0, 10.0]:
    Ib_off = solve_trigrid(Rw, g_ac=np.zeros((Na, Nb)))
    err_off = np.linalg.norm(Ib_off - Ib_ideal) / np.linalg.norm(Ib_ideal)
    print(f"  R_wire = {Rw:7.3f} Ohm, a-c devices OFF: rel. error = {err_off:.3e}")

# =================================================================
# Part 3 -- gated three-terminal mode: live-signal convolution
# =================================================================
print("\n=== Part 3: gated mode -> polynomial multiplication ===")
# cell current = g0 * V_gate * V_drain, gate on c-line (labels flipped so the
# index constraint reads k' = (Nc-1)-(i+j), turning correlation into convolution)
p = np.array([1.0, -2.0, 0.5, 3.0, -1.0])    # poly p coefficients on a-lines
q = np.array([2.0, 1.0, -1.0, 0.0, 1.5])     # poly q coefficients on a second
                                             # pass / c-driven as signal
Nq = len(q)
g0 = 1.0
# place q on the c-lines (flipped labeling), p on the a-lines, read b
Ib_conv = np.zeros(Na + Nq - 1)
for j in range(Na + Nq - 1):        # extended b set for 'full' convolution
    s = 0.0
    for i in range(Na):
        m = j - i                   # c-line index after label flip
        if 0 <= m < Nq:
            s += g0 * p[i] * q[m]
    Ib_conv[j] = s
ref = np.convolve(p, q)
print("analog I_b   :", np.array2string(Ib_conv, precision=4))
print("np.convolve  :", np.array2string(ref, precision=4))
print("match:", np.allclose(Ib_conv, ref))
