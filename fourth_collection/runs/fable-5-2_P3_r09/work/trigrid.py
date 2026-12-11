"""Tri-grid (three wire families at 60 deg) -- structure + two computing modes.
Labelling follows Richard's sketch: a_i (red), b_j (yellow, horizontal), c_k (green)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

# ---------- 1. geometry: which c wire passes through the a_i / b_j crossing? ----------
# unit triangular lattice: row j at height j*sqrt(3)/2; a_i shifts -1/2 per row, c_k shifts +1/2 per row
def node_xy(i, j):
    return (i - j / 2, j * np.sqrt(3) / 2)

def c_index(i, j):
    x, y = node_xy(i, j)
    x_at_row0 = x - j / 2          # slide down the +60deg line to row 0
    return int(round(x_at_row0)) + (N - 1) // 2

K = np.array([[c_index(i, j) for j in range(N)] for i in range(N)])
inside = (K >= 0) & (K < N)
print("c index at node (i,j)  [rows i = a wire, cols j = b wire], '.' = no c wire there")
for i in range(N):
    print("  ", " ".join(str(K[i, j]) if inside[i, j] else "." for j in range(N)))
print("triple nodes:", inside.sum(), " two-wire-only crossings:", (~inside).sum())
assert all(K[i, j] == i - j + 2 for i in range(N) for j in range(N))
print("=> k = i - j + 2 confirmed\n")

# ---------- 2. passive mode: 2-terminal memristors between each pair of layers ----------
Gab = rng.uniform(0.1, 1, (N, N)) * inside          # a_i <-> b_j
Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))      # b_j <-> c_k ,  a_i <-> c_k
for i in range(N):
    for j in range(N):
        if inside[i, j]:
            Gbc[j, K[i, j]] = rng.uniform(0.1, 1)
            Gac[i, K[i, j]] = rng.uniform(0.1, 1)
# full Laplacian on 15 wires (order a, b, c)
W = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
Va = rng.normal(size=N)
# drive a, hold c at virtual ground, let b FLOAT -> solve KCL on b
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic_circuit = -(L[c, a] @ Va + L[c, b] @ Vb)          # current flowing into the c virtual grounds
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating-b mode:  I_c = (G_ca + G_cb D_b^-1 G_ba) V_a   max err:",
      np.abs(Ic_circuit - Ic_formula).max())

# ---------- 3. multiplying node: current into c_k  =  w_ij * a_i * b_j ----------
x = rng.normal(size=N); y = rng.normal(size=N)
Ic = np.zeros(N)
for i in range(N):
    for j in range(N):
        if inside[i, j]:
            Ic[K[i, j]] += x[i] * y[j]               # all weights = 1
print("multiplying nodes, unit weights:")
print("   c-wire currents      :", np.round(Ic, 4))
print("   np.correlate(x,y)    :", np.round(np.correlate(x, y, "full")[N - 1 - 2:N - 1 + 3], 4))
print("   with b renumbered -> :", np.allclose(Ic, np.convolve(x, y[::-1], "full")[2:7]),
      "(== central 5 terms of polynomial product / convolution)")

# gate mode: c voltages set a shared kernel, a<-b becomes a Toeplitz (FIR filter) matrix
kern = rng.normal(size=N)
M = np.where(inside, kern[np.clip(K, 0, N - 1)], 0.0)
print("\ngate mode: matrix seen between b and a when c carries a kernel:\n", np.round(M, 2))
print("   Toeplitz (constant along diagonals):",
      all(np.allclose(np.diag(M, d), np.diag(M, d)[0]) for d in range(-2, 3)))

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.4))
cols = plt.cm.viridis(np.linspace(0.1, 0.95, N))
ext = 1.3
for i in range(N):   # a wires (-60deg)
    p0 = np.array(node_xy(i, 0)); d = np.array([-0.5, np.sqrt(3) / 2])
    ax[0].plot(*zip(p0 - ext * d, p0 + (N - 1 + ext) * d), color="#e0566b", lw=2, zorder=1)
    ax[0].text(*(p0 + (N - 1 + ext + .25) * d), f"a{i}", color="#e0566b", ha="center", fontsize=11)
for j in range(N):   # b wires
    y0 = j * np.sqrt(3) / 2
    ax[0].plot([-3.2, 5.2], [y0, y0], color="#d4a900", lw=2, zorder=1)
    ax[0].text(5.35, y0, f"b{j}", color="#b08d00", va="center", fontsize=11)
for k in range(N):   # c wires (+60deg)
    p0 = np.array([k - 2, 0.0]); d = np.array([0.5, np.sqrt(3) / 2])
    ax[0].plot(*zip(p0 - ext * d, p0 + (N - 1 + ext) * d), color=cols[k], lw=2.5, zorder=1)
    ax[0].text(*(p0 - (ext + .3) * d), f"c{k}", color=cols[k], ha="center", va="top", fontsize=11)
for i in range(N):
    for j in range(N):
        x0, y0 = node_xy(i, j)
        if inside[i, j]:
            ax[0].scatter(x0, y0, s=330, color=cols[K[i, j]], edgecolor="k", zorder=3)
            ax[0].text(x0, y0, f"{i}{j}", ha="center", va="center", color="w", fontsize=8, zorder=4, weight="bold")
        else:
            ax[0].scatter(x0, y0, s=330, color="white", edgecolor="gray", ls="--", zorder=3)
            ax[0].text(x0, y0, f"{i}{j}", ha="center", va="center", color="gray", fontsize=8, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: node R_ij coloured by the c wire through it")

for i in range(N):
    for j in range(N):
        fc = cols[K[i, j]] if inside[i, j] else "white"
        ax[1].add_patch(plt.Rectangle((j, N - 1 - i), 1, 1, fc=fc, ec="k"))
        ax[1].text(j + .5, N - 1 - i + .5, f"R{i}{j}\nc{K[i,j]}" if inside[i, j] else f"R{i}{j}\n(a,b only)",
                   ha="center", va="center", color="w" if inside[i, j] else "gray", fontsize=9)
ax[1].set_xlim(0, N); ax[1].set_ylim(0, N); ax[1].set_aspect("equal")
ax[1].set_xticks(np.arange(N) + .5); ax[1].set_xticklabels([f"b{j}" for j in range(N)])
ax[1].set_yticks(np.arange(N) + .5); ax[1].set_yticklabels([f"a{i}" for i in range(N)][::-1])
ax[1].set_title("Same thing as a matrix: each c wire is a diagonal (k = i - j + 2)")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=140)
print("\nsaved trigrid_structure.png")
