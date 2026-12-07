"""
Tri-grid analog computing: three wire families (a, b, c) on a triangular lattice.
Node (i,j) is a 3-way star junction connecting line a_i, line b_j, line c_{i+j}
through conductances Ga[i,j], Gb[i,j], Gc[i,j].

We solve the exact Kirchhoff equations and test three operating modes:
  Mode 1: drive a-lines, ground b-lines (read currents), drive/ground c-lines
          -> check closed-form "divisive gating" formula
  Mode 2: let c-lines FLOAT -> network solves a linear system by itself;
          c-lines mediate lateral coupling along diagonals
  Mode 3: sweep Gc at one node -> third layer multiplicatively gates the a->b weight
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5                      # 5 lines per family, like the drawing
K = 2 * N - 1              # number of c-lines needed to cover all nodes

# Random programmed conductances (in mS), like memristors set to analog states
Ga = rng.uniform(0.1, 1.0, (N, N))
Gb = rng.uniform(0.1, 1.0, (N, N))
Gc = rng.uniform(0.1, 1.0, (N, N))

def solve_circuit(Va, Vb, Vc=None, float_c=False):
    """Exact nodal analysis. Unknowns: node voltages u[i,j] (+ Vc if floating).
    Returns currents flowing INTO each b-line (the readout) and c-line voltages."""
    nU = N * N
    if float_c:
        nX = nU + K
        A = np.zeros((nX, nX)); rhs = np.zeros(nX)
    else:
        A = np.zeros((nU, nU)); rhs = np.zeros(nU)
    idx = lambda i, j: i * N + j
    for i in range(N):
        for j in range(N):
            k = i + j
            n = idx(i, j)
            A[n, n] = Ga[i, j] + Gb[i, j] + Gc[i, j]
            rhs[n] = Ga[i, j] * Va[i] + Gb[i, j] * Vb[j]
            if float_c:
                A[n, nU + k] -= Gc[i, j]
            else:
                rhs[n] += Gc[i, j] * Vc[k]
    if float_c:
        for k in range(K):
            row = nU + k
            for i in range(N):
                j = k - i
                if 0 <= j < N:
                    A[row, idx(i, j)] += Gc[i, j]
                    A[row, nU + k] -= Gc[i, j]
    x = np.linalg.solve(A, rhs)
    u = x[:nU].reshape(N, N)
    vc = x[nU:] if float_c else Vc
    Ib = np.array([np.sum(Gb[:, j] * (u[:, j] - Vb[j])) for j in range(N)])
    return Ib, u, vc

# ---------------- Mode 1: everything driven, b grounded ----------------
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, K)
Vb = np.zeros(N)
Ib, u, _ = solve_circuit(Va, Vb, Vc)

# Closed form: u_ij = (Ga*Va_i + Gc*Vc_{i+j}) / (Ga+Gb+Gc);  Ib_j = sum_i Gb*u_ij
S = Ga + Gb + Gc
Weff = Ga * Gb / S                      # effective a->b weight matrix (i,j)
Ueff = Gc * Gb / S                      # effective c->b weight matrix
Ib_formula = np.array([
    sum(Weff[i, j] * Va[i] + Ueff[i, j] * Vc[i + j] for i in range(N))
    for j in range(N)])
print("MODE 1 — fused gated multiply-add:  I_b = W_eff·V_a + U_eff·V_c")
print("  circuit solve :", np.round(Ib, 5))
print("  closed form   :", np.round(Ib_formula, 5))
print("  max |error|   : %.2e" % np.max(np.abs(Ib - Ib_formula)))

# ---------------- Mode 3: gating sweep ----------------
# Effective weight a0->b0 as a function of Gc at that node (divisive gating)
gcs = np.linspace(0, 5, 200)
ga, gb = 0.8, 0.8
weff_curve = ga * gb / (ga + gb + gcs)
print("\nMODE 3 — divisive gating: W_eff = Ga*Gb/(Ga+Gb+Gc)")
print("  Gc=0   -> W_eff = %.3f (series Ga,Gb)" % (ga * gb / (ga + gb)))
print("  Gc=5   -> W_eff = %.3f (shunted off)" % (ga * gb / (ga + gb + 5)))

# ---------------- Mode 2: c-lines floating ----------------
# Build the full linear map Va -> Ib in both regimes by probing with unit vectors
M_grounded = np.zeros((N, N)); M_floating = np.zeros((N, N))
for i in range(N):
    e = np.zeros(N); e[i] = 1.0
    M_grounded[:, i] = solve_circuit(e, Vb, np.zeros(K))[0]
    M_floating[:, i] = solve_circuit(e, Vb, float_c=True)[0]

print("\nMODE 2 — floating c-layer (network solves its own linear system):")
Ib_f, u_f, vc_f = solve_circuit(Va, Vb, float_c=True)
# Verify vc solves the Schur-complement system: for each c-line, net current = 0
res = []
for k in range(K):
    s = sum(Gc[i, k - i] * (u_f[i, k - i] - vc_f[k]) for i in range(N) if 0 <= k - i < N)
    res.append(s)
print("  KCL residual on floating c-lines: %.2e (they settled to the solution)" %
      np.max(np.abs(res)))
print("  c-line voltages (read out for free):", np.round(vc_f, 4))
# Reciprocity sanity check: terminal network must be symmetric -> M should be
# the transpose-symmetric part of a passive Laplacian; check passivity instead:
print("  grounded-c map column sums > 0 (passive):", np.all(M_grounded.sum(0) > 0))

# ---------------- Figure ----------------
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
axs[0].plot(gcs, weff_curve, lw=2.5, color="crimson")
axs[0].set_xlabel("third-wire conductance  $G_c$  (mS)")
axs[0].set_ylabel("effective weight  $W_{eff}$")
axs[0].set_title("Third wire gates the a$\\to$b weight\n$W_{eff}=G_aG_b/(G_a{+}G_b{+}G_c)$")
axs[0].grid(alpha=0.3)

vmax = max(np.abs(M_grounded).max(), np.abs(M_floating).max())
for ax, M, t in [(axs[1], M_grounded, "c-lines grounded\n(plain crossbar-like map)"),
                 (axs[2], M_floating, "c-lines floating\n(diagonal coupling appears)")]:
    im = ax.imshow(M, cmap="viridis", vmin=0, vmax=vmax)
    ax.set_title(t); ax.set_xlabel("input a-line $i$"); ax.set_ylabel("output b-line $j$")
    plt.colorbar(im, ax=ax, fraction=0.046)
plt.suptitle("Tri-grid (triangular 3-wire lattice): verified circuit behavior", y=1.04)
plt.tight_layout()
plt.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("\nSaved figure -> trigrid_results.png")
print("\nFloating-vs-grounded map difference (lateral spread via c-lines):")
print(np.round(M_floating - M_grounded, 4))
