"""Tri-grid memristor array: sanity checks + geometry figure.

1. Tripartite resistive network (A driven, B floating, C virtual ground):
   full nodal (Kirchhoff) solve vs. closed-form Schur complement.
2. Triple-point lattice with bilinear 3-terminal elements: the third wire
   family sums anti-diagonals (k = i + j), i.e. computes a convolution.
3. Figure of the two candidate geometries.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------- 1. tripartite network, B floating ----------
nA, nB, nC = 6, 3, 5
GAB = rng.uniform(0.1, 1.0, (nA, nB))
GBC = rng.uniform(0.1, 1.0, (nB, nC))
GAC = rng.uniform(0.1, 1.0, (nA, nC))
VA = rng.uniform(-1, 1, nA)

# Full nodal analysis: build the graph Laplacian over all A, B, C nodes.
n = nA + nB + nC
L = np.zeros((n, n))
def stamp(a, b, g):
    L[a, a] += g; L[b, b] += g; L[a, b] -= g; L[b, a] -= g
for i in range(nA):
    for j in range(nB):
        stamp(i, nA + j, GAB[i, j])
    for k in range(nC):
        stamp(i, nA + nB + k, GAC[i, k])
for j in range(nB):
    for k in range(nC):
        stamp(nA + j, nA + nB + k, GBC[j, k])

iA = np.arange(nA); iB = nA + np.arange(nB); iC = nA + nB + np.arange(nC)
# Unknown: VB (floating, zero net current). VA given, VC = 0.
VB = np.linalg.solve(L[np.ix_(iB, iB)], -L[np.ix_(iB, iA)] @ VA)
V = np.concatenate([VA, VB, np.zeros(nC)])
I_C_nodal = -(L @ V)[iC]          # current flowing into each grounded C wire

# Closed form: W = GAC^T + GBC^T D^-1 GAB^T,  D = diag(total conductance on each B wire)
D = np.diag(GAB.sum(0) + GBC.sum(1))
W = GAC.T + GBC.T @ np.linalg.inv(D) @ GAB.T
I_C_formula = W @ VA

print("1. Tripartite network, B floating")
print("   max |nodal - formula| =", np.abs(I_C_nodal - I_C_formula).max())
print("   rank of direct path GAC         :", np.linalg.matrix_rank(GAC))
print("   rank of B-mediated path          :", np.linalg.matrix_rank(GBC.T @ np.linalg.inv(D) @ GAB.T),
      f"(nB = {nB})")
# linear in V, but NOT linear in the stored conductances:
W2 = GAC.T + (2 * GBC).T @ np.linalg.inv(np.diag(GAB.sum(0) + 2 * GBC.sum(1))) @ GAB.T
print("   doubling GBC doubles mediated path? ",
      np.allclose(W2 - GAC.T, 2 * (W - GAC.T)))

# ---------- 2. triple-point lattice, bilinear elements ----------
N = 5
a = rng.integers(-3, 4, N).astype(float)
b = rng.integers(-3, 4, N).astype(float)
g = np.ones((N, N))                      # uniform devices
out = np.zeros(2 * N - 1)                # one C wire per anti-diagonal
for i in range(N):
    for j in range(N):
        out[i + j] += g[i, j] * a[i] * b[j]   # device at (i,j) sits under C wire k=i+j
print("\n2. Triple-point lattice with bilinear elements")
print("   C-wire currents :", out)
print("   np.convolve(a,b):", np.convolve(a, b))
print("   match:", np.allclose(out, np.convolve(a, b)))
print(f"   sites: {N*N} (N^2), C wires: {2*N-1}; a free rank-3 tensor would need {N**3}")

# ---------- 3. geometry figure ----------
fig, axes = plt.subplots(1, 2, figsize=(12, 6.6))
cols = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
dirs = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}   # line directions
h = np.sqrt(3) / 2                                        # line spacing for unit lattice

def draw(ax, offsetC, title):
    R = 3.2
    for name, th in dirs.items():
        d = np.array([np.cos(th), np.sin(th)]); nrm = np.array([-d[1], d[0]])
        for m in range(-4, 5):
            off = m * h + (offsetC if name == "C" else 0.0)
            p0 = off * nrm - 6 * d; p1 = off * nrm + 6 * d
            ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=cols[name], lw=2.2,
                    alpha=0.85, label=f"layer {name}" if m == -4 else None)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=11)
    ax.legend(loc="upper right", fontsize=9, framealpha=0.95)

draw(axes[0], 0.0,
     "Variant 1: triple points\nall three wires meet at each site (k = i + j)\n"
     "N² sites; room for a 3-terminal device or a Δ of three memristors")
draw(axes[1], h / 2,
     "Variant 2: kagome (third family shifted half a pitch)\nonly pairwise crossings: "
     "A×B, B×C, A×C\nthree separate 2-terminal matrices")
plt.tight_layout(rect=(0, 0, 1, 0.97))
plt.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=140)
print("\n3. wrote trigrid_geometries.png")
