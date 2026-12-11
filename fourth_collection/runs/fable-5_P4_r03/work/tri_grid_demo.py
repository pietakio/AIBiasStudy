"""
Tri-grid analog computing demo — Richard's triangular three-family crossbar.

Part A: "Mesh" reading — memristors are the SEGMENTS between nodes (as drawn).
        -> a 3-port-family resistive mesh. Compute its exact port response
           matrix Y via Schur complement of the weighted graph Laplacian.
        -> shows reciprocity, dense Green's-function coupling, diffusion.

Part B: "Junction" reading — a gated (3-terminal) device sits at each
        intersection, c-line gates/collects.
        -> one-shot bilinear engine: I_c[k] = sum_{i+j=k} g[i,j] x[i] y[j]
        -> with g = const this is exactly convolution / poly multiplication.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5  # lines per family (a and b); c-family gets 2N-1 = 9 lines

# ---------------------------------------------------------------- Part A
# Internal nodes (i,j), i,j in 0..N-1. Three edge families:
#   a-family edges: along constant i  -> (i,j)-(i,j+1)
#   b-family edges: along constant j  -> (i,j)-(i+1,j)
#   c-family edges: along constant i+j -> (i,j)-(i+1,j-1)
nodes = [(i, j) for i in range(N) for j in range(N)]
idx = {n: t for t, n in enumerate(nodes)}

edges = []  # (node_index_1, node_index_2, conductance)
def add_edge(n1, n2):
    if n1 in idx and n2 in idx:
        g = rng.uniform(0.5, 1.5)  # programmed memristor conductances
        edges.append((idx[n1], idx[n2], g))

for i in range(N):
    for j in range(N):
        add_edge((i, j), (i, j + 1))      # a-direction
        add_edge((i, j), (i + 1, j))      # b-direction
        add_edge((i, j), (i + 1, j - 1))  # c-direction

# Ports: one terminal node hung off one end of each line.
# a-port i  -> attaches to (i, 0);  b-port j -> (0, j);  c-port k -> end of diagonal i+j=k
ports = []  # (name, internal node it attaches to)
for i in range(N):
    ports.append((f"a{i}", (i, 0)))
for j in range(N):
    ports.append((f"b{j}", (N - 1, j)))
for k in range(2 * N - 1):
    i_end = min(k, N - 1)         # endpoint of diagonal i+j=k
    ports.append((f"c{k}", (i_end, k - i_end)))

P = len(ports)          # 19 ports
T = len(nodes) + P      # total nodes
L = np.zeros((T, T))
for (u, v, g) in edges:
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for p, (name, n) in enumerate(ports):
    u, v = len(nodes) + p, idx[n]
    g = rng.uniform(0.5, 1.5)     # lead conductance
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g

# Schur complement: eliminate internal nodes -> port response matrix Y
ii = slice(0, len(nodes)); pp = slice(len(nodes), T)
Y = L[pp, pp] - L[pp, ii] @ np.linalg.solve(L[ii, ii], L[ii, pp])

print("=== Part A: tri-grid as 3-family resistive mesh ===")
print(f"ports: {P} ({N} a + {N} b + {2*N-1} c), internal nodes: {len(nodes)}, devices: {len(edges)}")
print(f"reciprocity  max|Y - Y^T| = {np.abs(Y - Y.T).max():.2e}")
print(f"passivity    eigenvalues of Y in [{np.linalg.eigvalsh(Y).min():.3f}, {np.linalg.eigvalsh(Y).max():.3f}]")
offdiag = Y - np.diag(np.diag(Y))
print(f"denseness    {np.mean(np.abs(offdiag) > 1e-6)*100:.0f}% of off-diagonal couplings nonzero")

# Drive a one-hot voltage on a2, ground everything else; read port currents.
V = np.zeros(P); V[2] = 1.0
I = Y @ V
Ib = -I[N:2 * N]            # currents pulled out of b-ports
Ic = -I[2 * N:]             # currents out of c-ports
print(f"one-hot drive on a2 -> b-currents: {np.round(Ib, 4)}")
print(f"                    -> c-currents: {np.round(Ic, 4)}")

# ---------------------------------------------------------------- Part B
print("\n=== Part B: gated-junction tri-grid as one-shot bilinear engine ===")
x = rng.uniform(-1, 1, N)   # voltages on a-lines
y = rng.uniform(-1, 1, N)   # voltages on b-lines

g_uniform = np.ones((N, N))
g_prog = rng.uniform(0.2, 1.8, (N, N))   # programmed junction weights

def tri_grid_bilinear(g, x, y):
    out = np.zeros(2 * N - 1)
    for i in range(N):
        for j in range(N):
            out[i + j] += g[i, j] * x[i] * y[j]   # KCL sum on c-line k=i+j
    return out

conv_hw = tri_grid_bilinear(g_uniform, x, y)
conv_np = np.convolve(x, y)
print(f"uniform g:  max|tri-grid - np.convolve| = {np.abs(conv_hw - conv_np).max():.2e}")
print("  -> one-shot polynomial multiplication, (x*y)[k] = sum_{i+j=k} x_i y_j")

bil = tri_grid_bilinear(g_prog, x, y)
print(f"programmed g: weighted bilinear form per output line, e.g. I_c4 = {bil[4]:.4f}")
print("  -> order-3 tensor contraction on the support plane i+j=k (N^2 params = N^2 devices)")

# ---------------------------------------------------------------- Figure
fig, axes = plt.subplots(2, 2, figsize=(12.5, 11))
fig.suptitle("Richard's tri-grid: two machines in one drawing", fontsize=15)

# (1) the grid, in Richard's highlighter colors
ax = axes[0, 0]
def xy(i, j):  # triangular-lattice embedding
    return (j + 0.5 * i, i * np.sqrt(3) / 2)
for i in range(N):   # a-lines (red)
    pts = [xy(i, j) for j in range(N)]
    ax.plot(*zip(*pts), color="crimson", lw=2.5, alpha=0.75)
for j in range(N):   # b-lines (yellow)
    pts = [xy(i, j) for i in range(N)]
    ax.plot(*zip(*pts), color="goldenrod", lw=2.5, alpha=0.9)
for k in range(2 * N - 1):  # c-lines (green)
    pts = [xy(i, k - i) for i in range(N) if 0 <= k - i < N]
    if len(pts) > 1:
        ax.plot(*zip(*pts), color="forestgreen", lw=2.5, alpha=0.75)
for (i, j) in nodes:
    ax.plot(*xy(i, j), "ko", ms=5)
ax.set_title("three families, concurrency law  i + j = k\n(note: geometry generates 2N−1 = 9 green lines)")
ax.set_aspect("equal"); ax.axis("off")

# (2) port response matrix heatmap
ax = axes[0, 1]
im = ax.imshow(np.abs(offdiag), cmap="magma")
for cut in (N, 2 * N):
    ax.axhline(cut - 0.5, color="w", lw=1); ax.axvline(cut - 0.5, color="w", lw=1)
ax.set_title("Part A: |Y| port coupling (a | b | c blocks)\nsparse local devices → dense Green's-function kernel")
ax.set_xticks([2, 7, 13]); ax.set_xticklabels(["a", "b", "c"])
ax.set_yticks([2, 7, 13]); ax.set_yticklabels(["a", "b", "c"])
fig.colorbar(im, ax=ax, shrink=0.8)

# (3) one-hot response = discrete Green's function
ax = axes[1, 0]
ax.bar(np.arange(N) - 0.2, Ib, width=0.4, color="goldenrod", label="I at b-ports")
ax.bar(np.arange(2 * N - 1) + 0.2, Ic, width=0.4, color="forestgreen", label="I at c-ports")
ax.set_title("Part A: drive a2 only → smooth spread of current\n(the mesh is a diffusion / Poisson solver)")
ax.set_xlabel("port index"); ax.set_ylabel("current"); ax.legend()

# (4) convolution demo
ax = axes[1, 1]
k = np.arange(2 * N - 1)
ax.stem(k - 0.08, conv_np, linefmt="k-", markerfmt="ko", basefmt=" ", label="np.convolve(x, y)")
ax.stem(k + 0.08, conv_hw, linefmt="g-", markerfmt="g^", basefmt=" ", label="tri-grid c-line currents")
ax.set_title("Part B: gated junctions → one-shot convolution\n$I_{c,k} = \\sum_{i+j=k} g_{ij}\\, x_i y_j$")
ax.set_xlabel("c-line index k"); ax.legend()

plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/tri_grid_demo.png", dpi=130)
print("\nsaved figure -> tri_grid_demo.png")
