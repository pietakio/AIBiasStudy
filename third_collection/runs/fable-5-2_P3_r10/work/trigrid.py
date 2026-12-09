"""Tri-grid crossbar explorations.
Indexing follows Rachel's sketch: R_ij = crossing of wire a_i and wire b_j,
and wire c_k passes through R_ij when k = i - j + (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
H = (N - 1) // 2
nodes = [(i, j, i - j + H) for i in range(N) for j in range(N) if 0 <= i - j + H < N]
print(f"N={N}: {len(nodes)} triple points out of {N*N} a-b crossings")

# ---------- Case A: three 2-terminal memristors (a-b, b-c, c-a) per triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gca[k, i] = rng.uniform(0.1, 1)

# Full weighted Laplacian on 3N wire-nodes, ordering [a | b | c]
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in nodes:
    add(i, N + j, Gab[i, j]); add(N + j, 2 * N + k, Gbc[j, k]); add(2 * N + k, i, Gca[k, i])

Va = rng.uniform(-1, 1, N)
# a driven, b held at virtual ground, c floating -> solve KCL on c
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vc = np.linalg.solve(L[c, c], -(L[c, a] @ Va))
V = np.concatenate([Va, np.zeros(N), Vc])
Ib_full = -(L @ V)[b]                       # current flowing INTO each b wire
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))
Ib_formula = (Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca) @ Va
print("Case A  max |nodal solve - Schur formula| =", np.abs(Ib_full - Ib_formula).max())
P = np.linalg.inv(Dc) @ Gca
print("   floating c wires are weighted averages of a: row sums of D^-1 Gca in [%.3f, %.3f] (<1, rest leaks to grounded b)" % (P.sum(1).min(), P.sum(1).max()))

# ---------- Case C: 3-terminal device, c wire gates the a-b conductance ----------
def trigrid_gated(W, x, z):
    y = np.zeros(N)
    for i, j, k in nodes:
        y[j] += W[i, j] * z[k] * x[i]
    return y
x = rng.normal(size=N); z = rng.normal(size=N)
y = trigrid_gated(np.ones((N, N)), x, z)
ref = np.correlate(z, x, mode="same")[::-1]
print("Case C  uniform W: tri-grid output =", np.round(y, 4))
print("        np.correlate(z,x,'same')[::-1] =", np.round(ref, 4), " match:", np.allclose(y, ref))
# effective matrix is W o Toeplitz(z)
M = np.array([[z[i - j + H] if 0 <= i - j + H < N else 0 for i in range(N)] for j in range(N)])
print("        effective matrix (rows=b_j, cols=a_i) is banded Toeplitz in z:\n", np.round(M, 2))

# role rotation: drive b and c, read a  -> the transpose (adjoint) operation
def trigrid_read_a(W, yb, z):
    out = np.zeros(N)
    for i, j, k in nodes:
        out[i] += W[i, j] * z[k] * yb[j]
    return out
yb = rng.normal(size=N)
print("        role-swap gives exact transpose:", np.allclose(trigrid_read_a(np.ones((N,N)), yb, z), M.T @ yb))

# ---------- realism check: triode-region FET as the gating element ----------
def fet_grid(x, z, k_=1.0, Vt=0.0):
    y = np.zeros(N)
    for i, j, k in nodes:
        vds, vgs = x[i], z[k]          # b at virtual ground = source
        y[j] += k_ * ((vgs - Vt) * vds - 0.5 * vds ** 2)
    return y
amps = np.logspace(-3, 0, 25); errs = []
zpos = rng.uniform(0.5, 1.5, N); x0 = rng.uniform(0, 1, N)
for A in amps:
    ideal = trigrid_gated(np.ones((N, N)), A * x0, zpos)
    errs.append(np.linalg.norm(fet_grid(A * x0, zpos) - ideal) / np.linalg.norm(ideal))

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
ea = np.array([0.5, -np.sqrt(3) / 2])   # not used for geometry; place nodes on triangular lattice
cols = plt.cm.viridis(np.linspace(0.1, 0.9, N))
for i in range(N):
    for j in range(N):
        X = i - 0.5 * j + 0.0; Y = j * np.sqrt(3) / 2
        X = i + 0.5 * j - 0.0; 
        k = i - j + H
        inside = 0 <= k < N
        ax[0].scatter(X, Y, s=420, color=cols[k] if inside else "lightgray", edgecolor="k", zorder=3)
        ax[0].text(X, Y, f"R{i}{j}", ha="center", va="center", fontsize=7, color="w" if inside else "k", zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("a-b crossings; colour = which c wire passes through\n(gray = no c wire: outside the hexagon)")
im = ax[1].imshow(M, cmap="RdBu", vmin=-abs(M).max(), vmax=abs(M).max())
ax[1].set_title("Effective matrix seen from a→b\n= W ∘ Toeplitz(V_c)   (here W = 1)")
ax[1].set_xlabel("a index i"); ax[1].set_ylabel("b index j"); plt.colorbar(im, ax=ax[1], fraction=0.046)
ax[2].loglog(amps, errs, "o-"); ax[2].set_xlabel("input amplitude on a wires / gate overdrive")
ax[2].set_ylabel("relative error vs ideal bilinear"); ax[2].grid(alpha=.3, which="both")
ax[2].set_title("Triode-FET gating: error from the V_ds²/2 term")
plt.tight_layout(); plt.savefig("trigrid_explore.png", dpi=130)
print("saved trigrid_explore.png; FET error at amp 0.01, 0.1, 1:", [round(float(np.interp(v, amps, errs)), 4) for v in (0.01, 0.1, 1)])
