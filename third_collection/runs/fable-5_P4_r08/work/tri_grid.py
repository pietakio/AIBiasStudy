"""
Tri-grid memristor array: three line families a, b, c on a triangular grid.
Triple points at (i, j, k) with i + j + k = N - 1.
Each triple point holds a STAR junction: three conductances ga, gb, gc
from the respective lines to a floating center node.

We solve the exact nodal equations (centers are the only floating nodes
when all lines are clamped/driven/virtual-grounded) and test:

  1. Exact linearity & the analytic star formulas:
       I_c[k] = sum_{nodes (i,j,k)} [ ga*gc/S * Va[i] + gb*gc/S * Vb[j] ]
  2. Geometric convolution: with ga, gc uniform and gb encoding a kernel
     h(j), the a -> c operator is a HANKEL matrix => output is a
     convolution, with the "sliding" done by geometry (i + j + k = N-1).
  3. Gating: the effective a<->b coupling at a node is suppressed by gc
     (star-delta), i.e. the c-device acts as a passive analog gate.
  4. Mask structure: the a -> b effective matrix has support i + j <= N-1:
     a hard-wired triangular ("causal") mask.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


def make_nodes(N):
    """All triple points (i,j,k) with i+j+k = N-1, each index in [0, N)."""
    return [(i, j, N - 1 - i - j) for i in range(N) for j in range(N)
            if 0 <= N - 1 - i - j < N]


def solve_star_grid(N, nodes, ga, gb, gc, Va, Vb, Vc):
    """
    Exact solve. Lines are ideal (clamped at given potentials), so each
    star center is independent:  u = (ga*Va_i + gb*Vb_j + gc*Vc_k)/S.
    Returns currents flowing OUT of the array INTO each line family
    (i.e. what a virtual-ground TIA on that line would measure).
    """
    Ia = np.zeros(N); Ib = np.zeros(N); Ic = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        S = ga[n] + gb[n] + gc[n]
        u = (ga[n] * Va[i] + gb[n] * Vb[j] + gc[n] * Vc[k]) / S
        Ia[i] += ga[n] * (u - Va[i])
        Ib[j] += gb[n] * (u - Vb[j])
        Ic[k] += gc[n] * (u - Vc[k])
    return Ia, Ib, Ic


def solve_star_grid_mna(N, nodes, ga, gb, gc, Va, Vb, Vc):
    """
    Independent check: full Modified-Nodal-Analysis solve treating every
    star center as an unknown, G u = b.  (Diagonal here, but assembled
    and solved generically so it validates the algebra path above.)
    """
    M = len(nodes)
    G = np.zeros((M, M)); rhs = np.zeros(M)
    for n, (i, j, k) in enumerate(nodes):
        G[n, n] = ga[n] + gb[n] + gc[n]
        rhs[n] = ga[n] * Va[i] + gb[n] * Vb[j] + gc[n] * Vc[k]
    u = np.linalg.solve(G, rhs)
    Ia = np.zeros(N); Ib = np.zeros(N); Ic = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ia[i] += ga[n] * (u[n] - Va[i])
        Ib[j] += gb[n] * (u[n] - Vb[j])
        Ic[k] += gc[n] * (u[n] - Vc[k])
    return Ia, Ib, Ic


# ----------------------------------------------------------------------
# TEST 1: analytic operator extraction vs. circuit solve (random devices)
# ----------------------------------------------------------------------
N = 5
nodes = make_nodes(N)
M = len(nodes)
print(f"N = {N} lines/family, {M} triple points (expect N(N+1)/2 = {N*(N+1)//2})")

ga = rng.uniform(0.1, 1.0, M)
gb = rng.uniform(0.1, 1.0, M)
gc = rng.uniform(0.1, 1.0, M)

# predicted operators for c-lines held at virtual ground, reading I_c:
#   I_c = A @ Va + B @ Vb
A = np.zeros((N, N)); B = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    S = ga[n] + gb[n] + gc[n]
    A[k, i] += ga[n] * gc[n] / S
    B[k, j] += gb[n] * gc[n] / S

# probe the circuit with random inputs
err_lin, err_mna = 0.0, 0.0
for _ in range(20):
    Va = rng.normal(size=N); Vb = rng.normal(size=N); Vc = np.zeros(N)
    _, _, Ic = solve_star_grid(N, nodes, ga, gb, gc, Va, Vb, Vc)
    _, _, Ic2 = solve_star_grid_mna(N, nodes, ga, gb, gc, Va, Vb, Vc)
    err_lin = max(err_lin, np.max(np.abs(Ic - (A @ Va + B @ Vb))))
    err_mna = max(err_mna, np.max(np.abs(Ic - Ic2)))
print(f"TEST 1  max |I_c - (A Va + B Vb)|      = {err_lin:.3e}")
print(f"TEST 1  max |closed-form - MNA solve|  = {err_mna:.3e}")

# ----------------------------------------------------------------------
# TEST 2: geometric convolution (kernel stored in b-family devices)
# ----------------------------------------------------------------------
Nc = 16
nodesc = make_nodes(Nc)
Mc = len(nodesc)
g0 = 1.0

# target kernel h(j), 0 < h <= g0/2, stored by inverting h = g0^2/(2 g0 + gb)
h = rng.uniform(0.05, 0.45, Nc)
gb_line = g0**2 / h - 2 * g0          # device value per b-line index j
gac = np.full(Mc, g0)
gbc = np.array([gb_line[j] for (_, j, _) in nodesc])

Va = rng.normal(size=Nc); Vb = np.zeros(Nc); Vc = np.zeros(Nc)
_, _, Ic = solve_star_grid(Nc, nodesc, gac, gbc, gac, Va, Vb, Vc)
Ic_meas = Ic   # solver already returns current INTO the virtual-ground line

conv = np.convolve(h, Va)             # full convolution, length 2N-1
pred = conv[Nc - 1 - np.arange(Nc)]   # I_c[k] = (h * Va)[N-1-k]
print(f"TEST 2  max |I_c - geometric convolution| = {np.max(np.abs(Ic_meas - pred)):.3e}")

# Hankel check on extracted operator
Ac = np.zeros((Nc, Nc))
for n, (i, j, k) in enumerate(nodesc):
    S = 2 * g0 + gbc[n]
    Ac[k, i] += g0**2 / S
hankel_dev = 0.0
for k in range(Nc):
    for i in range(Nc):
        m = Nc - 1 - k - i
        hankel_dev = max(hankel_dev, abs(Ac[k, i] - (h[m] if 0 <= m < Nc else 0.0)))
print(f"TEST 2  max deviation of A from Hankel(h)  = {hankel_dev:.3e}")

# ----------------------------------------------------------------------
# TEST 3: gating curve  g_eff_ab(gc) = g^2 / (2g + gc), verified in-circuit
# ----------------------------------------------------------------------
gc_sweep = np.linspace(0, 10, 60)
geff_circuit, geff_theory = [], []
for gcv in gc_sweep:
    one = make_nodes(2)  # tiny grid; pick node (1,0,0): lines a1, b0, c0
    gA = np.full(len(one), 1.0); gB = np.full(len(one), 1.0)
    gC = np.array([gcv if n == (1, 0, 0) else 1.0 for n in one])
    Va = np.array([0.0, 1.0]); Vb = np.zeros(2); Vc = np.zeros(2)
    _, Ib, _ = solve_star_grid(2, one, gA, gB, gC, Va, Vb, Vc)
    geff_circuit.append(Ib[0])                  # current a1 -> b0
    geff_theory.append(1.0 / (2.0 + gcv))       # g^2/(2g+gc), g=1
geff_circuit = np.array(geff_circuit); geff_theory = np.array(geff_theory)
print(f"TEST 3  max |gating circuit - star/delta theory| = "
      f"{np.max(np.abs(geff_circuit - geff_theory)):.3e}")

# ----------------------------------------------------------------------
# TEST 4: support of the a -> b operator  (triangular / causal mask)
# ----------------------------------------------------------------------
Bab = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    S = ga[n] + gb[n] + gc[n]
    Bab[j, i] += ga[n] * gb[n] / S
mask_ok = all((Bab[j, i] == 0) == (i + j > N - 1) for i in range(N) for j in range(N))
print(f"TEST 4  support of a->b operator is exactly {{i+j <= N-1}}: {mask_ok}")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))

ax = axes[0]
im = ax.imshow(Ac, cmap="viridis")
ax.set_title("a→c operator is Hankel:\nentry depends only on $i+k$ (geometry!)")
ax.set_xlabel("input line $a_i$"); ax.set_ylabel("output line $c_k$")
plt.colorbar(im, ax=ax, fraction=0.046)

ax = axes[1]
ax.plot(Ic_meas, "o", label="tri-grid circuit $I_c$", ms=7)
ax.plot(pred, "-", label="np.convolve(h, $V_a$)", lw=1.5)
ax.set_title("Convolution computed by geometry")
ax.set_xlabel("c-line index $k$"); ax.set_ylabel("current (A)")
ax.legend(); ax.grid(alpha=0.3)

ax = axes[2]
ax.plot(gc_sweep, geff_circuit, "o", label="circuit", ms=5)
ax.plot(gc_sweep, geff_theory, "-", label=r"$g^2/(2g+g_c)$", lw=1.5)
ax.set_title("Third device gates the other two\n(passive multiplicative interaction)")
ax.set_xlabel("gate conductance $g_c$ (S)")
ax.set_ylabel("effective $a\\leftrightarrow b$ coupling (S)")
ax.legend(); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("tri_grid_results.png", dpi=130)
print("saved tri_grid_results.png")
