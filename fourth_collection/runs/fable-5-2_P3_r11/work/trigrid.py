"""Tri-grid crossbar sandbox, using the indexing from Richard's sketch:
   point (i,j) = crossing of a_i and b_j; c_k passes through it iff k = i - j + 2."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
pts = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(pts), "| per c-line:", [sum(k == q for *_, k in pts) for q in range(n)])

# ---------- 1. LINEAR: a delta of 3 two-terminal memristors at each triple point ----------
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in pts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)

# full 15-wire conductance (Laplacian) matrix, wire order [a, b, c]
W = np.block([[np.zeros((n, n)), Gab, Gac],
              [Gab.T, np.zeros((n, n)), Gbc],
              [Gac.T, Gbc.T, np.zeros((n, n))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, 5), slice(5, 10), slice(10, 15)

va, vc = rng.normal(size=n), rng.normal(size=n)
V = np.zeros(15); V[A] = va; V[C] = vc          # b held at virtual ground
Ib = -(L @ V)[B]                                 # current collected by b amplifiers
print("\n[linear] fused multiply-add  I_b = Gab^T va + Gbc vc :",
      np.allclose(Ib, Gab.T @ va + Gbc @ vc))

# c layer left floating -> Kron reduction / Schur complement
Lr = L[:10, :10] - L[:10, C] @ np.linalg.solve(L[C, C], L[C, :10])
Geff = -Lr[A, B]
Dc = np.diag(L[C, C].diagonal())
print("[linear] floating c: G_eff = Gab + Gac Dc^-1 Gbc^T :",
      np.allclose(Geff, Gab + Gac @ np.linalg.solve(Dc, Gbc.T)))
print("         extra rank contributed by hidden layer:", np.linalg.matrix_rank(Geff - Gab))

# superposition test: is anything multiplicative? (no)
def Ib_of(va, vc):
    V = np.zeros(15); V[A] = va; V[C] = vc
    return -(L @ V)[B]
print("[linear] I_b(va,vc) = I_b(va,0) + I_b(0,vc) :",
      np.allclose(Ib_of(va, vc), Ib_of(va, 0 * vc) + Ib_of(0 * va, vc)))

# ---------- 2. BILINEAR: one gated (3-terminal) device per triple point ----------
# device current into c_k:  w_ij * a_i * b_j   (e.g. b gates the a->c channel)
x, y = rng.normal(size=n), rng.normal(size=n)
Wd = np.ones((n, n))
Ic = np.zeros(n)
for i, j, k in pts:
    Ic[k] += Wd[i, j] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[n - 1 - 2:n - 1 + 3]   # lags -2..+2
print("\n[bilinear] uniform weights: I_c = cross-correlation(x,y), lags -2..2 :",
      np.allclose(Ic, ref))
print("   I_c     =", np.round(Ic, 4)); print("   np.corr =", np.round(ref, 4))

# flip the b index -> polynomial multiplication (middle coefficients)
Ic2 = np.zeros(n)
for i, j, k in pts:
    Ic2[k] += x[i] * y[n - 1 - j]
print("[bilinear] b-index reversed: middle 5 coeffs of x(t)*y(t) :",
      np.allclose(Ic2, np.convolve(x, y)[2:7]))

# ---------- 3. write-selectivity: 3-way coincidence ----------
sel = (2, 2, 2)
counts = [sum(p[q] == sel[q] for q in range(3)) for p in pts]
print("\n[addressing] wires shared with selected cell (2,2):",
      {c: counts.count(c) for c in sorted(set(counts))})

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(6.4, 5.6))
cols = plt.cm.viridis(np.linspace(0.05, 0.95, n))
xy = lambda i, j: (i + 1 - j / 2, j * np.sqrt(3) / 2)
for k in range(n):
    P = sorted([xy(i, j) for i, j, kk in pts if kk == k])
    ax.plot(*zip(*P), color=cols[k], lw=7, alpha=0.35, solid_capstyle="round")
for i, j, k in pts:
    px, py = xy(i, j)
    ax.plot(px, py, "o", ms=25, color=cols[k], mec="k")
    ax.text(px, py, f"a{i}b{j}\nc{k}", ha="center", va="center", fontsize=7, color="w", weight="bold")
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid triple points: c-index is forced, k = i − j + 2\n(each colour = one c wire = one correlation lag)", fontsize=10)
plt.tight_layout(); plt.savefig("trigrid_index_structure.png", dpi=150)
