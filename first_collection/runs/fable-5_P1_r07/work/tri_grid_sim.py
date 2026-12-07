"""
Tri-grid (triangular) memristor array simulation.

Geometry: three families of lines at 60 degrees:
  a-lines: a_0..a_{N-1}
  c-lines: c_0..c_{N-1}
  b-lines: b_0..b_{2N-2}   (anti-diagonals; a_i, b_j, c_k concurrent iff j = i+k)

Each triple node n=(i,k) is a star junction: three memristors
g_a[n], g_b[n], g_c[n] connect lines a_i, b_{i+k}, c_k to a shared center node.

We solve the full Kirchhoff problem via the graph Laplacian and test:
  E1: fused dual MVM  I_b = M_ab V_a + M_cb V_c   (Millman/wye-delta prediction)
  E2: floating-b mode = Schur complement -> nonlocal effective operator
      (perturb ONE device, compare footprint of change: grounded vs floating b)
  E3: native convolution along anti-diagonals
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
Nb = 2 * N - 1

# ---------- node bookkeeping ----------
# vertices: 0..N^2-1 internal star centers, then a-lines, b-lines, c-lines
n_int = N * N
A0 = n_int
B0 = A0 + N
C0 = B0 + Nb
NV = C0 + N

def node(i, k):  # star center index
    return i * N + k

def build_L(ga, gb, gc):
    L = np.zeros((NV, NV))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for k in range(N):
            n = node(i, k)
            add(n, A0 + i, ga[i, k])
            add(n, B0 + i + k, gb[i, k])
            add(n, C0 + k, gc[i, k])
    return L

def solve(L, driven, Vd):
    """driven: list of vertex ids with fixed voltages Vd. Returns full v and
    measured current delivered INTO each driven terminal's external circuit
    is -(L v)[driven] for sinks; (L v)[d] = current injected by source at d."""
    free = np.setdiff1d(np.arange(NV), driven)
    v = np.zeros(NV)
    v[driven] = Vd
    rhs = -L[np.ix_(free, driven)] @ Vd
    v[free] = np.linalg.solve(L[np.ix_(free, free)], rhs)
    inj = (L @ v)  # injected current at each vertex (0 at free vertices)
    return v, inj

# ---------- device values ----------
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))
S = ga + gb + gc
L = build_L(ga, gb, gc)

a_ids = np.arange(A0, A0 + N)
b_ids = np.arange(B0, B0 + Nb)
c_ids = np.arange(C0, C0 + N)

# ========== E1: fused dual MVM, b grounded ==========
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, N)
driven = np.concatenate([a_ids, b_ids, c_ids])
Vd = np.concatenate([Va, np.zeros(Nb), Vc])
v, inj = solve(L, driven, Vd)
Ib_meas = -inj[b_ids]  # current collected by virtual-ground TIAs on b

# Millman / wye-delta prediction: M_ab[j,i] = ga*gb/S at node (i, j-i)
M_ab = np.zeros((Nb, N)); M_cb = np.zeros((Nb, N))
for i in range(N):
    for k in range(N):
        j = i + k
        M_ab[j, i] += ga[i, k] * gb[i, k] / S[i, k]
        M_cb[j, k] += gc[i, k] * gb[i, k] / S[i, k]
Ib_pred = M_ab @ Va + M_cb @ Vc
print("E1 fused dual-MVM  max |I_meas - I_pred| =",
      np.max(np.abs(Ib_meas - Ib_pred)))

# ========== E2: a->c operator, b grounded vs b floating ==========
def effective_M(L, b_float):
    """M[k,i]: current into c_k (virtual ground) per unit V on a_i."""
    M = np.zeros((N, N))
    for i in range(N):
        Va = np.zeros(N); Va[i] = 1.0
        if b_float:
            driven = np.concatenate([a_ids, c_ids])
            Vd = np.concatenate([Va, np.zeros(N)])
        else:
            driven = np.concatenate([a_ids, b_ids, c_ids])
            Vd = np.concatenate([Va, np.zeros(Nb), np.zeros(N)])
        _, inj = solve(L, driven, Vd)
        M[:, i] = -inj[c_ids]
    return M

M_gnd = effective_M(L, b_float=False)
M_flt = effective_M(L, b_float=True)

# closed-form check for grounded case: M[k,i] = ga*gc/S at node (i,k)
M_gnd_pred = (ga * gc / S).T
print("E2 grounded-b closed form   max err =", np.max(np.abs(M_gnd - M_gnd_pred)))

# Schur complement check for floating case: eliminate internal + b vertices
term = np.concatenate([a_ids, c_ids])
intb = np.setdiff1d(np.arange(NV), term)
Schur = L[np.ix_(term, term)] - L[np.ix_(term, intb)] @ np.linalg.solve(
    L[np.ix_(intb, intb)], L[np.ix_(intb, term)])
# I_c = -(Schur @ [Va;0])[c-part]  -> M_flt_pred[k,i] = -Schur[c_k, a_i]
M_flt_pred = -Schur[N:, :N]
print("E2 floating-b Schur check   max err =", np.max(np.abs(M_flt - M_flt_pred)))

# perturb ONE device (b-branch at node (2,2)) and compare footprint of change
gb2 = gb.copy(); gb2[2, 2] *= 2.0
L2 = build_L(ga, gb2, gc)
dM_gnd = np.abs(effective_M(L2, False) - M_gnd)
dM_flt = np.abs(effective_M(L2, True) - M_flt)
print("E2 perturbation: entries changed >1e-12  grounded:",
      int((dM_gnd > 1e-12).sum()), " floating:", int((dM_flt > 1e-12).sum()))

# ========== E3: native convolution (a disconnected, series gb-gc = w_i) ==========
w = np.array([0.5, 1.0, 0.3, 0.2, 0.4])          # kernel, one value per a-diagonal
ga3 = np.full((N, N), 1e-12)                     # a-lines effectively absent
gb3 = np.outer(2 * w, np.ones(N))                # series(2w,2w) = w
gc3 = np.outer(2 * w, np.ones(N))
L3 = build_L(ga3, gb3, gc3)
x = rng.uniform(0, 1, N)                         # input on c-lines
driven = np.concatenate([a_ids, b_ids, c_ids])
Vd = np.concatenate([np.zeros(N), np.zeros(Nb), x])
_, inj = solve(L3, driven, Vd)
Ib3 = -inj[b_ids]
conv = np.convolve(w, x)
print("E3 convolution  max |I_b - w*x| =", np.max(np.abs(Ib3 - conv)))

# ========== figure ==========
fig, axs = plt.subplots(2, 3, figsize=(13, 8))
for ax, M, t in [(axs[0, 0], M_gnd, "A→C operator, b grounded\n(local: $g_a g_c/S$ per node)"),
                 (axs[0, 1], M_flt, "A→C operator, b floating\n(Schur complement through b-layer)")]:
    im = ax.imshow(M, cmap="viridis"); plt.colorbar(im, ax=ax, fraction=0.046)
    ax.set_title(t, fontsize=10); ax.set_xlabel("a-line i"); ax.set_ylabel("c-line k")
im = ax = axs[0, 2]
im = ax.imshow(np.log10(dM_flt + 1e-18), cmap="magma")
plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title("log10|ΔM| after changing ONE device,\nb floating → change is nonlocal", fontsize=10)
ax.set_xlabel("a-line i"); ax.set_ylabel("c-line k")

ax = axs[1, 0]
im = ax.imshow(np.log10(dM_gnd + 1e-18), cmap="magma")
plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title("log10|ΔM| same perturbation,\nb grounded → change stays local", fontsize=10)
ax.set_xlabel("a-line i"); ax.set_ylabel("c-line k")

ax = axs[1, 1]
ax.plot(Ib_pred, "o-", label="predicted $M_{ab}V_a + M_{cb}V_c$")
ax.plot(Ib_meas, "x", ms=10, label="Kirchhoff solve")
ax.set_title("E1: fused dual MVM on b-lines", fontsize=10)
ax.set_xlabel("b-line j"); ax.set_ylabel("I (a.u.)"); ax.legend(fontsize=8)

ax = axs[1, 2]
idx = np.arange(Nb)
ax.bar(idx - 0.15, conv, 0.3, label="np.convolve(w, x)")
ax.bar(idx + 0.15, Ib3, 0.3, label="tri-grid $I_b$")
ax.set_title("E3: anti-diagonal wiring = convolution", fontsize=10)
ax.set_xlabel("b-line j"); ax.set_ylabel("I (a.u.)"); ax.legend(fontsize=8)

fig.suptitle("Triangular (3-layer) memristor grid: verified properties", fontsize=12)
fig.tight_layout()
fig.savefig("tri_grid_analysis.png", dpi=130)
print("saved tri_grid_analysis.png")
