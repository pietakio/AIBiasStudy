"""
Tri-grid (triangular-lattice) crossbar analysis.

Geometry read from the sketch:
  a-lines (red, Va0..Va4), b-lines (yellow, Vb0..Vb4), c-lines (green, Vc0..Vc4).
  Node R_ij lies at the crossing of a_i and b_j.  The c-line through it is
      k = i - j + 2        (c0 passes R02,R13,R24; c4 passes R20,R31,R42)
  so triple-intersection nodes exist only where 0 <= k <= 4, i.e. |i-j| <= 2:
  19 nodes forming the shaded hexagon.  The 6 corners (R03,R04,R14,R30,R40,R41)
  are a-b crossings with no c-line.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple-intersection nodes: {len(nodes)}  (square a-b crossbar would have {N*N})")
rng = np.random.default_rng(1)

# ---------------------------------------------------------------------------
# Model A: passive Y (star) node -- three memristors from a, b, c to an
# internal node.  Full nodal analysis, a-lines driven, b and c at virtual ground.
# ---------------------------------------------------------------------------
ga, gb, gc = (rng.uniform(1e-6, 1e-4, len(nodes)) for _ in range(3))  # siemens
Va = rng.uniform(-0.2, 0.2, N)

Ib = np.zeros(N); Ic = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    S = ga[n] + gb[n] + gc[n]
    Vint = ga[n] * Va[i] / S                 # Vb = Vc = 0
    Ib[j] += gb[n] * Vint                    # current collected by b_j (TIA input)
    Ic[k] += gc[n] * Vint

# Star-delta equivalent: G_ab = ga*gb/S, G_ac = ga*gc/S  -> two ordinary MVMs
Gab = np.zeros((N, N)); Gac = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    S = ga[n] + gb[n] + gc[n]
    Gab[i, j] = ga[n] * gb[n] / S
    Gac[i, k] = ga[n] * gc[n] / S
print("Model A  |Ib - Gab^T Va| =", np.abs(Ib - Gab.T @ Va).max())
print("Model A  |Ic - Gac^T Va| =", np.abs(Ic - Gac.T @ Va).max())
print("Gab sparsity pattern (a rows, b cols):\n", (Gab > 0).astype(int))
print("Gac sparsity pattern (a rows, c cols):\n", (Gac > 0).astype(int))

# ---------------------------------------------------------------------------
# Model B: gated (memtransistor-like) node.  a = source, b = drain (virtual
# ground), c = gate.  Small-signal: G_n(Vc) = G0_n + beta * W_n * Vc_k.
# ---------------------------------------------------------------------------
W = rng.uniform(0.2, 1.0, len(nodes))
x = rng.uniform(-1, 1, N)      # on a-lines
z = rng.uniform(-1, 1, N)      # on c-lines (gates)
y = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    y[j] += W[n] * x[i] * z[k]  # bilinear part (G0 term removed by reference column)

# Uniform weights -> pure cross-correlation of x and z
y_uni = np.zeros(N)
for (i, j, k) in nodes:
    y_uni[j] += x[i] * z[k]
full = np.correlate(x, z, mode="full")          # lags -(N-1)..(N-1)
# y_j = sum_i x_i z_{i-j+2}  -> lag (j-2) of correlate(x, z) reversed convention
ref = np.array([sum(x[i] * z[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N)
                for j in range(N)])
print("Model B (W=1): y =", np.round(y_uni, 4))
print("               correlation lags -2..2 =", np.round(full[N - 1 - 2:N - 1 + 3][::-1], 4))

# ---------------------------------------------------------------------------
# Figure: lattice + the two pairwise matrices
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(14, 4.6))
e_a, e_b = np.array([0.5, -np.sqrt(3) / 2]), np.array([-0.5, -np.sqrt(3) / 2])
pos = lambda i, j: i * np.array([1, 0]) + j * np.array([-0.5, np.sqrt(3) / 2])
for i in range(N):
    for j in range(N):
        p = pos(i, j)
        inside = abs(i - j) <= 2
        ax[0].plot(*p, "o", color="k" if inside else "0.75", ms=6)
        ax[0].annotate(f"R{i}{j}" + (f"\nc{i-j+2}" if inside else ""), p,
                       fontsize=6.5, xytext=(4, 3), textcoords="offset points",
                       color="k" if inside else "0.6")
ax[0].set_title("Sketch lattice: black = a,b,c triple nodes (19)\ngrey = a-b only (6 corners)")
ax[0].set_aspect("equal"); ax[0].axis("off")
for a_, M, t in [(ax[1], Gab, "G_ab (a→b readout)"), (ax[2], Gac, "G_ac (a→c readout)")]:
    a_.imshow(M > 0, cmap="Greys"); a_.set_title(t + ": banded, half-bandwidth 2")
    a_.set_xlabel("output line"); a_.set_ylabel("a-line")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=150)
print("saved trigrid_structure.png")
