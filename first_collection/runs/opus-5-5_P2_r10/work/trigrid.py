"""Tri-grid (triangular-lattice) crossbar: structural and computational checks.
Indexing read from the sketch: node (i,j) = crossing of a_i and b_j, lying on c_k with k = i - j + (s-1).
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)

s = 3                      # hexagon side (sketch: s=3 -> 5 lines per family)
N = 2*s - 1
nodes = [(i, j, i - j + s - 1) for i in range(N) for j in range(N) if abs(i - j) <= s - 1]
print(f"lines/family={N}, nodes={len(nodes)} (formula 3s^2-3s+1={3*s*s-3*s+1}), full square={N*N}")
for fam, idx in (("a", 0), ("b", 1), ("c", 2)):
    print(f"  nodes per {fam}-line:", [sum(n[idx] == m for n in nodes) for m in range(N)])
# each pair of lines from different families meets at most once
from collections import Counter
for p, q in ((0, 1), (0, 2), (1, 2)):
    assert max(Counter((n[p], n[q]) for n in nodes).values()) == 1
print("  any two lines from different families share <= 1 node: OK")

# ---------- 1. Passive linear case: Y (star) device at each node ----------
# Unknowns: internal node voltages; all 3N lines held at fixed potentials (drivers / virtual grounds).
G = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}   # leg conductances to a, b, c
def line_currents(Va, Vb, Vc):
    I = {"a": np.zeros(N), "b": np.zeros(N), "c": np.zeros(N)}
    for (i, j, k), (ga, gb, gc) in G.items():
        vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # floating internal node
        I["a"][i] += ga*(vn - Va[i]); I["b"][j] += gb*(vn - Vb[j]); I["c"][k] += gc*(vn - Vc[k])
    return np.concatenate([I["a"], I["b"], I["c"]])
# Build the 3N x 3N transfer matrix column by column and check it is a symmetric graph Laplacian
L = np.column_stack([-line_currents(*np.split(e, 3)) for e in np.eye(3*N)])
print("\nPassive Y-node network:")
print("  symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0),
      "| PSD:", np.linalg.eigvalsh(L).min() > -1e-12)
v1, v2 = rng.normal(size=3*N), rng.normal(size=3*N)
print("  superposition holds:", np.allclose(-line_currents(*np.split(v1+2*v2, 3)), L@v1 + 2*L@v2))
# Y->Delta: off-diagonal blocks are three banded N x N 'crossbars'
Gab = -L[:N, N:2*N]; Gac = -L[:N, 2*N:]; Gbc = -L[N:2*N, 2*N:]
print("  G_ab support (banded |i-j|<=s-1):\n", (Gab > 0).astype(int))

# ---------- 2. Gated (three-terminal) case ----------
# Device current a_i -> b_j: I = w_ij * g(V_c_k) * V_a_i, with g linear in its operating range.
W = rng.uniform(0.2, 1.0, (N, N))
x = rng.normal(size=N); z = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += W[i, j] * z[k] * x[i]
T = np.array([[z[i - j + s - 1] if abs(i - j) <= s - 1 else 0 for j in range(N)] for i in range(N)])
print("\nGated case: I_b == (W o T(z))^T x :", np.allclose(Ib, (W*T).T @ x))
# Uniform weights: output is a windowed cross-correlation of the two input vectors
Ib_u = np.zeros(N)
for i, j, k in nodes:
    Ib_u[j] += x[i] * z[k]
ref = np.array([sum(x[i] * z[i - j + s - 1] for i in range(N) if 0 <= i - j + s - 1 < N) for j in range(N)])
print("Uniform weights: I_b_j == sum_i x_i z_(i-j+s-1) (cross-correlation):", np.allclose(Ib_u, ref))
full = np.correlate(x, z, mode="full")   # full[m] = sum_n x[n + m - (N-1)] z[n]
lags = (N - 1) + np.arange(N) - (s - 1)    # output j  <->  lag (j - (s-1))
print("  equals np.correlate(x, z) at lags -(s-1)..+(s-1):", np.allclose(Ib_u, full[lags]))

# ---------- Figure: sketch geometry vs. sheared (Manhattan) equivalent ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
c60 = np.array([[1, 0.5], [0, np.sqrt(3)/2]])        # lattice basis for triangular drawing
cmap = plt.cm.tab10
for panel, B, title in ((0, c60, "Triangular layout (as sketched)"),
                        (1, np.eye(2), "Same topology, sheared: square crossbar + diagonal c-lines")):
    A = ax[panel]
    P = {(i, j): B @ np.array([i - j*0.0, j]) for i in range(N) for j in range(N)}
    if panel == 0:
        P = {(i, j): B @ np.array([i - j, j]) for i in range(N) for j in range(N)}
    for m in range(N):
        pa = np.array([P[(m, j)] for j in range(N) if abs(m - j) <= s-1]); A.plot(*pa.T, color="tab:red", lw=2)
        pb = np.array([P[(i, m)] for i in range(N) if abs(i - m) <= s-1]); A.plot(*pb.T, color="goldenrod", lw=2)
        pc = np.array([P[(i, j)] for i, j, k in nodes if k == m]); A.plot(*pc.T, color="tab:green", lw=2)
    for i, j, k in nodes:
        A.plot(*P[(i, j)], "ko", ms=5); A.annotate(f"{i}{j}|{k}", P[(i, j)], fontsize=7, xytext=(3, 3), textcoords="offset points")
    A.set_title(title, fontsize=10); A.set_aspect("equal"); A.axis("off")
fig.text(0.5, 0.02, "red = a_i, yellow = b_j, green = c_k;  label 'ij|k' with k = i - j + 2", ha="center")
plt.savefig("trigrid_topology.png", dpi=150, bbox_inches="tight")
print("\nsaved trigrid_topology.png")
