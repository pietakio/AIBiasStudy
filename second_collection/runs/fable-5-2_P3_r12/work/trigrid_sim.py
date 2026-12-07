"""Tri-grid memristor array: two quick checks.

Three wire families A, B, C at 0/60/120 degrees.

Check 1 (two-terminal memristors between each pair of layers):
    Drive A with voltages, hold C at virtual ground, leave B floating.
    Solve the full resistor network by nodal analysis and compare with
        I_C = (G_AC^T + G_BC^T D^-1 G_AB^T) V_A,
    D = diag(total conductance hanging on each B wire).
    Also: how a shunt conductance g0 on every B wire turns the normalised
    product into a plain matrix product (at the cost of signal size).

Check 2 (three-terminal cell at each triple point, i + j = k):
    A_i drives, B_j gates, C_k collects.  Ideal cell: I = w * a_i * b_j,
    so C reads out a (weighted) convolution of a and b.
    Physical-ish cell: memristor G_m in series with a transistor channel
    G_ch = beta * b_j.  How good is the convolution as G_ch/G_m varies?
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


# ---------------------------------------------------------------- check 1
def solve_tripartite(G_AB, G_BC, G_AC, V_A, g0=0.0):
    """Nodal analysis. A driven, C grounded, B floating (+ shunt g0 to ground).
    Returns currents flowing into the C wires."""
    nA, nB = G_AB.shape
    nC = G_BC.shape[1]
    N = nA + nB + nC
    L = np.zeros((N, N))
    a = lambda i: i
    b = lambda j: nA + j
    c = lambda k: nA + nB + k

    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

    for i in range(nA):
        for j in range(nB):
            add(a(i), b(j), G_AB[i, j])
        for k in range(nC):
            add(a(i), c(k), G_AC[i, k])
    for j in range(nB):
        for k in range(nC):
            add(b(j), c(k), G_BC[j, k])
        L[b(j), b(j)] += g0

    V = np.zeros(N)
    V[:nA] = V_A
    B = slice(nA, nA + nB)
    known = np.r_[0:nA, nA + nB:N]
    V[B] = np.linalg.solve(L[B, B], -L[B][:, known] @ V[known])
    I = L @ V                      # current leaving each node into the network
    return -I[nA + nB:], V[B]      # current arriving at C wires


n = 6
G_AB, G_BC, G_AC = (rng.uniform(1e-6, 1e-4, (n, n)) for _ in range(3))
V_A = rng.uniform(-0.2, 0.2, n)

I_sim, U_B = solve_tripartite(G_AB, G_BC, G_AC, V_A)
D = np.diag(G_AB.sum(0) + G_BC.sum(1))
I_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T) @ V_A
print("Check 1: floating-B tri-grid vs  (G_AC^T + G_BC^T D^-1 G_AB^T) V_A")
print("  max relative error:", np.max(np.abs(I_sim - I_formula) / np.abs(I_formula)))
skip = G_AC.T @ V_A
print("  share of |I_C| carried by the direct A-C 'skip' term: %.0f%%"
      % (100 * np.linalg.norm(skip) / (np.linalg.norm(skip) + np.linalg.norm(I_sim - skip))))

print("\n  Shunting every B wire with g0 (A-C devices off):")
print("  g0 / mean device G | error vs plain product G_BC^T G_AB^T V_A / g0 | signal vs single crossbar")
g_mean = G_AB.mean()
shunt_rows = []
for ratio in [0, 1, 10, 100, 1000]:
    g0 = ratio * g_mean
    I_s, _ = solve_tripartite(G_AB, G_BC, 0 * G_AC, V_A, g0=g0)
    if g0 > 0:
        target = G_BC.T @ G_AB.T @ V_A / g0
        err = np.linalg.norm(I_s - target) / np.linalg.norm(target)
    else:
        err = np.nan
    sig = np.linalg.norm(I_s) / np.linalg.norm(G_AB.T @ V_A)
    shunt_rows.append((ratio, err, sig))
    print("  %18g | %45s | %.4f" % (ratio, "n/a" if np.isnan(err) else "%.1f%%" % (100 * err), sig))


# ---------------------------------------------------------------- check 2
def trigrid_bilinear(a, b, W=None, cell=None):
    """C_k = sum over triple points i + j = k of cell(a_i, b_j, W_ij)."""
    n, m = len(a), len(b)
    W = np.ones((n, m)) if W is None else W
    cell = cell or (lambda ai, bj, w: w * ai * bj)
    out = np.zeros(n + m - 1)
    for i in range(n):
        for j in range(m):
            out[i + j] += cell(a[i], b[j], W[i, j])
    return out


n = 8
a = rng.uniform(0, 1, n)
b = rng.uniform(0, 1, n)
ideal = trigrid_bilinear(a, b)
print("\nCheck 2: ideal three-terminal cells at triple points")
print("  max |C - np.convolve(a, b)| =", np.max(np.abs(ideal - np.convolve(a, b))))

# cyclic version: tie C_k to C_{k+n} off-chip
cyc = ideal[:n].copy(); cyc[: n - 1] += ideal[n:]
fft_cyc = np.real(np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)))
print("  tie C_k to C_(k+n): max |C - cyclic convolution| =", np.max(np.abs(cyc - fft_cyc)))

print("\n  Series memristor + transistor channel (G_ch = beta*b_j, all G_m equal):")
print("  max G_ch / G_m | relative error of the convolution (after best overall rescale)")
ratios = np.logspace(-3, 1, 9)
errs = []
for r in ratios:
    Gm = 1.0
    beta = r * Gm                               # b in [0,1] so max G_ch = beta
    cell = lambda ai, bj, w: ai * (Gm * beta * bj) / (Gm + beta * bj + 1e-300)
    out = trigrid_bilinear(a, b, cell=cell)
    scale = out @ ideal / (ideal @ ideal)       # forgive a global gain
    errs.append(np.linalg.norm(out - scale * ideal) / np.linalg.norm(scale * ideal))
    print("  %14.3g | %.2f%%" % (r, 100 * errs[-1]))


# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
cols = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
ang = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}
s3 = np.sqrt(3) / 2


def draw_family(axis, name, offsets, R=3.3):
    d = np.array([np.cos(ang[name]), np.sin(ang[name])])
    nrm = np.array([-d[1], d[0]])
    for o in offsets:
        p = o * nrm
        axis.plot(*np.c_[p - R * d, p + R * d], color=cols[name], lw=2, alpha=0.85)


# panel 1: triple-point layout (all three families meet at each site)
m = 3
offs = s3 * np.arange(-m, m + 1)
for f in "ABC":
    draw_family(ax[0], f, offs)
pts = [(i + 0.5 * j, s3 * j) for i in range(-2 * m, 2 * m + 1) for j in range(-m, m + 1)
       if abs(i) <= m and abs(j) <= m and abs(i + j) <= m]
ax[0].scatter(*zip(*pts), s=70, color="k", zorder=5)
ax[0].set_title("Layout 1: triple points\n3 wires meet at every site  (i + j + k = 0)")

# panel 2: offset layout -> only pairwise crossings (kagome)
draw_family(ax[1], "A", offs)
draw_family(ax[1], "B", offs)
draw_family(ax[1], "C", offs + s3 / 2)
ax[1].set_title("Layout 2: one family shifted half a pitch\nonly pairwise crossings (kagome pattern)")
for axis in ax[:2]:
    axis.set_aspect("equal"); axis.set_xlim(-3.4, 3.4); axis.set_ylim(-3.4, 3.4); axis.axis("off")
    for f, y in zip("ABC", (0.97, 0.91, 0.85)):
        axis.text(0.02, y, f + " wires", color=cols[f], transform=axis.transAxes, fontsize=11, weight="bold")

# panel 3: convolution quality vs device regime
ax[2].loglog(ratios, 100 * np.array(errs), "o-", color="#6c3483")
ax[2].set_xlabel("max transistor-channel conductance / memristor conductance")
ax[2].set_ylabel("convolution error (%)")
ax[2].set_title("Layout 1 with gated cells: C wires read a * b\nhow multiplicative is a series gate + memristor?")
ax[2].grid(True, which="both", alpha=0.3)

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid_overview.png", dpi=130)
print("\nsaved trigrid_overview.png")
