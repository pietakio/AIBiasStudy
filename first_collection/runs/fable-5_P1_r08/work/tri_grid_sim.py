"""
Tri-grid (triangular) resistive network simulation.

Geometry: three families of 5 lines each (a: one diagonal, b: horizontal,
c: other diagonal). A junction (i, j) couples a_i and b_j; where a c-line
passes through it (i + j = s for c-line s), the junction is a 3-way node.

Junction model: a "star" — each line connects through its own conductance
(g_a, g_b, g_c) to a tiny shared center node. This is the simplest physical
model of three wires meeting at one point through programmable devices.

Key geometric fact: a_i, b_j, c_k meet at one point only if i + j = s(k).
So the c-line with index s collects contributions from the anti-diagonal
{(i, j) : i + j = s}. We take s in {2,3,4,5,6} -> 5 c-lines, matching the
shaded central band of the drawing.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
S_LINES = [2, 3, 4, 5, 6]          # c-line diagonals (i+j = s)
S_IDX = {s: k for k, s in enumerate(S_LINES)}

def solve_network(Va, Vb, ga, gb, gc, float_b=False):
    """Nodal analysis. a-lines driven at Va. c-lines at virtual ground (0 V),
    we return the current flowing into each c-line. b-lines either driven
    at Vb (grounded if Vb=0) or left floating.
    Unknowns: 25 junction-center voltages (+5 b-line voltages if floating)."""
    nb = N if float_b else 0
    G = np.zeros((N*N + nb, N*N + nb))
    I = np.zeros(N*N + nb)
    for i in range(N):
        for j in range(N):
            n = i*N + j
            triple = (i + j) in S_IDX
            diag = ga[i, j] + gb[i, j] + (gc[i, j] if triple else 0.0)
            G[n, n] += diag
            I[n] += ga[i, j] * Va[i]          # a-line driven
            if float_b:
                bn = N*N + j
                G[n, bn] -= gb[i, j]
                G[bn, n] -= gb[i, j]
                G[bn, bn] += gb[i, j]
            else:
                I[n] += gb[i, j] * Vb[j]      # b-line driven
            # c-line at 0 V: only contributes to the diagonal (already added)
    V = np.linalg.solve(G, I)
    Ic = np.zeros(len(S_LINES))
    for i in range(N):
        for j in range(N):
            s = i + j
            if s in S_IDX:
                Ic[S_IDX[s]] += gc[i, j] * V[i*N + j]
    return Ic

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- Demo 1:
# Program the junctions so the tri-grid computes a CONVOLUTION x * h.
# Star->delta: effective a->c weight at node (i,j) is W = ga*gc/(ga+gb+gc).
# Want W_ij = h_j (depend only on b-index). Solve for gc given ga=gb=1:
#   gc = W (ga+gb) / (ga - W)
h = np.array([0.10, 0.30, 0.45, 0.20, 0.05])
ga = np.ones((N, N)); gb = np.ones((N, N)); gc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        W = h[j]
        gc[i, j] = W * (ga[i,j] + gb[i,j]) / (ga[i,j] - W)

x = rng.uniform(-1, 1, N)
Ic = solve_network(Va=x, Vb=np.zeros(N), ga=ga, gb=gb, gc=gc)
full_conv = np.convolve(x, h)                 # length 9, indices s=0..8
expected = full_conv[S_LINES]                 # the band our 5 c-lines cover
print("Demo 1: convolution via geometry")
print("  network c-line currents :", np.round(Ic, 6))
print("  np.convolve(x,h)[2:7]   :", np.round(expected, 6))
print("  max |error|             :", np.max(np.abs(C := Ic - expected)))

# ---------------------------------------------------------------- Demo 2:
# Gating / three-factor junction: the b-device at node (2,2) shunts the
# a->c transmission divisively:  W_eff = ga*gc / (ga + gb + gc).
print("\nDemo 2: b-device as a gate at node (2,2)  [a_2 -> c-line s=4]")
ga2 = np.ones((N, N)); gc2 = np.ones((N, N))
for gb_val in [0.01, 0.1, 1.0, 10.0, 100.0]:
    gb2 = np.ones((N, N)); gb2[2, 2] = gb_val
    e2 = np.zeros(N); e2[2] = 1.0
    Ic2 = solve_network(Va=e2, Vb=np.zeros(N), ga=ga2, gb=gb2, gc=gc2)
    pred = ga2[2,2]*gc2[2,2] / (ga2[2,2] + gb_val + gc2[2,2])
    print(f"  gb={gb_val:7.2f}  network W_eff={Ic2[S_IDX[4]]:.4f}  "
          f"star-mesh formula={pred:.4f}")

# ---------------------------------------------------------------- Demo 3:
# Effective A->C matrix: B grounded (local, banded) vs B floating (Schur
# complement -> dense coupling through the floating middle family).
ga3 = rng.uniform(0.5, 1.5, (N, N))
gb3 = rng.uniform(0.5, 1.5, (N, N))
gc3 = rng.uniform(0.5, 1.5, (N, N))
M_gnd = np.zeros((len(S_LINES), N))
M_flt = np.zeros((len(S_LINES), N))
for i in range(N):
    e = np.zeros(N); e[i] = 1.0
    M_gnd[:, i] = solve_network(e, np.zeros(N), ga3, gb3, gc3, float_b=False)
    M_flt[:, i] = solve_network(e, np.zeros(N), ga3, gb3, gc3, float_b=True)
print("\nDemo 3: effective A->C matrix")
print("  B grounded: zeros where no shared junction exists -> banded")
print(np.round(M_gnd, 3))
print("  B floating: coupling spreads through the b-layer -> dense")
print(np.round(M_flt, 3))

# ---------------------------------------------------------------- Figure
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
im0 = axes[0].imshow(M_gnd, cmap="viridis")
axes[0].set_title("A→C transfer, B grounded\n(support = anti-diagonals $i+j=s$)")
axes[0].set_xlabel("a-line $i$"); axes[0].set_ylabel("c-line $s$")
axes[0].set_yticks(range(5), S_LINES)
plt.colorbar(im0, ax=axes[0], fraction=0.046)

axes[1].stem(S_LINES, expected, linefmt="C0-", markerfmt="C0o",
             label="np.convolve(x,h)", basefmt=" ")
axes[1].plot(S_LINES, Ic, "C3x", ms=12, mew=2, label="tri-grid currents")
axes[1].set_title("Convolution computed by the grid")
axes[1].set_xlabel("c-line $s$"); axes[1].set_ylabel("$I_{c}$")
axes[1].legend()

im2 = axes[2].imshow(M_flt, cmap="viridis")
axes[2].set_title("A→C transfer, B floating\n(Schur complement — dense)")
axes[2].set_xlabel("a-line $i$"); axes[2].set_ylabel("c-line $s$")
axes[2].set_yticks(range(5), S_LINES)
plt.colorbar(im2, ax=axes[2], fraction=0.046)

fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=130)
print("\nSaved figure: tri_grid_demo.png")
