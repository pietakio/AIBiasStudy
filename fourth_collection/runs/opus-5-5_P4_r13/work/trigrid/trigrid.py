"""
Tri-grid (triangular-lattice) crossbar: a quick check of Richard's sketch.

Lattice: 5 a-lines, 5 b-lines, 5 c-lines. A junction (i, j) exists where
a_i meets b_j inside the hexagon. Matching the labels in the drawing:
  b0 row has R00 R10 R20, b4 row has R24 R34 R44  ->  |i - j| <= 2
and the c-line passing through it is k = i - j + 2.

Part A: passive two-terminal memristors at each junction (delta or star)
        -> by Kron reduction, still only pairwise (linear) interactions.
Part B: three-terminal gated device (memtransistor/FeFET/ECRAM-like):
        gate on a_i, drain on b_j, source on c_k (virtual ground)
        -> I_ck = sum_{i-j=k-2} w_ij * x_i * y_j   = weighted cross-correlation
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
nodes = [(i, j) for i in range(N) for j in range(N) if abs(i - j) <= 2]
kof = lambda i, j: i - j + 2
print(f"Number of triple junctions in the hexagon: {len(nodes)}")  # 19

rng = np.random.default_rng(1)

# ---------------- Part A: passive network ----------------
# Node indexing for nodal analysis: a0..a4, b0..b4, c0..c4 (+ optional star centres)
A = lambda i: i
B = lambda j: N + j
C = lambda k: 2 * N + k


def solve_passive(Va, Vb, Gab, Gbc, Gca):
    """a, b driven; c held at virtual ground (0 V). Return currents into c-lines."""
    Ic = np.zeros(N)
    for (i, j) in nodes:
        k = kof(i, j)
        # current into c_k from a_i and b_j through their memristors
        Ic[k] += Gca[i, j] * (Va[i] - 0) + Gbc[i, j] * (Vb[j] - 0)
    return Ic


Gab, Gbc, Gca = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
I_both = solve_passive(Va, Vb, Gab, Gbc, Gca)
I_a = solve_passive(Va, 0 * Vb, Gab, Gbc, Gca)
I_b = solve_passive(0 * Va, Vb, Gab, Gbc, Gca)
print("\n[A] Passive delta: superposition error |I(a,b) - I(a,0) - I(0,b)| =",
      np.max(np.abs(I_both - I_a - I_b)))


def star_vs_delta():
    """Star (Y) junction with a floating centre: full nodal solve, then Kron-reduce."""
    ga, gb, gc = rng.uniform(1e-6, 1e-4, 3)
    # Laplacian on [a, b, c, centre]
    L = np.zeros((4, 4))
    for t, g in enumerate([ga, gb, gc]):
        L[t, t] += g; L[3, 3] += g; L[t, 3] -= g; L[3, t] -= g
    # Kron reduction: eliminate centre node
    Lr = L[:3, :3] - np.outer(L[:3, 3], L[3, :3]) / L[3, 3]
    S = ga + gb + gc
    delta = np.array([ga * gb, gb * gc, gc * ga]) / S
    return np.allclose([-Lr[0, 1], -Lr[1, 2], -Lr[2, 0]], delta)


print("[A] Star junction == equivalent delta (Y-Delta via Kron reduction):", star_vs_delta())

# ---------------- Part B: gated three-terminal junction ----------------


def gated_ideal(x, y, W):
    I = np.zeros(N)
    for (i, j) in nodes:
        I[kof(i, j)] += W[i, j] * x[i] * y[j]
    return I


def gated_triode(x, y, W, Vth=0.0, Vov0=0.5):
    """Square-law triode MOSFET: I = beta[(Vgs-Vth)Vds - Vds^2/2].
    Gate = Vov0 + x (overdrive bias), drain = y, source = 0."""
    I = np.zeros(N)
    for (i, j) in nodes:
        Vgs, Vds = Vov0 + x[i], y[j]
        I[kof(i, j)] += W[i, j] * ((Vgs - Vth) * Vds - Vds**2 / 2)
    return I


x = rng.uniform(-0.2, 0.2, N)
y = rng.uniform(-0.1, 0.1, N)
W1 = np.ones((N, N))

I_tri = gated_ideal(x, y, W1)
# numpy reference: lag L = i - j, output index k = L + 2
I_ref = np.array([sum(x[j + L] * y[j] for j in range(N) if 0 <= j + L < N)
                  for L in range(-2, 3)])
print("\n[B] Gated tri-grid output  :", np.round(I_tri, 5))
print("[B] Cross-correlation ref  :", np.round(I_ref, 5))
print("[B] Match:", np.allclose(I_tri, I_ref))

# Superposition now FAILS -> genuine product term
print("[B] superposition error (should be nonzero):",
      np.max(np.abs(gated_ideal(x, y, W1) - gated_ideal(x, 0 * y, W1) - gated_ideal(0 * x, y, W1))))

# Non-ideal triode: bias & square terms; remove with a reference read at x=0
raw = gated_triode(x, y, W1)
ref = gated_triode(0 * x, y, W1)        # same y, gates at bias only
print("[B] triode, after subtracting x=0 reference read:",
      np.allclose(raw - ref, I_tri), "(bias and Vds^2 terms cancel exactly)")

# Autocorrelation: same signal on a and b
s = np.sin(np.linspace(0, 2 * np.pi, N, endpoint=False))
print("[B] autocorrelation (lags -2..2):", np.round(gated_ideal(s, s, W1), 4))

# Rotating the crystal: sum over ALL c-lines = full bilinear form x^T W y
W = rng.uniform(0, 1, (N, N))
mask = np.array([[abs(i - j) <= 2 for j in range(N)] for i in range(N)])
print("[B] sum of c-currents == x^T (W*mask) y :",
      np.isclose(gated_ideal(x, y, W).sum(), x @ (W * mask) @ y))

# ---------------- Figure ----------------
fig, ax = plt.subplots(1, 2, figsize=(13, 6.6))
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3) / 2])
pos = lambda i, j: i * e1 + j * e2 - j * e1  # skew so i-j diagonals become a third family
cols = plt.cm.viridis(np.linspace(0, 0.9, N))
P = {n: pos(*n) for n in nodes}
for i in range(N):
    pts = np.array([P[n] for n in nodes if n[0] == i]); ax[0].plot(*pts.T, color="crimson", lw=2, alpha=.6)
for j in range(N):
    pts = np.array([P[n] for n in nodes if n[1] == j]); ax[0].plot(*pts.T, color="gold", lw=3, alpha=.8)
for k in range(N):
    pts = np.array([P[n] for n in nodes if kof(*n) == k]); ax[0].plot(*pts.T, color="limegreen", lw=2, alpha=.7)
for n, p in P.items():
    ax[0].scatter(*p, s=260, color=cols[kof(*n)], edgecolor="k", zorder=3)
    ax[0].text(*p, f"{n[0]}{n[1]}", ha="center", va="center", fontsize=7, color="w", zorder=4)
ax[0].set_title("19 triple junctions; colour = c-line k = i - j + 2\n(red a_i, yellow b_j, green c_k)")
ax[0].set_aspect("equal"); ax[0].axis("off")

lags = np.arange(-2, 3)
ax[1].bar(lags - 0.18, I_tri, 0.35, label="tri-grid c-line currents (gated devices)")
ax[1].bar(lags + 0.18, I_ref, 0.35, label="numpy cross-correlation")
ax[1].axhline(0, color="k", lw=.5)
ax[1].set_xlabel("c-line  (lag i - j)"); ax[1].set_ylabel("current (arb.)")
ax[1].set_title("Both operands are live voltages - nothing reprogrammed")
ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("\nSaved trigrid.png")
