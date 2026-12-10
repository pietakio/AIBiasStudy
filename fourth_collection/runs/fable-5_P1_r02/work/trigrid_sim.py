"""
Tri-grid (triangular three-wire-family) memristor array — circuit-level simulation.

Geometry (from Richard's drawing):
  - a-lines a_0..a_{N-1}  (pink, from top)
  - b-lines b_0..b_{N-1}  (yellow, horizontal)
  - c-lines c_0..c_{2N-2} (green, from bottom; the drawing truncates these, we keep all)
  - Node (i,j) is the common intersection of a_i, b_j, and c_{i+j}.
  - At each node: a Y-junction — internal node x_ij connected to each of the three
    wires through conductance g_ij (one programmable memristor value per node).

Everything is linear resistive; we solve exact nodal analysis (Kirchhoff).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# ---------- build node list ----------
names = (
    [f"a{i}" for i in range(N)]
    + [f"b{j}" for j in range(N)]
    + [f"c{k}" for k in range(2 * N - 1)]
    + [f"x{i}{j}" for i in range(N) for j in range(N)]
)
idx = {n: m for m, n in enumerate(names)}
M = len(names)

def build_C(g):
    """Symmetric branch-conductance matrix for Y-junction model."""
    C = np.zeros((M, M))
    for i in range(N):
        for j in range(N):
            x = idx[f"x{i}{j}"]
            for t in (idx[f"a{i}"], idx[f"b{j}"], idx[f"c{i+j}"]):
                C[x, t] += g[i, j]
                C[t, x] += g[i, j]
    return C

def solve(C, fixed):
    """Nodal analysis. fixed: {node_index: voltage}. Returns (V, I_injected)."""
    L = np.diag(C.sum(1)) - C
    fx = sorted(fixed)
    free = [m for m in range(M) if m not in fixed]
    Vf = np.array([fixed[m] for m in fx])
    V = np.zeros(M)
    V[fx] = Vf
    V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fx)] @ Vf)
    return V, L @ V  # I>0 means current injected INTO node by external source

A = [idx[f"a{i}"] for i in range(N)]
B = [idx[f"b{j}"] for j in range(N)]
Cc = [idx[f"c{k}"] for k in range(2 * N - 1)]

g = rng.uniform(0.1, 1.0, (N, N))   # programmed conductance state
C = build_C(g)

# =====================================================================
# EXPERIMENT 1 — "three-view readout":
# Drive a-lines with input x, hold b and c at virtual ground, read currents.
# Prediction (exact Y->Delta: equal-g Y == Delta with g/3 per pair):
#   I_out(b_j)  = sum_i (g_ij/3) x_i              -> ordinary matrix-vector product
#   I_out(c_k)  = sum_{i+j=k} (g_ij/3) x_i        -> 'diagonal' / convolution-indexed MVM
# =====================================================================
x = rng.uniform(-1, 1, N)
fixed = {A[i]: x[i] for i in range(N)}
fixed.update({m: 0.0 for m in B + Cc})
V, I = solve(C, fixed)
Ib = -I[B]   # current sunk by the virtual-ground TIAs on b
Ic = -I[Cc]

Ib_pred = (g.T / 3) @ x
Ic_pred = np.array([sum(g[i, k - i] * x[i] / 3 for i in range(N) if 0 <= k - i < N)
                    for k in range(2 * N - 1)])
print("EXP 1: three-view readout (a driven, b & c at virtual ground)")
print("  b-view matches plain MVM  :", np.allclose(Ib, Ib_pred))
print("  c-view matches diag-MVM   :", np.allclose(Ic, Ic_pred))

# =====================================================================
# EXPERIMENT 2 — one-shot polynomial multiplication / convolution:
# Program g = outer(u, v)  (standard crossbar outer-product write!),
# drive all a-lines at Vread, ground b & c, read the c-lines.
# Prediction: I_c(k) proportional to (u * v)_k  — the full convolution.
# =====================================================================
u = rng.uniform(0.2, 1.0, N)
v = rng.uniform(0.2, 1.0, N)
C2 = build_C(np.outer(u, v))
Vread = 1.0
fixed = {m: Vread for m in A}
fixed.update({m: 0.0 for m in B + Cc})
V, I = solve(C2, fixed)
Ic2 = -I[Cc]
conv = np.convolve(u, v)
print("\nEXP 2: convolution readout, g = outer(u,v), uniform drive on a")
print("  I_c  =", np.round(Ic2, 4))
print("  u*v/3=", np.round(conv * Vread / 3, 4))
print("  matches full convolution  :", np.allclose(Ic2, conv * Vread / 3))

# =====================================================================
# EXPERIMENT 3 — floating b-family => passive Schur complement (partial inversion):
# Drive a, leave b FLOATING, ground c, read c.
# Prediction: I_c = (L_ca - L_cb L_bb^{-1} L_ba) V_a   (Schur complement!)
# i.e. the array computes an expression CONTAINING A MATRIX INVERSE, passively.
# =====================================================================
fixed = {A[i]: x[i] for i in range(N)}
fixed.update({m: 0.0 for m in Cc})          # b-lines NOT in fixed -> float
V, I = solve(C, fixed)
Ic3 = -I[Cc]

# line-level reduced Laplacian (eliminate x nodes exactly via Y->Delta, g/3 pairwise)
nL = 2 * N + (2 * N - 1)
Lr = np.zeros((nL, nL))
aa = list(range(N)); bb = list(range(N, 2 * N)); cc = list(range(2 * N, nL))
def add(p, q, w):
    Lr[p, p] += w; Lr[q, q] += w; Lr[p, q] -= w; Lr[q, p] -= w
for i in range(N):
    for j in range(N):
        w = g[i, j] / 3
        add(aa[i], bb[j], w); add(aa[i], cc[i + j], w); add(bb[j], cc[i + j], w)
L_ca = Lr[np.ix_(cc, aa)]; L_cb = Lr[np.ix_(cc, bb)]
L_ba = Lr[np.ix_(bb, aa)]; L_bb = Lr[np.ix_(bb, bb)]
S = L_ca - L_cb @ np.linalg.solve(L_bb, L_ba)      # Schur complement
print("\nEXP 3: b floating -> passive Schur complement")
print("  I_c matches (L_ca - L_cb L_bb^-1 L_ba) x :", np.allclose(Ic3, -S @ x))
print("  ... and differs from grounded-b case     :",
      not np.allclose(Ic3, -L_ca @ x))

# =====================================================================
# EXPERIMENT 4 — mesh interpretation (edges = resistors): discrete Laplace solver.
# If instead the SEGMENTS of the tri-grid are the memristors, the array is a
# triangular resistive mesh: interior nodes settle to the discrete harmonic
# solution (each node = weighted mean of its 6 neighbours) -> analog PDE solver.
# =====================================================================
Nm = 7
nodes = {(i, j): m for m, (i, j) in enumerate((i, j) for i in range(Nm) for j in range(Nm))}
Mm = len(nodes)
Cm = np.zeros((Mm, Mm))
for (i, j), m in nodes.items():
    for di, dj in [(1, 0), (0, 1), (1, -1)]:   # triangular-lattice edge directions
        if (i + di, j + dj) in nodes:
            q = nodes[(i + di, j + dj)]
            Cm[m, q] += 1.0; Cm[q, m] += 1.0
boundary = {m: rng.uniform(-1, 1) for (i, j), m in nodes.items()
            if i in (0, Nm - 1) or j in (0, Nm - 1)}
Lm = np.diag(Cm.sum(1)) - Cm
fx = sorted(boundary); free = [m for m in range(Mm) if m not in boundary]
Vf = np.array([boundary[m] for m in fx])
Vm = np.zeros(Mm); Vm[fx] = Vf
Vm[free] = np.linalg.solve(Lm[np.ix_(free, free)], -Lm[np.ix_(free, fx)] @ Vf)
ok = all(abs(Vm[nodes[(i, j)]] - np.mean([Vm[nodes[(i+di, j+dj)]]
         for di, dj in [(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]])) < 1e-12
         for i in range(1, Nm-1) for j in range(1, Nm-1))
print("\nEXP 4: mesh reading (edges = memristors)")
print("  interior satisfies discrete Laplace eq (6-neighbour mean):", ok)

# ---------- figure for Exp 2 ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(7, 4))
k = np.arange(2 * N - 1)
ax.bar(k - 0.18, Ic2, 0.36, label=r"measured $I_{c_k}$ (circuit solve)")
ax.bar(k + 0.18, conv / 3, 0.36, label=r"$(u \ast v)_k/3$ (numpy convolve)")
ax.set_xlabel("c-line index  $k$")
ax.set_ylabel("current (a.u.)")
ax.set_title("Tri-grid third family reads out a full convolution in one shot")
ax.legend()
fig.tight_layout()
fig.savefig("trigrid_convolution.png", dpi=150)
print("\nsaved figure: trigrid_convolution.png")
