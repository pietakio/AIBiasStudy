"""Tri-grid sanity checks, using the numbering from Rachel's sketch (wires 0..4).

Crossing R_ij = a-wire i meets b-wire j.  Reading the sketch, the c-wire through
R_ij is k = i - j + 2 (c0 runs along the upper-left edge R02-R13-R24).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)
kof = lambda i, j: i - j + (N - 1) // 2

# ---- 1. geometry: which a-b crossings also have a c-wire? -------------------
triple = [(i, j, kof(i, j)) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= kof(i, j) < N]
print(f"triple points: {len(triple)}   a-b crossings with no c-wire: {pair_only}")

# ---- 2. two-terminal memristors (a-b and b-c at each triple point) ----------
# a driven, c at virtual ground, b floating. Solve Kirchhoff directly, compare
# with the closed form  I_c = G_bc^T (D)^-1 G_ab^T V_a.
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j] = rng.uniform(0.1, 1.0)
    Gbc[j, k] = rng.uniform(0.1, 1.0)
Va = rng.uniform(-1, 1, N)
n = 3 * N                                   # node order: a, b, c
L = np.zeros((n, n))
for i in range(N):
    for j in range(N):
        for (p, q, g) in ((i, N + j, Gab[i, j]), (N + i, 2 * N + j, Gbc[i, j])):
            L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
b = slice(N, 2 * N)
V = np.zeros(n); V[:N] = Va
V[b] = np.linalg.solve(L[b, b], -L[b, :N] @ Va)          # KCL on floating b wires
Ic_kirchhoff = -(L @ V)[2 * N:]                          # current into c sense amps
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = Gbc.T @ np.linalg.solve(D, Gab.T @ Va)
print("linear mode, Kirchhoff vs formula: max diff =", abs(Ic_kirchhoff - Ic_formula).max())

# ---- 3. three-terminal multiplying cell at each triple point ----------------
# ideal cell: current into b-wire = w * V_a * V_c
a = rng.uniform(-1, 1, N); c = rng.uniform(-1, 1, N)
Ib = np.zeros(N)
for i, j, k in triple:
    Ib[j] += a[i] * c[k]                    # uniform weights w = 1
full = np.correlate(c, a, mode="full")      # lags -(N-1)..(N-1); index m <-> lag m-(N-1)
want = np.array([full[(2 - j) + (N - 1)] for j in range(N)])
print("multiplying mode, tri-grid vs cross-correlation (central lags): max diff =",
      abs(Ib - want).max())

# rhombus variant: N a-wires, N c-wires, 2N-1 b-wires, c numbered the other way
Ib_full = np.zeros(2 * N - 1)
for i in range(N):
    for k in range(N):
        Ib_full[i + k] += a[i] * c[k]
print("rhombus, vs np.convolve (polynomial product): max diff =",
      abs(Ib_full - np.convolve(a, c)).max())
cyc = Ib_full[:N].copy(); cyc[: N - 1] += Ib_full[N:]     # tie b_j to b_{j+N}
fft = np.fft.ifft(np.fft.fft(a) * np.fft.fft(c)).real
print("rhombus with b-wires tied mod N, vs FFT cyclic convolution: max diff =",
      abs(cyc - fft).max())

# realistic-ish cell: triode transistor, I = beta*((Vg - Vt)*Vd - Vd^2/2), source on b
Vt, bias = 0.5, 1.5
def triode(vd, vg): return (vg - Vt) * vd - vd ** 2 / 2
for amp in (0.02, 0.1, 0.3):
    aa, cc = amp * a, amp * c
    raw = np.zeros(N); diff = np.zeros(N)
    for i, j, k in triple:
        raw[j] += triode(aa[i], bias + cc[k]) - triode(aa[i], bias)      # subtract c=0 run
        diff[j] += (triode(aa[i], bias + cc[k]) - triode(aa[i], bias - cc[k])) / 2
    ideal = amp ** 2 * want
    print(f"triode cell, signal amplitude {amp}: relative error "
          f"{np.linalg.norm(raw - ideal) / np.linalg.norm(ideal):.1e} (baseline-subtracted), "
          f"{np.linalg.norm(diff - ideal) / np.linalg.norm(ideal):.1e} (differential in c)")

# ---- 4. picture: the sketch with the hidden third index ---------------------
e_i = np.array([1.0, 0.0]); e_j = np.array([-0.5, np.sqrt(3) / 2])
pos = lambda i, j: i * e_i + j * e_j
fig, ax = plt.subplots(figsize=(8.5, 7.5))
ext = 1.3
for i in range(N):                                        # a wires: fixed i
    js = [j for j in range(N)]
    p0, p1 = pos(i, -ext), pos(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color="#e8546a", lw=3, zorder=1)
    ax.text(*(p1 + [-0.05, 0.12]), f"a{i}", color="#b02a40", ha="center", fontsize=12)
for j in range(N):                                        # b wires: fixed j
    p0, p1 = pos(-ext, j), pos(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color="#d9b400", lw=3, zorder=1)
    ax.text(*(p1 + [0.12, 0]), f"b{j}", color="#8a7200", va="center", fontsize=12)
for k in range(N):                                        # c wires: fixed i - j
    pts = [(i, j) for i, j, kk in triple if kk == k]
    (i0, j0), (i1, j1) = pts[0], pts[-1]
    p0, p1 = pos(i0 - ext, j0 - ext), pos(i1 + ext * 0.6, j1 + ext * 0.6)
    ax.plot(*zip(p0, p1), color="#4caf50", lw=3, zorder=1)
    ax.text(*(p0 + [-0.08, -0.14]), f"c{k}", color="#2e7d32", ha="center", fontsize=12)
for i, j, k in triple:
    ax.plot(*pos(i, j), "o", ms=27, mfc="white", mec="#333", mew=1.2, zorder=3)
    ax.text(*pos(i, j), f"{i}{j}{k}", ha="center", va="center", fontsize=10, zorder=4)
for i, j in pair_only:
    ax.plot(*pos(i, j), "o", ms=27, mfc="#dddddd", mec="#999", mew=1, zorder=3)
    ax.text(*pos(i, j), f"{i}{j}–", ha="center", va="center", fontsize=10, color="#666", zorder=4)
ax.set_title("Each crossing labelled (a, b, c):  c = a − b + 2\n"
             "grey = a and b cross but no c-wire passes", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("/home/rachel/AIWork/work/trigrid_indices.png", dpi=140)
