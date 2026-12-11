"""Tri-grid crossbar: geometry + circuit checks.
Three families of N parallel wires at 60 degrees (a, b, c), as in Richard's sketch."""
import numpy as np, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5

# ---------- 1. GEOMETRY: where do the wires actually cross? ----------
# line = (point, direction). b horizontal, a at -60 deg, c at +60 deg, unit pitch.
def family(angle_deg, N, phase=0.0):
    t = np.deg2rad(angle_deg)
    d = np.array([np.cos(t), np.sin(t)]); n = np.array([-np.sin(t), np.cos(t)])
    return [((m - (N-1)/2 + phase) * n, d) for m in range(N)]

def cross(L1, L2):
    (p, d), (q, e) = L1, L2
    s = np.linalg.solve(np.array([d, -e]).T, q - p)
    return p + s[0]*d

def analyse(phase_c):
    A, B, C = family(-60, N), family(0, N), family(60, N, phase_c)
    ab = {(i, j): cross(A[i], B[j]) for i in range(N) for j in range(N)}
    triples = []
    for (i, j), P in ab.items():
        for k, (q, e) in enumerate(C):
            nrm = np.array([-e[1], e[0]])
            if abs(np.dot(P - q, nrm)) < 1e-9:
                triples.append((i, j, k))
    return A, B, C, ab, triples

A, B, C, ab, triples = analyse(0.0)
print(f"aligned lattice, N={N}: {len(triples)} triple points out of {N*N} a-b crossings")
for sj, sk in itertools.product((1, -1), repeat=2):
    vals = {i + sj*j + sk*k for i, j, k in triples}
    if len(vals) == 1:
        print(f"index lock at every triple point:  i {'+' if sj>0 else '-'} j {'+' if sk>0 else '-'} k = {vals.pop()}")
_, _, _, _, t_off = analyse(0.5)
print(f"half-pitch-shifted c family: {len(t_off)} triple points (kagome: all crossings pairwise)")
# ---------- 2. TWO-TERMINAL DEVICES: full nodal analysis of the tripartite network ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # adjacency
L = np.diag(W.sum(1)) - W                                           # Laplacian: I = L V
ia, ib, ic = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)
Va = rng.uniform(-1, 1, N)

# mode: A driven, C at virtual ground, B floating (zero net current)
Vb = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_full = -(L @ V)[ic]                       # current flowing INTO the C virtual grounds
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nfloating-B mode: max |I_C(nodal) - (Gac^T + Gbc^T Db^-1 Gab^T) Va| =",
      np.abs(Ic_full - M_eff @ Va).max())
print("hidden-layer voltages are sub-convex averages of inputs: row sums of Db^-1 Gab^T in",
      np.round((np.linalg.inv(Db) @ Gab.T).sum(1).min(), 3), "…",
      np.round((np.linalg.inv(Db) @ Gab.T).sum(1).max(), 3))

# mode: A driven, B and C both floating except C0 grounded -> genuine matrix inverse in the physics
f = np.concatenate([ib, ic[1:]])
Vf = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, ia)] @ Va)
print("both-floating mode: floating block is non-diagonal, cond =",
      round(np.linalg.cond(L[np.ix_(f, f)]), 1), "(network solves a 2N-1 linear system)")

# ---------- 3. THREE-TERMINAL DEVICES at the triple points ----------
# ideal gated element: conductance between a_i and b_j is  W_ij * Vc_k, b at virtual ground.
Nc = 2*N - 1                                  # enough c wires to hit every a-b crossing
a = rng.uniform(-1, 1, N); c = rng.uniform(0, 1, Nc)
A3, B3, C3 = family(-60, N), family(0, N), family(60, Nc)
trip3 = []
for i in range(N):
    for j in range(N):
        P = cross(A3[i], B3[j])
        for k, (q, e) in enumerate(C3):
            if abs(np.dot(P - q, np.array([-e[1], e[0]]))) < 1e-9:
                trip3.append((i, j, k))
print(f"\nwith {Nc} c-wires: {len(trip3)} triple points = every one of the {N*N} a-b crossings;",
      "lock: k - j + i =", {k - j + i for i, j, k in trip3})
Ib = np.zeros(N)
for i, j, k in trip3:                         # Kirchhoff sum on each b wire
    Ib[j] += 1.0 * c[k] * a[i]
conv = np.convolve(a, c)[N-1:2*N-1]
print("gated triple points, unit weights: I_b == np.convolve(a, c) (central N samples) ?",
      np.allclose(Ib, conv))
print("  (number the c wires in the opposite direction and the same hardware reads out a cross-correlation)")

# triode-region FET as the gated element: how bilinear is it really?
beta, Vt = 1.0, 0.0
for vds in (0.01, 0.05, 0.2):
    vg = 1.0
    exact = beta*((vg - Vt)*vds - vds**2/2); ideal = beta*(vg - Vt)*vds
    print(f"  triode FET, Vds={vds:4.2f} V, Vov=1 V: deviation from pure product = {100*(ideal-exact)/ideal:4.1f} %")

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 6))
cols = plt.cm.viridis(np.linspace(0, 1, N))
for fam, colr, nm in ((A, "tab:red", "a"), (B, "goldenrod", "b"), (C, "tab:green", "c")):
    for m, (p, d) in enumerate(fam):
        P0, P1 = p - 4.2*d, p + 4.2*d
        ax[0].plot([P0[0], P1[0]], [P0[1], P1[1]], color=colr, lw=1.6, alpha=.75)
        ax[0].text(*(P1 + 0.25*d), f"{nm}{m}", color=colr, ha="center", va="center", fontsize=9)
for (i, j, k) in triples:
    P = ab[(i, j)]
    ax[0].scatter(*P, s=330, color=cols[k], zorder=3, edgecolor="k")
    ax[0].text(*P, f"{i}{j}{k}", ha="center", va="center", fontsize=7, color="w", zorder=4)
for (i, j), P in ab.items():
    if not any((i, j) == t[:2] for t in triples):
        ax[0].scatter(*P, s=60, color="lightgray", edgecolor="k", zorder=3)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title(f"Aligned tri-grid, N={N}: {len(triples)} triple points (labels i j k)\n"
                "colour = c-wire index; third index is locked by the other two")
ax[1].plot(Ib, "o-", ms=10, label="tri-grid readout on b wires")
ax[1].plot(conv, "x--", ms=10, color="k", label="np.convolve(a, c)")
ax[1].set_xlabel("b wire index j"); ax[1].set_ylabel("current (arb.)"); ax[1].legend()
ax[1].set_title("Gated triple points with uniform weights:\nthe wiring itself performs the convolution")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
print("\nsaved trigrid.png")
