"""
Tri-grid (triangular three-family) memristor network — numerical verification.

Three wire families a, b, c. Junctions where all three lines meet (i+j+k = const
in the simplex version; k = i+j in the rhombic version like Rachel's drawing).
Each junction = Y-star of three conductances (ga, gb, gc) to the three wires.

Scenarios:
  A) a,b driven; c at virtual ground  -> I_c = G_ca @ Va + G_cb @ Vb  (fused 2-operand MVM)
  B) a driven; b read; c FLOATING     -> I_b = (Schur complement) @ Va  (contains a matrix inverse!)
  C) rhombic grid, conductances uniform along each b-line -> I_c = convolution(h, Va)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ---------- generic network machinery ----------
def build_laplacian(n_nodes, edges):
    """edges: list of (n1, n2, g)."""
    L = np.zeros((n_nodes, n_nodes))
    for n1, n2, g in edges:
        L[n1, n1] += g; L[n2, n2] += g
        L[n1, n2] -= g; L[n2, n1] -= g
    return L

def solve_network(L, fixed_idx, fixed_V, free_idx):
    """Fixed nodes at given voltages, free nodes float (zero injected current).
    Returns full voltage vector and injected current I = L @ V."""
    Lff = L[np.ix_(free_idx, free_idx)]
    Lfx = L[np.ix_(free_idx, fixed_idx)]
    Vf = np.linalg.solve(Lff, -Lfx @ fixed_V)
    V = np.zeros(L.shape[0])
    V[fixed_idx] = fixed_V
    V[free_idx] = Vf
    return V, L @ V   # (L@V)_n = current injected INTO network at node n

# ---------- build a tri-grid ----------
def tri_grid(junctions, Na, Nb, Nc, gdict):
    """junctions: list of (i,j,k). gdict[(i,j,k)] = (ga, gb, gc).
    Node layout: a wires [0..Na), b wires [Na..Na+Nb), c wires [..+Nc), then junction nodes."""
    nw = Na + Nb + Nc
    edges = []
    for m, (i, j, k) in enumerate(junctions):
        ga, gb, gc = gdict[(i, j, k)]
        jn = nw + m
        edges += [(i, jn, ga), (Na + j, jn, gb), (Na + Nb + k, jn, gc)]
    return build_laplacian(nw + len(junctions), edges), nw

# =========================================================
# Scenario A: simplex tri-grid, fused two-operand MVM
# =========================================================
N = 5
junctions = [(i, j, N-1-i-j) for i in range(N) for j in range(N) if i + j <= N-1]
gdict = {jk: rng.uniform(0.1, 1.0, 3) for jk in junctions}
L, nw = tri_grid(junctions, N, N, N, gdict)
n_total = L.shape[0]

Va = rng.uniform(-1, 1, N)
Vb = rng.uniform(-1, 1, N)
fixed_idx = np.arange(3*N)                      # all wires fixed
free_idx  = np.arange(3*N, n_total)             # junction nodes float
fixed_V = np.concatenate([Va, Vb, np.zeros(N)]) # c at virtual ground

V, I = solve_network(L, fixed_idx, fixed_V, free_idx)
I_c_measured = -I[2*N:3*N]                      # current flowing into the c sense amps

# Prediction from Y->Delta: G_xy = gx*gy / (ga+gb+gc) at each junction
G_ca = np.zeros((N, N)); G_cb = np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in gdict.items():
    s = ga + gb + gc
    G_ca[k, i] += ga * gc / s
    G_cb[k, j] += gb * gc / s
I_c_pred = G_ca @ Va + G_cb @ Vb
errA = np.max(np.abs(I_c_measured - I_c_pred))
print("Scenario A (fused MVM  I_c = G_ca Va + G_cb Vb):")
print("  measured :", np.round(I_c_measured, 5))
print("  predicted:", np.round(I_c_pred, 5))
print("  max error:", errA, "\n")

# =========================================================
# Scenario B: float the c family -> Schur complement (matrix inverse inside!)
# =========================================================
# a driven, b at virtual ground (read), c wires FLOATING (no external contact)
fixed_idx_B = np.arange(2*N)                    # a and b wires only
free_idx_B  = np.arange(2*N, n_total)           # c wires + junctions float
fixed_V_B = np.concatenate([Va, np.zeros(N)])
V_B, I_B = solve_network(L, fixed_idx_B, fixed_V_B, free_idx_B)
I_b_float = -I_B[N:2*N]

# For contrast: same read but with c grounded
fixed_V_G = np.concatenate([Va, np.zeros(N), np.zeros(N)])
V_G, I_G = solve_network(L, fixed_idx, fixed_V_G, free_idx)
I_b_grounded = -I_G[N:2*N]

# Prediction: build the wire-level tripartite Laplacian from Delta conductances,
# then Schur-eliminate the c block:  M = L_ba - L_bc L_cc^{-1} L_ca
edges3 = []
for (i, j, k), (ga, gb, gc) in gdict.items():
    s = ga + gb + gc
    edges3 += [(i, N+j, ga*gb/s), (N+j, 2*N+k, gb*gc/s), (i, 2*N+k, ga*gc/s)]
L3 = build_laplacian(3*N, edges3)
A = slice(0, N); B = slice(N, 2*N); C = slice(2*N, 3*N)
M_schur = L3[B, A] - L3[B, C] @ np.linalg.solve(L3[C, C], L3[C, A])
I_b_pred = -(M_schur @ Va)
errB = np.max(np.abs(I_b_float - I_b_pred))
print("Scenario B (floating c -> Schur complement / marginalization):")
print("  I_b floating c :", np.round(I_b_float, 5))
print("  Schur predicted:", np.round(I_b_pred, 5))
print("  I_b grounded c :", np.round(I_b_grounded, 5), "   <- different operator!")
print("  max error vs Schur:", errB)
print("  || floating - grounded || =", np.linalg.norm(I_b_float - I_b_grounded), "\n")

# =========================================================
# Scenario C: rhombic grid (like the drawing), convolution via weight sharing
# =========================================================
Nr = 5
Nc_lines = 2*Nr - 1                             # c-line k = i+j needs 2N-1 lines
junctions_r = [(i, j, i+j) for i in range(Nr) for j in range(Nr)]
h = np.array([0.15, 0.45, 0.9, 0.45, 0.15])     # kernel, one value PER b-LINE
gdict_r = {(i, j, k): (h[j], h[j], h[j]) for (i, j, k) in junctions_r}
Lr, nwr = tri_grid(junctions_r, Nr, Nr, Nc_lines, gdict_r)

x = rng.uniform(0, 1, Nr)                       # input signal on a
fixed_idx_r = np.arange(nwr)
free_idx_r = np.arange(nwr, Lr.shape[0])
fixed_V_r = np.concatenate([x, np.zeros(Nr), np.zeros(Nc_lines)])  # b,c grounded
V_r, I_r = solve_network(Lr, fixed_idx_r, fixed_V_r, free_idx_r)
I_c_conv = -I_r[2*Nr:2*Nr+Nc_lines]

conv_pred = np.convolve(x, h) / 3.0             # equal Y legs -> coupling h_j/3
errC = np.max(np.abs(I_c_conv - conv_pred))
print("Scenario C (rhombic grid, conductance uniform along each b-line):")
print("  measured I_c    :", np.round(I_c_conv, 5))
print("  np.convolve(x,h)/3:", np.round(conv_pred, 5))
print("  max error:", errC, "\n")

# =========================================================
# Figure
# =========================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# --- geometry sketch (rhombic, homage to the drawing) ---
ax = axes[0, 0]
u = np.array([1.0, 0.0]); v = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
P = lambda i, j: i*u + j*v
for i in range(Nr):   # a-lines (pink)
    p0, p1 = P(i, -0.7), P(i, Nr-0.3)
    ax.plot(*zip(p0, p1), color="crimson", lw=4, alpha=0.45)
for j in range(Nr):   # b-lines (yellow)
    p0, p1 = P(-0.7, j), P(Nr-0.3, j)
    ax.plot(*zip(p0, p1), color="gold", lw=4, alpha=0.55)
for k in range(Nc_lines):  # c-lines (green), direction u - v through i+j=k
    pts = [P(i, k-i) for i in range(Nr) if 0 <= k-i < Nr]
    lo, hi = np.array(pts[0]) - 0.6*(u-v), np.array(pts[-1]) + 0.6*(u-v)
    ax.plot(*zip(lo, hi), color="forestgreen", lw=4, alpha=0.45)
for (i, j, k) in junctions_r:
    ax.plot(*P(i, j), "ko", ms=5)
ax.set_title("Tri-grid: a (pink), b (yellow), c (green)\n$c$-line index $k=i+j$ ties anti-diagonals together")
ax.set_aspect("equal"); ax.axis("off")

# --- scenario A ---
ax = axes[0, 1]
idx = np.arange(N)
ax.bar(idx-0.18, I_c_pred, 0.36, label=r"$G_{ca}V_a + G_{cb}V_b$ (ideal)", color="steelblue")
ax.bar(idx+0.18, I_c_measured, 0.36, label="tri-grid circuit", color="orange")
ax.set_title(f"A: fused two-operand MVM on $c$\nmax err = {errA:.1e}")
ax.set_xlabel("c line"); ax.set_ylabel("current"); ax.legend(fontsize=8)

# --- scenario B ---
ax = axes[1, 0]
ax.bar(idx-0.18, I_b_float, 0.36, label="c floating (measured)", color="orange")
ax.plot(idx-0.18, I_b_pred, "kv", label="Schur complement (ideal)")
ax.bar(idx+0.18, I_b_grounded, 0.36, label="c grounded (contrast)", color="gray", alpha=0.6)
ax.set_title(f"B: floating family $\\Rightarrow$ $(L_{{ba}}-L_{{bc}}L_{{cc}}^{{-1}}L_{{ca}})V_a$\nmax err = {errB:.1e}")
ax.set_xlabel("b line"); ax.set_ylabel("current"); ax.legend(fontsize=8)

# --- scenario C ---
ax = axes[1, 1]
kk = np.arange(Nc_lines)
ax.bar(kk-0.18, conv_pred, 0.36, label="np.convolve(x,h)/3", color="steelblue")
ax.bar(kk+0.18, I_c_conv, 0.36, label="tri-grid circuit", color="orange")
ax.set_title(f"C: convolution via b-line weight sharing\nmax err = {errC:.1e}")
ax.set_xlabel("c line (= lag $i+j$)"); ax.set_ylabel("current"); ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("tri_grid_results.png", dpi=130)
print("Saved figure to tri_grid_results.png")
