"""
Tri-grid (triangular) resistive crossbar — analysis & simulation.

Geometry (from Rachel's drawing):
  - a-lines (index i), driven with voltages x_i
  - c-lines (index j), driven with voltages y_j
  - b-lines (index k), held at virtual ground, currents I_k read out
  - At node (i,j) all three lines concur; the b-line through it is k = i + j.
  - Device model: a 3-branch "star" junction — conductances g_a, g_b, g_c
    from each line to a common internal node.

Ideal-wire theory (star junction, b at 0 V):
  V_node(i,j) = (g_a x_i + g_c y_j) / (g_a + g_b + g_c)
  I_b(k)      = sum_{i+j=k} g_b * V_node(i,j)
So the readout along the third direction sums ANTI-DIAGONALS: the index
structure of convolution / polynomial multiplication.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


# ---------------------------------------------------------------- network solver
def solve_trigrid(N, xa, yc, ga, gb, gc, Gw):
    """Full nodal analysis with finite wire conductance Gw per segment.
    Each line is a chain of nodes through the junctions it crosses, fed from
    a source (a,c) or a virtual-ground transimpedance terminal (b).
    Returns the currents flowing into the b-line terminals, shape (2N-1,)."""
    ids = {}

    def nid(tag, i, j):
        key = (tag, i, j)
        if key not in ids:
            ids[key] = len(ids)
        return ids[key]

    for i in range(N):
        for j in range(N):
            nid('C', i, j)   # internal star node
            nid('A', i, j)   # a-line at this junction
            nid('B', i, j)   # b-line at this junction
            nid('Y', i, j)   # c-line at this junction

    n = len(ids)
    G = np.zeros((n, n))
    rhs = np.zeros(n)

    def stamp(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g

    def stamp_fix(p, V, g):  # branch from node p to a fixed-voltage source
        G[p, p] += g; rhs[p] += g * V

    # junction devices
    for i in range(N):
        for j in range(N):
            c = ids[('C', i, j)]
            if ga[i, j] > 0: stamp(ids[('A', i, j)], c, ga[i, j])
            if gb[i, j] > 0: stamp(ids[('B', i, j)], c, gb[i, j])
            if gc[i, j] > 0: stamp(ids[('Y', i, j)], c, gc[i, j])

    # a-line wires (chain over j, source at j=0)
    for i in range(N):
        stamp_fix(ids[('A', i, 0)], xa[i], Gw)
        for j in range(N - 1):
            stamp(ids[('A', i, j)], ids[('A', i, j + 1)], Gw)

    # c-line wires (chain over i, source at i=0)
    for j in range(N):
        v = 0.0 if yc is None else yc[j]
        stamp_fix(ids[('Y', 0, j)], v, Gw)
        for i in range(N - 1):
            stamp(ids[('Y', i, j)], ids[('Y', i + 1, j)], Gw)

    # b-lines: k = i + j, virtual ground terminal at smallest i
    bfirst = {}
    for k in range(2 * N - 1):
        iis = [i for i in range(N) if 0 <= k - i < N]
        bfirst[k] = ids[('B', iis[0], k - iis[0])]
        stamp_fix(bfirst[k], 0.0, Gw)
        for t in range(len(iis) - 1):
            stamp(ids[('B', iis[t], k - iis[t])],
                  ids[('B', iis[t + 1], k - iis[t + 1])], Gw)

    V = np.linalg.solve(G, rhs)
    return np.array([Gw * V[bfirst[k]] for k in range(2 * N - 1)])


def ideal_Ib(N, xa, yc, ga, gb, gc):
    """Analytic ideal-wire prediction from the star-junction formula."""
    I = np.zeros(2 * N - 1)
    y = np.zeros(N) if yc is None else yc
    for i in range(N):
        for j in range(N):
            s = ga[i, j] + gb[i, j] + gc[i, j]
            I[i + j] += gb[i, j] * (ga[i, j] * xa[i] + gc[i, j] * y[j]) / s
    return I


# ---------------------------------------------------------------- Demo 1: convolution
print("=" * 70)
print("DEMO 1: analog convolution read out on the third (b) line family")
N = 8
x = rng.uniform(0.1, 1.0, N)          # input voltages on a-lines
h = rng.uniform(0.05, 0.5, N)         # desired kernel (units of conductance)

G0 = 10 * h.max()
ga = np.full((N, N), G0)
gb = np.zeros((N, N))
for j in range(N):                    # series combo ga*gb/(ga+gb) = h[j]
    gb[:, j] = h[j] * G0 / (G0 - h[j])
gc = np.zeros((N, N))

I_exact = np.convolve(x, h)
I_net_good = solve_trigrid(N, x, None, ga, gb, gc, Gw=1e5 * G0)
err = np.linalg.norm(I_net_good - I_exact) / np.linalg.norm(I_exact)
print(f"  rel. error, network solve (near-ideal wires) vs np.convolve: {err:.2e}")

# wire-resistance sweep
ratios = np.logspace(0.5, 5, 12)
errs = []
for r in ratios:
    I_net = solve_trigrid(N, x, None, ga, gb, gc, Gw=r * G0)
    errs.append(np.linalg.norm(I_net - I_exact) / np.linalg.norm(I_exact))
    if r in (ratios[0], ratios[-1]):
        pass
print("  wire sweep done; worst rel. error at Gw/G0=%.1f: %.1f%%"
      % (ratios[0], 100 * errs[0]))

# ------------------------------------------------- Demo 2: two-input one-shot layer
print("=" * 70)
print("DEMO 2: one-shot two-input linear layer  I_b = M1 x + M2 y")
ga2 = rng.uniform(0.1, 1.0, (N, N))
gb2 = rng.uniform(0.1, 1.0, (N, N))
gc2 = rng.uniform(0.1, 1.0, (N, N))
y = rng.uniform(0.1, 1.0, N)

I_formula = ideal_Ib(N, x, y, ga2, gb2, gc2)
I_network = solve_trigrid(N, x, y, ga2, gb2, gc2, Gw=1e6)
print(f"  star-junction formula vs full network solve: "
      f"max |diff| = {np.max(np.abs(I_formula - I_network)):.2e}")

# explicit block matrices (what the tri-grid implements)
M1 = np.zeros((2 * N - 1, N)); M2 = np.zeros((2 * N - 1, N))
for i in range(N):
    for j in range(N):
        s = ga2[i, j] + gb2[i, j] + gc2[i, j]
        M1[i + j, i] += gb2[i, j] * ga2[i, j] / s
        M2[i + j, j] += gb2[i, j] * gc2[i, j] / s
I_blocks = M1 @ x + M2 @ y
print(f"  I_b = M1 x + M2 y check:  max |diff| = "
      f"{np.max(np.abs(I_blocks - I_formula)):.2e}")
print("  note M1, M2 share parameters per device: weights g_b g_a/Σg, g_b g_c/Σg")
print("  -> raising g_c divisively shrinks the a→b weight (shunting inhibition)")

# ------------------------------------- Demo 3: multiplicative junctions -> bilinear
print("=" * 70)
print("DEMO 3: multiplier junctions -> polynomial multiplication in one shot")
p = np.array([3.0, 1.0, 2.0, 0.5])        # p(t) coefficients on a-lines
q = np.array([2.0, 0.0, 1.0, 1.5])        # q(t) coefficients on c-lines
Np = len(p)
kappa = 1.0 + 0.01 * rng.standard_normal((Np, Np))   # 1% device-gain mismatch
I_poly = np.zeros(2 * Np - 1)
for i in range(Np):
    for j in range(Np):
        I_poly[i + j] += kappa[i, j] * p[i] * q[j]    # I = k * V_a * V_c per device
exact = np.convolve(p, q)
print("  exact   (p*q):", np.array2string(exact, precision=3))
print("  tri-grid, 1% mismatch:", np.array2string(I_poly, precision=3))
print(f"  rel. error: {np.linalg.norm(I_poly - exact)/np.linalg.norm(exact):.2e}")

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))

k = np.arange(2 * N - 1)
axes[0].stem(k - 0.12, I_exact, linefmt='C0-', markerfmt='C0o', basefmt=' ',
             label='np.convolve(x, h)')
axes[0].stem(k + 0.12, I_net_good, linefmt='C3--', markerfmt='C3x', basefmt=' ',
             label='tri-grid b-line currents')
axes[0].set_xlabel('b-line index  k'); axes[0].set_ylabel('current (arb.)')
axes[0].set_title('Convolution read on 3rd line family\n(geometry does  k = i + j)')
axes[0].legend(fontsize=8)

axes[1].loglog(ratios, 100 * np.array(errs), 'C2o-')
axes[1].set_xlabel(r'wire quality  $G_{wire}/G_{device}$')
axes[1].set_ylabel('rel. error of convolution (%)')
axes[1].set_title('Effect of finite wire resistance\n(full nodal solve, 8×8 grid)')
axes[1].grid(True, which='both', alpha=0.3)

kk = np.arange(2 * Np - 1)
w = 0.35
axes[2].bar(kk - w / 2, exact, w, label='exact  p(t)·q(t)', color='C0')
axes[2].bar(kk + w / 2, I_poly, w, label='analog, 1% mismatch', color='C3')
axes[2].set_xlabel('coefficient index  k'); axes[2].set_ylabel('value')
axes[2].set_title('Polynomial multiplication\n(multiplier junctions, one shot)')
axes[2].legend(fontsize=8)

fig.suptitle("Tri-grid (triangular) crossbar — what the third line family computes",
             y=1.02, fontsize=12)
fig.tight_layout()
fig.savefig('trigrid_results.png', dpi=150, bbox_inches='tight')
print("\nSaved figure: trigrid_results.png")
