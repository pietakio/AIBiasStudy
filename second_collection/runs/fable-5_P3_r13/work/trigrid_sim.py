"""
Tri-grid (three-wire-family) analog array — numerical exploration.

Geometry: three families of parallel lines at 60 degrees:
  a-lines (inputs,  index i = 0..N-1)   -- Rachel's pink Va
  b-lines (kernel,  index j = 0..M-1)   -- Rachel's yellow Vb
  c-lines (outputs, index k)            -- Rachel's green Vc
Concurrency: a_i, b_j, c_k meet at one point  <=>  i + j + k = S,
with S = N + M - 2, so k ranges over 0..N+M-2  (K = N+M-1 outputs).

Mode 1 (linear): memristor G between a_i and c_k at each lattice node,
programmed to h_j where j is the b-line through that node.
Prediction: I_c[k] = (x * h)[S - k]   (convolution, read in reverse order)

Mode 2 (network non-ideality): add parasitic couplings a-b and b-c at each
node, b-lines floating; solve full Kirchhoff system for b voltages.

Mode 3 (gated / three-terminal): node current into c = g * x_i * y_j
(e.g., transistor channel a->c gated by b). Prediction: I_c = g*(x conv y),
i.e. live polynomial multiplication of two SIGNALS, no programming.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# Setup
N, M = 8, 5                 # inputs, kernel taps
S = N + M - 2
K = N + M - 1               # number of c-lines (outputs)
x = rng.normal(size=N)              # input voltages on a-lines
h = np.array([0.5, 1.0, -0.7, 0.3, 0.9])  # kernel (conductances, arb. units)

# Lattice nodes: all (i, j) with i in [0,N), j in [0,M); k = S - i - j
nodes = [(i, j, S - i - j) for i in range(N) for j in range(M)]

# ----------------------------------------------------------------------
# Mode 1: ideal linear tri-grid (c-lines at virtual ground)
I_c = np.zeros(K)
for (i, j, k) in nodes:
    G = h[j]                        # program by b-line index -> Toeplitz!
    I_c[k] += G * x[i]              # device between a_i and c_k

ref = np.convolve(x, h)             # length N+M-1 = K
err1 = np.max(np.abs(I_c[::-1] - ref))
print(f"Mode 1  max |I_c(reversed) - convolve(x,h)| = {err1:.3e}")

# ----------------------------------------------------------------------
# Mode 2: full Kirchhoff solve with parasitic a-b and b-c couplings
# Unknowns: b-line voltages Vb (floating). a driven at x, c at 0 (virtual gnd).
def solve_network(G_ab, G_bc):
    A = np.zeros((M, M)); rhs = np.zeros(M)
    for (i, j, k) in nodes:
        A[j, j] += G_ab + G_bc      # KCL at b_j
        rhs[j]  += G_ab * x[i]
    Vb = np.linalg.solve(A, rhs) if (G_ab + G_bc) > 0 else np.zeros(M)
    I = np.zeros(K)
    for (i, j, k) in nodes:
        I[k] += h[j] * x[i] + G_bc * Vb[j]   # current into virtual-ground c_k
    return I, Vb

for gp in [0.0, 0.01, 0.05, 0.2]:
    I_p, Vb = solve_network(gp, gp)
    rel = np.linalg.norm(I_p[::-1] - ref) / np.linalg.norm(ref)
    print(f"Mode 2  parasitic G={gp:>4}:  relative output error = {rel:.3%}")

# ----------------------------------------------------------------------
# Mode 3: gated nodes -> bilinear convolution of two live signals
p = np.array([1.0, 2.0, 3.0])       # polynomial 1 + 2t + 3t^2
q = np.array([4.0, 5.0])            # polynomial 4 + 5t
S3 = len(p) + len(q) - 2
I3 = np.zeros(S3 + 1)
for i in range(len(p)):
    for j in range(len(q)):
        I3[S3 - i - j] += p[i] * q[j]       # transistor at node (i,j)
print(f"Mode 3  tri-grid product  (reversed): {I3[::-1]}")
print(f"Mode 3  np.convolve(p,q) [poly mult]: {np.convolve(p, q)}")

# ----------------------------------------------------------------------
# Figure
fig = plt.figure(figsize=(15, 4.6))

# Panel 1: the lattice, colored by kernel tap (b-line) -> Toeplitz stripes
ax = fig.add_subplot(1, 3, 1)
pos = {(i, j): (i + 0.5 * j, j * np.sqrt(3) / 2) for i in range(N) for j in range(M)}
for i in range(N):   # a-lines (pink)
    pts = np.array([pos[(i, j)] for j in range(M)])
    ax.plot(pts[:, 0], pts[:, 1], color="#ff6b8a", lw=1.4, zorder=1)
for j in range(M):   # b-lines (gold)
    pts = np.array([pos[(i, j)] for i in range(N)])
    ax.plot(pts[:, 0], pts[:, 1], color="#e6b800", lw=1.4, zorder=1)
for k in range(K):   # c-lines (green)
    pts = np.array([pos[(i, S - i - k)] for i in range(N) if 0 <= S - i - k < M])
    if len(pts) > 1:
        ax.plot(pts[:, 0], pts[:, 1], color="#4caf50", lw=1.4, zorder=1)
cols = plt.cm.viridis(np.linspace(0, 1, M))
for (i, j, k) in nodes:
    ax.scatter(*pos[(i, j)], s=55, color=cols[j], zorder=3, edgecolors="k", lw=0.4)
ax.set_title("Tri-grid: node color = kernel tap $h_j$\n(same color along each b-line)")
ax.set_aspect("equal"); ax.axis("off")

# Panel 2: output currents vs ideal convolution
ax = fig.add_subplot(1, 3, 2)
kk = np.arange(K)
ax.bar(kk - 0.18, ref, width=0.36, label="np.convolve(x, h)", color="#4caf50")
ax.bar(kk + 0.18, I_c[::-1], width=0.36, label="tri-grid $I_c$ (reversed)",
       color="#ff6b8a")
ax.set_title("Mode 1: outputs = convolution (exact)")
ax.set_xlabel("output index"); ax.legend(fontsize=8)

# Panel 3: degradation vs parasitic coupling
ax = fig.add_subplot(1, 3, 3)
gps = np.linspace(0, 0.3, 25)
errs = [np.linalg.norm(solve_network(g, g)[0][::-1] - ref) / np.linalg.norm(ref)
        for g in gps]
ax.plot(gps, 100 * np.array(errs), "o-", color="#7b5bd6")
ax.set_title("Mode 2: sneak-coupling via floating b-lines")
ax.set_xlabel("parasitic $G_{ab}=G_{bc}$ (units of mean $|h|$)")
ax.set_ylabel("relative output error (%)")
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=140)
print("saved trigrid_results.png")
