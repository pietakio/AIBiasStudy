"""
Tri-grid memristor array: three wire families a, b, c on a triangular lattice.

Idealized model of Rachel's drawing:
  - n lines per family (a_i, b_j, c_k), ideal wires.
  - Triple points exist where one line of each family is concurrent.
    On a triangular lattice this happens exactly when i + j + k = n - 1.
  - At each triple point, a "Y" of three memristors (ga, gb, gc) connects
    the three lines to a shared internal node.

We build full nodal analysis (so we can also study floating layers / sneak
effects), then test:
  1. Fused MVM:  ground layer B, drive A and C  ->  I_b = M_ba v_a + M_bc v_c
     with M given by the Y-Delta (star-triangle) formulas.
  2. Programmability: given arbitrary positive target weight matrices
     (p,q,r) per node, invert the Y-Delta map to find (ga,gb,gc). Verify.
  3. Weight entanglement: perturb ONE memristor -> all three transfer
     matrices move (shared-device coupling).
  4. Sneak/crosstalk: leave layer C floating while computing A->B. Error?
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5
N = n - 1

# ---------- topology ----------
nodes = [(i, j, k) for i in range(n) for j in range(n) for k in range(n)
         if i + j + k == N]
M = len(nodes)                       # internal (triple-point) nodes
print(f"n = {n} lines/family, triple points: {M}")

# global node indexing: a-lines [0..n), b-lines [n..2n), c-lines [2n..3n),
# internal nodes [3n..3n+M)
A0, B0, C0, T0 = 0, n, 2 * n, 3 * n
NT = 3 * n + M

def build_laplacian(ga, gb, gc):
    """ga, gb, gc: arrays of length M (one Y per triple point)."""
    L = np.zeros((NT, NT))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for m, (i, j, k) in enumerate(nodes):
        t = T0 + m
        add(A0 + i, t, ga[m])
        add(B0 + j, t, gb[m])
        add(C0 + k, t, gc[m])
    return L

def solve(L, fixed):
    """fixed: dict node->voltage. Returns (V, I) with I = net injected current."""
    fix_idx = np.array(sorted(fixed))
    free_idx = np.array([p for p in range(NT) if p not in fixed])
    Vf = np.array([fixed[p] for p in fix_idx])
    Lff = L[np.ix_(free_idx, free_idx)]
    Lfc = L[np.ix_(free_idx, fix_idx)]
    Vfree = np.linalg.solve(Lff, -Lfc @ Vf)
    V = np.zeros(NT)
    V[fix_idx] = Vf
    V[free_idx] = Vfree
    return V, L @ V

def ydelta(ga, gb, gc):
    """Y -> Delta: effective pairwise conductances at one node."""
    s = ga + gb + gc
    return ga * gb / s, gb * gc / s, gc * ga / s   # g_ab, g_bc, g_ca

def transfer_matrices(ga, gb, gc):
    """Effective M_ba (b x a) and M_bc (b x c) when B is virtually grounded."""
    Mba = np.zeros((n, n)); Mbc = np.zeros((n, n))
    Mab_support = np.zeros((n, n)); Mcb = np.zeros((n, n))
    for m, (i, j, k) in enumerate(nodes):
        gab, gbc, gca = ydelta(ga[m], gb[m], gc[m])
        Mba[j, i] += gab
        Mbc[j, k] += gbc
    return Mba, Mbc

# ---------- random conductances (in mS-ish units) ----------
ga = rng.uniform(0.1, 1.0, M)
gb = rng.uniform(0.1, 1.0, M)
gc = rng.uniform(0.1, 1.0, M)
L = build_laplacian(ga, gb, gc)

# ===== Test 1: fused MVM, I_b = M_ba v_a + M_bc v_c =====
va = rng.uniform(-1, 1, n)
vc = rng.uniform(-1, 1, n)
fixed = {A0 + i: va[i] for i in range(n)}
fixed |= {C0 + k: vc[k] for k in range(n)}
fixed |= {B0 + j: 0.0 for j in range(n)}        # virtual ground (TIA readout)
V, I = solve(L, fixed)
Ib = -I[B0:B0 + n]                               # current into each b-line TIA
Mba, Mbc = transfer_matrices(ga, gb, gc)
Ib_pred = Mba @ va + Mbc @ vc
print("\n[1] Fused MVM  I_b = M_ba v_a + M_bc v_c")
print("    simulated:", np.round(Ib, 5))
print("    predicted:", np.round(Ib_pred, 5))
print("    max |err| =", np.abs(Ib - Ib_pred).max())

# superposition check (linearity): I(va,vc) == I(va,0) + I(0,vc)
f1 = dict(fixed); [f1.update({C0 + k: 0.0}) for k in range(n)]
f2 = dict(fixed); [f2.update({A0 + i: 0.0}) for i in range(n)]
_, Ia_only = solve(L, f1); _, Ic_only = solve(L, f2)
sup_err = np.abs(Ib + (Ia_only + Ic_only)[B0:B0 + n]).max()
print("    superposition check, max |err| =", sup_err)

# ===== Test 2: program three arbitrary positive target matrices =====
# targets per node: p = g_ab, q = g_bc, r = g_ca
p = rng.uniform(0.05, 0.5, M)
q = rng.uniform(0.05, 0.5, M)
r = rng.uniform(0.05, 0.5, M)
# inverse Y-Delta:  sqrt(s) = sqrt(pr/q) + sqrt(pq/r) + sqrt(qr/p); then
# ga = sqrt(pr s / q), gb = sqrt(pq s / r), gc = sqrt(qr s / p)
ssqrt = np.sqrt(p * r / q) + np.sqrt(p * q / r) + np.sqrt(q * r / p)
s = ssqrt ** 2
ga2 = np.sqrt(p * r * s / q)
gb2 = np.sqrt(p * q * s / r)
gc2 = np.sqrt(q * r * s / p)
gab, gbc, gca = ydelta(ga2, gb2, gc2)
err2 = max(np.abs(gab - p).max(), np.abs(gbc - q).max(), np.abs(gca - r).max())
print("\n[2] Inverse programming of (g_ab, g_bc, g_ca) targets per node")
print("    max |achieved - target| =", err2)

# ===== Test 3: weight entanglement =====
ga3 = ga.copy(); ga3[7] *= 1.5          # bump ONE memristor by 50%
gab0, gbc0, gca0 = ydelta(ga[7], gb[7], gc[7])
gab1, gbc1, gca1 = ydelta(ga3[7], gb[7], gc[7])
print("\n[3] Perturb one device (ga at node", nodes[7], ") by +50%:")
print(f"    g_ab: {gab0:.4f} -> {gab1:.4f}  ({100*(gab1/gab0-1):+.1f}%)")
print(f"    g_bc: {gbc0:.4f} -> {gbc1:.4f}  ({100*(gbc1/gbc0-1):+.1f}%)")
print(f"    g_ca: {gca0:.4f} -> {gca1:.4f}  ({100*(gca1/gca0-1):+.1f}%)")

# ===== Test 4: floating third layer -> crosstalk =====
fixed4 = {A0 + i: va[i] for i in range(n)}
fixed4 |= {B0 + j: 0.0 for j in range(n)}        # C lines left floating!
V4, I4 = solve(L, fixed4)
Ib_float = -I4[B0:B0 + n]
Ib_clean = Mba @ va                               # what we wanted (A->B MVM)
rel = np.abs(Ib_float - Ib_clean).max() / np.abs(Ib_clean).max()
print("\n[4] A->B MVM with layer C floating (sneak via C wires):")
print("    wanted   :", np.round(Ib_clean, 5))
print("    measured :", np.round(Ib_float, 5))
print(f"    relative error: {100*rel:.1f} %  <-- third layer MUST be clamped")

# ===== Figure: geometry + the three transfer-matrix supports =====
fig = plt.figure(figsize=(13, 4.2))

# panel 1: geometry
ax = fig.add_subplot(1, 4, 1)
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
pts = {(i, j): i * e1 + j * e2 for i in range(n) for j in range(n)
       if i + j <= N}
cols = {"a": "#d62728", "b": "#bfa700", "c": "#2ca02c"}
for i in range(n):   # a-lines: i = const, direction e2
    seg = [pts[(i, j)] for j in range(n - i)]
    ax.plot(*zip(*seg), color=cols["a"], lw=2, alpha=0.8)
for j in range(n):   # b-lines: j = const, direction e1
    seg = [pts[(i, j)] for i in range(n - j)]
    ax.plot(*zip(*seg), color=cols["b"], lw=2, alpha=0.8)
for k in range(n):   # c-lines: i+j = N-k
    seg = [pts[(i, N - k - i)] for i in range(N - k + 1)]
    ax.plot(*zip(*seg), color=cols["c"], lw=2, alpha=0.8)
for ptxy in pts.values():
    ax.plot(*ptxy, "ko", ms=5)
ax.set_title("tri-grid: triple points at\n$i+j+k = n-1$ (Y of 3 memristors each)")
ax.axis("equal"); ax.axis("off")

for ax_i, (mat, name) in enumerate(
        [(Mba, r"$M_{b\leftarrow a}$"), (Mbc, r"$M_{b\leftarrow c}$")], start=2):
    ax = fig.add_subplot(1, 4, ax_i)
    im = ax.imshow(mat, cmap="viridis", origin="lower")
    ax.set_title(name + "  (triangular support)")
    ax.set_xlabel("input line"); ax.set_ylabel("output line")
    plt.colorbar(im, ax=ax, fraction=0.046)

ax = fig.add_subplot(1, 4, 4)
ax.bar(np.arange(n) - 0.15, Ib_clean, 0.3, label="wanted $M_{ba}v_a$")
ax.bar(np.arange(n) + 0.15, Ib_float, 0.3, label="C floating")
ax.set_title("sneak through floating\n3rd layer corrupts MVM")
ax.set_xlabel("b line"); ax.set_ylabel("$I_b$"); ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("trigrid_analysis.png", dpi=140)
print("\nsaved trigrid_analysis.png")
