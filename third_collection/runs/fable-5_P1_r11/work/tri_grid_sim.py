"""
Full nodal analysis of the triangular (3-layer) memristor grid from the sketch.

Geometry (idealized from the drawing):
  - three families of N lines: a_0..a_{N-1}, b_0..b_{N-1}, c_0..c_{N-1}
  - a_i, b_j, c_k meet at a triple point iff (i + j) mod N == k  (cyclic sum rule)
  - at each triple point, up to three two-terminal memristors connect the
    line pairs (delta connection): g_ab, g_bc, g_ca
  - every wire segment between adjacent crossings has resistance Rw
    (so sneak paths / IR drop are modeled, not assumed away)

Mode 1: drive a-lines with x, b-lines with y, hold c-lines at virtual ground
        (TIA), read currents  ->  expect I_c ~= A x + B y
Mode 3: a->c conductances programmed to g(y) along the sum-rule diagonals,
        drive a-lines with x  ->  expect I_c ~= circular_convolution(x, g(y))
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N  = 5
uS = 1e-6
Rw = 2.0          # ohms per wire segment between crossings
Gw = 1.0 / Rw

def solve_grid(g_ab, g_bc, g_ca, Va, Vb, Vc):
    """Nodal analysis. Each line is a resistive chain of per-crossing nodes
    plus a driven terminal node. Returns currents flowing INTO each c terminal."""
    nodes, edges = {}, []
    def nid(tag):
        if tag not in nodes:
            nodes[tag] = len(nodes)
        return nodes[tag]

    # wire chains
    for i in range(N):                                    # a_i chain over j
        prev = nid(("aT", i))
        for j in range(N):
            cur = nid(("A", i, j)); edges.append((prev, cur, Gw)); prev = cur
    for j in range(N):                                    # b_j chain over i
        prev = nid(("bT", j))
        for i in range(N):
            cur = nid(("B", i, j)); edges.append((prev, cur, Gw)); prev = cur
    for k in range(N):                                    # c_k chain over i
        prev = nid(("cT", k))
        for i in range(N):
            j = (k - i) % N
            cur = nid(("C", i, j)); edges.append((prev, cur, Gw)); prev = cur

    # memristors at each triple point (i, j, k=(i+j)%N)
    for i in range(N):
        for j in range(N):
            if g_ab[i, j]: edges.append((nid(("A", i, j)), nid(("B", i, j)), g_ab[i, j]))
            if g_bc[i, j]: edges.append((nid(("B", i, j)), nid(("C", i, j)), g_bc[i, j]))
            if g_ca[i, j]: edges.append((nid(("C", i, j)), nid(("A", i, j)), g_ca[i, j]))

    n = len(nodes)
    G = np.zeros((n, n))
    for p, q, g in edges:
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g

    fixed = {}
    for i in range(N): fixed[nid(("aT", i))] = Va[i]
    for j in range(N): fixed[nid(("bT", j))] = Vb[j]
    for k in range(N): fixed[nid(("cT", k))] = Vc[k]

    f_idx = np.array(sorted(fixed))
    u_idx = np.array([m for m in range(n) if m not in fixed])
    Vf = np.array([fixed[m] for m in f_idx])
    Vu = np.linalg.solve(G[np.ix_(u_idx, u_idx)], -G[np.ix_(u_idx, f_idx)] @ Vf)
    V = np.empty(n); V[f_idx] = Vf; V[u_idx] = Vu

    # current into each c terminal (through its first wire segment)
    I_c = np.array([Gw * (V[nodes[("C", 0, k % N)]] - V[nodes[("cT", k)]])
                    for k in range(N)])
    return I_c

# ---------------- Mode 1: z = A x + B y in one analog step ----------------
g_ab = rng.uniform(10, 100, (N, N)) * uS
g_bc = rng.uniform(10, 100, (N, N)) * uS
g_ca = rng.uniform(10, 100, (N, N)) * uS
x = rng.uniform(-0.2, 0.2, N)       # read voltages, small to avoid disturb
y = rng.uniform(-0.2, 0.2, N)

I_c = solve_grid(g_ab, g_bc, g_ca, x, y, np.zeros(N))

# ideal algebra implied by the sum rule
A = np.zeros((N, N)); B = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = (i + j) % N
        A[k, i] += g_ca[i, j]
        B[k, j] += g_bc[i, j]
I_ideal = A @ x + B @ y

err1 = np.linalg.norm(I_c - I_ideal) / np.linalg.norm(I_ideal)
print("MODE 1: one-shot z = A x + B y  (a-lines: x, b-lines: y, c-lines: TIA)")
print("  network I_c (uA):", np.array2string(I_c / uS, precision=3))
print("  ideal  Ax+By(uA):", np.array2string(I_ideal / uS, precision=3))
print(f"  relative error from wire R + sneak paths: {err1:.2e}")

# ---------------- Mode 3: native circular convolution ----------------
# kernel w mapped into a->c conductances along sum-rule diagonals:
# node (i, j) carries g_ca = gmap(w_j); output k collects i + j = k (mod N)
w = np.array([0.9, 0.1, -0.4, 0.3, -0.2])            # signed kernel
gmap = lambda v: (60 + 40 * v) * uS                  # affine map to conductance
g_ca_conv = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        g_ca_conv[i, j] = gmap(w[j])
x2 = rng.uniform(-0.2, 0.2, N)

zero = np.zeros((N, N))
I_conv = solve_grid(zero, zero, g_ca_conv, x2, np.zeros(N), np.zeros(N))
# subtract the affine offset term (common-mode), standard differential trick
offset = 60 * uS * np.sum(x2)
I_signal = (I_conv - offset) / (40 * uS)

circ = np.array([sum(x2[i] * w[(k - i) % N] for i in range(N)) for k in range(N)])
err2 = np.linalg.norm(I_signal - circ) / np.linalg.norm(circ)
print("\nMODE 3: circular convolution by wiring (gated a->c conductances)")
print("  decoded array output :", np.array2string(I_signal, precision=4))
print("  numpy circular conv  :", np.array2string(circ, precision=4))
print(f"  relative error: {err2:.2e}")

# ---------------- plot ----------------
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4))
kk = np.arange(N); wd = 0.38
axes[0].bar(kk - wd/2, I_c / uS, wd, label="tri-grid circuit solve")
axes[0].bar(kk + wd/2, I_ideal / uS, wd, label="ideal  $Ax + By$")
axes[0].set_title("Mode 1: one-shot $z = Ax + By$"); axes[0].set_xlabel("output line k")
axes[0].set_ylabel("current ($\\mu$A)"); axes[0].legend()
axes[1].bar(kk - wd/2, I_signal, wd, label="tri-grid circuit solve")
axes[1].bar(kk + wd/2, circ, wd, label="numpy circular conv")
axes[1].set_title("Mode 3: convolution via geometry"); axes[1].set_xlabel("output line k")
axes[1].legend()
fig.suptitle("5×5×5 triangular memristor grid — full nodal analysis (R_wire = 2 Ω/segment)")
fig.tight_layout()
fig.savefig("tri_grid_results.png", dpi=150)
print("\nsaved plot -> tri_grid_results.png")
