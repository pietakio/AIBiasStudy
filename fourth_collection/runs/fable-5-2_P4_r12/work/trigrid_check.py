"""Checks on Richard's tri-grid (3 wire families a, b, c on a triangular lattice, N=5 each).

Labelling follows the drawing: R_ij sits where Va_i crosses Vb_j.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
m = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. incidence structure ----------
# c-line through R_ij: lines running lower-left -> upper-right keep (i - j) constant.
triples = [(i, j, i - j + m) for i, j in itertools.product(range(N), repeat=2)
           if 0 <= i - j + m < N]
pair_only = [(i, j) for i, j in itertools.product(range(N), repeat=2)
             if not 0 <= i - j + m < N]
print(f"triple points: {len(triples)}   a-b crossings with no c wire: {pair_only}")

# each pair of wires (from different families) meets at most once -> partial Latin square
for x, y in [(0, 1), (1, 2), (0, 2)]:
    pairs = [(t[x], t[y]) for t in triples]
    assert len(pairs) == len(set(pairs))
print("every (a,b), (b,c), (a,c) wire pair shares at most one triple point: OK")

# ---------- 2. multiplicative 3-terminal device at each triple point ----------
a, b = rng.normal(size=N), rng.normal(size=N)
I_c = np.zeros(N)
for i, j, k in triples:
    I_c[k] += a[i] * b[j]          # device current ~ V_a * V_b, summed on wire c_k (KCL)
print("\nc-wire currents      :", np.round(I_c, 4))
print("np.correlate 'same'  :", np.round(np.correlate(a, b, "same"), 4))
assert np.allclose(I_c, np.correlate(a, b, "same"))

# flip the numbering of the b family -> convolution (polynomial multiplication)
I_conv = np.zeros(N)
for i, j, k in triples:
    I_conv[k] += a[i] * b[N - 1 - j]
assert np.allclose(I_conv, np.convolve(a, b, "same"))
print("b numbering reversed -> matches np.convolve 'same': OK")

# rhombus variant: 2N-1 c wires, every a-b crossing becomes a triple point
I_full = np.zeros(2 * N - 1)
for i, j in itertools.product(range(N), repeat=2):
    I_full[i + j] += a[i] * b[j]
assert np.allclose(I_full, np.convolve(a, b, "full"))
print("2N-1 c wires -> full polynomial product a(x)*b(x): OK")

# ---------- 3. passive 2-terminal memristors, c family left floating ----------
# full K_{N,N,N} coupling: G_ab, G_bc, G_ac. Drive a, ground b, float c, solve KCL.
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, size=(N, N)) for _ in range(3))
L = np.zeros((3 * N, 3 * N))                      # weighted graph Laplacian
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
L[A, B], L[B, A] = -Gab, -Gab.T
L[B, C], L[C, B] = -Gbc, -Gbc.T
L[A, C], L[C, A] = -Gac, -Gac.T
L[np.diag_indices(3 * N)] = -L.sum(axis=1)

Va = rng.normal(size=N)
Vc = np.linalg.solve(L[C, C], -L[C, A] @ Va)      # KCL at floating c wires (Vb = 0)
I_b = -(L[B, A] @ Va + L[B, C] @ Vc)              # current collected by grounded b wires

D = np.diag(Gac.sum(axis=0) + Gbc.sum(axis=0))    # total conductance hanging on each c wire
G_eff = Gab.T + Gbc @ np.linalg.inv(D) @ Gac.T
assert np.allclose(I_b, G_eff @ Va)
print("\nfloating c layer: I_b = (G_ab + G_bc D^-1 G_ca) V_a  matches nodal solve: OK")

# ---------- 4. wire-graph counts ----------
print(f"\npairwise crossings, 3 families of {N}: {3 * N * N}"
      f"  vs best 2-family split of {3 * N} wires: {(3 * N // 2) * (3 * N - 3 * N // 2)}")

# ---------- figure ----------
e1, e2 = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e1 + j * e2
fig, ax = plt.subplots(figsize=(8, 7.5))
ext = 1.3
for i in range(N):                                # a wires (fixed i)
    p, q = P(i, -ext), P(i, N - 1 + ext)
    ax.plot(*zip(p, q), color="#e4572e", lw=2, zorder=1)
    ax.text(*(q + [-0.15, 0.12]), f"$V_{{a{i}}}$", color="#e4572e", ha="center", fontsize=12)
for j in range(N):                                # b wires (fixed j)
    p, q = P(-ext - 0.5 + j * 0.5, j), P(N - 1 + ext + 1 + j * 0.5, j)
    p[0], q[0] = -3.6, 6.0
    ax.plot(*zip(p, q), color="#c9a400", lw=2, zorder=1)
    ax.text(q[0] + 0.1, q[1], f"$V_{{b{j}}}$", color="#9a7d00", va="center", fontsize=12)
for k in range(N):                                # c wires (fixed i-j)
    d = k - m
    pts = [P(i, i - d) for i in (-1.6, N + 0.6)]
    ax.plot(*zip(*pts), color="#3aa655", lw=2, zorder=1)
    ax.text(*(pts[0] + [-0.1, -0.25]), f"$V_{{c{k}}}$", color="#2a7d3f", ha="center", fontsize=12)
cm = plt.get_cmap("viridis")
for i, j, k in triples:
    x, y = P(i, j)
    ax.scatter(x, y, s=330, color=cm(k / (N - 1)), edgecolor="k", zorder=3)
    ax.text(x, y, f"{i}{j}", ha="center", va="center", fontsize=8,
            color="w" if k < 3 else "k", zorder=4)
for i, j in pair_only:
    x, y = P(i, j)
    ax.scatter(x, y, s=330, facecolor="white", edgecolor="k", linestyle="--", zorder=3)
    ax.text(x, y, f"{i}{j}", ha="center", va="center", fontsize=8, zorder=4)
ax.set_title("Tri-grid, N=5: 19 triple points (colour = c index = i − j + 2)\n"
             "dashed = a–b crossings with no c wire", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_structure.png", dpi=140)
print("saved trigrid_structure.png")
