"""Tri-grid crossbar: geometry, passive (2-terminal) and gated (3-terminal) checks.

Labelling follows Rachel's sketch: R_ij sits where wire a_i crosses wire b_j,
and c-wire k passes through it when k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, OFF = 5, 2
rng = np.random.default_rng(0)


def c_index(i, j):
    return i - j + OFF


# ---------- 1. geometry / counting ----------
triple = [(i, j) for i in range(N) for j in range(N) if 0 <= c_index(i, j) < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= c_index(i, j) < N]
print(f"a-b crossings: {N*N}, of which triple points: {len(triple)}, a-b only: {len(ab_only)}")
print(f"all pairwise crossings: {3*N*N} = 3*{len(triple)} (at triple points) + {3*len(ab_only)} (two-wire corners)")
print("c-wire membership (which R_ij each c-wire touches):")
for k in range(N):
    print(f"  c{k}: " + ", ".join(f"R{i}{j}" for (i, j) in triple if c_index(i, j) == k))

# addressing: pick one a, one b, one c wire -> how many active wires does each site see?
i0, j0 = 1, 3
k0 = c_index(i0, j0)
counts = {}
for (i, j) in triple:
    n = (i == i0) + (j == j0) + (c_index(i, j) == k0)
    counts[n] = counts.get(n, 0) + 1
print(f"selecting a{i0}, b{j0}, c{k0}: sites by number of active wires -> {dict(sorted(counts.items()))}")

# ---------- 2. passive two-terminal network: A driven, B floating, C grounded ----------
Gab = rng.uniform(0.1, 1.0, (N, N))   # a_i - b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # b_j - c_k
Gac = rng.uniform(0.1, 1.0, (N, N))   # a_i - c_k
Va = rng.uniform(-1, 1, N)

# brute force: full 15-node Laplacian, solve for floating B
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B], W[B, C], W[A, C] = Gab, Gbc, Gac
W = W + W.T
L = np.diag(W.sum(1)) - W
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)           # C at 0 V
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_brute = -(L @ V)[C]                                  # current flowing INTO the grounded c-wires

# closed form: skip term + normalised product
D = Gab.sum(0) + Gbc.sum(1)
M_eff = Gac.T + Gbc.T @ np.diag(1 / D) @ Gab.T
print("\npassive: max |brute - closed form| =", np.abs(Ic_brute - M_eff @ Va).max())
print("passive: floating b-wire voltages are convex-ish averages:",
      np.allclose(Vb, (Gab.T @ Va) / D))

# ---------- 3. gated three-terminal elements at triple points ----------
a = rng.uniform(-1, 1, N)
b = rng.uniform(-1, 1, N)
T = np.zeros((N, N))
for (i, j) in triple:
    T[i, j] = 1.0                       # uniform programmed weights
Ic = np.zeros(N)
for (i, j) in triple:
    Ic[c_index(i, j)] += T[i, j] * a[i] * b[j]
print("\ngated, uniform weights: c-currents == np.correlate(a, b, 'same') ?",
      np.allclose(Ic, np.correlate(a, b, "same")))
print("                        == np.convolve(a, b[::-1], 'same') ?",
      np.allclose(Ic, np.convolve(a, b[::-1], "same")))

# fixing the a-voltages turns the b->c map into a Hankel matrix set by a
# (entry depends only on k + j; flip one index order and it is Toeplitz)
M = np.zeros((N, N))
for (i, j) in triple:
    M[c_index(i, j), j] = a[i]
Mf = M[:, ::-1]
print("b->c matrix programmed by a is Hankel (constant along anti-diagonals):",
      all(np.allclose(np.diag(Mf, d), np.diag(Mf, d)[0]) for d in range(-N + 1, N)))
print("  and it reproduces the c-currents: ", np.allclose(M @ b, Ic))

# c-wires read the diagonals of a stored matrix (centre wire = trace)
G = rng.uniform(0.1, 1.0, (N, N))
diag_sums = np.array([np.trace(G, offset=-(k - OFF)) for k in range(N)])
Ic2 = np.zeros(N)
for (i, j) in triple:
    Ic2[c_index(i, j)] += G[i, j]
print("with all a,b inputs = 1: c-currents are the diagonal sums of G, c2 = trace:",
      np.allclose(Ic2, diag_sums), "| trace =", round(np.trace(G), 4), "c2 =", round(Ic2[OFF], 4))

# ---------- 4. picture ----------
def P(i, j):
    return np.array([i - j / 2, j * np.sqrt(3) / 2])

fig, ax = plt.subplots(figsize=(8, 7.5))
ext = 2.6
col = dict(a="#e0457b", b="#d4a800", c="#3fae3f")
for i in range(N):
    d = P(i, N - 1) - P(i, 0); d /= np.linalg.norm(d)
    p, q = P(i, 0) - ext * d, P(i, N - 1) + ext * d
    ax.plot(*zip(p, q), color=col["a"], lw=3, alpha=.8, zorder=1)
    ax.text(*(q + 0.25 * d), f"$a_{i}$", color=col["a"], ha="center", va="center", fontsize=12)
for j in range(N):
    p, q = P(0, j) - np.array([ext, 0]), P(N - 1, j) + np.array([ext, 0])
    ax.plot(*zip(p, q), color=col["b"], lw=3, alpha=.8, zorder=1)
    ax.text(*(q + np.array([0.3, 0])), f"$b_{j}$", color=col["b"], ha="center", va="center", fontsize=12)
dc = np.array([0.5, np.sqrt(3) / 2])
for k in range(N):
    pts = [P(i, j) for i in range(N) for j in range(N) if c_index(i, j) == k]
    # extend each c line to span the whole star
    base = pts[0]
    ts = [-(N - 1) - ext, (N - 1) + ext]
    mid = P(k - OFF + 2, 2)  # point on line at row 2
    p, q = mid - (2 + ext) * dc * 1.0 - 0 * dc, mid + (2 + ext) * dc
    ax.plot(*zip(p, q), color=col["c"], lw=3, alpha=.8, zorder=1)
    ax.text(*(p - 0.3 * dc), f"$c_{k}$", color=col["c"], ha="center", va="center", fontsize=12)

for (i, j) in triple:
    ax.plot(*P(i, j), "o", ms=13, color="#2b2b55", zorder=3)
    ax.text(*(P(i, j) + np.array([0.0, -0.27])), f"$R_{{{i}{j}}}$", ha="center", fontsize=8, zorder=4)
# two-wire crossings: a-b, b-c, a-c corners
two = []
for (i, j) in ab_only:
    two.append(P(i, j))
for j in range(N):            # b-c crossings where a index is out of range
    for k in range(N):
        i = k + j - OFF
        if not 0 <= i < N:
            two.append(P(i, j))
for i in range(N):            # a-c crossings where b index is out of range
    for k in range(N):
        j = i - k + OFF
        if not 0 <= j < N:
            two.append(P(i, j))
two = np.array(two)
ax.plot(two[:, 0], two[:, 1], "o", ms=11, mfc="white", mec="#2b2b55", mew=1.8, zorder=3)
ax.plot([], [], "o", ms=11, color="#2b2b55", label=f"triple point ({len(triple)}): all three wires meet")
ax.plot([], [], "o", ms=10, mfc="white", mec="#2b2b55", mew=1.8, label=f"two-wire crossing ({len(two)})")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), fontsize=9, framealpha=.95, ncol=2)
ax.set_title("Tri-grid, 5 wires per family: c-wire $k$ touches $R_{ij}$ with $k = i - j + 2$\n"
             "(c-wires run along the diagonals of the a-b matrix; $c_2$ is the main diagonal)", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("trigrid_layout.png", dpi=140)
print("\nsaved trigrid_layout.png;", len(two), "two-wire crossings drawn")
