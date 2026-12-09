"""Tri-grid crossbar: quick checks of what three wire families can compute.

Indexing follows Rachel's drawing: R_ij sits where a_i crosses b_j, and the
c wire through that point is k = i - j + (n-1)/2  (c0 passes R02, R13, R24).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2

# ---------- 1. geometry ----------
triples = [(i, j, i - j + off) for i in range(n) for j in range(n)
           if 0 <= i - j + off < n]
print(f"1. triple points: {len(triples)} of {n*n} (a,b) pairs "
      f"({n*n - len(triples)} pairs cross outside the hexagon)")

# ---------- 2. passive two-terminal devices (delta at each triple point) ----------
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for i, j, k in triples:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

# full Laplacian over nodes [a | b | c]
N = 3 * n
L = np.zeros((N, N))
def couple(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(n):
    for j in range(n):
        couple(i, n + j, Gab[i, j]); couple(i, 2*n + j, Gac[i, j]); couple(n + i, 2*n + j, Gbc[i, j])

Va = rng.normal(size=n)
# (a) b and c at virtual ground, drive a: currents out of b and c
V = np.concatenate([Va, np.zeros(2 * n)])
I = L @ V
print("2a. all wires driven -> two ordinary MVMs at once:",
      np.allclose(-I[n:2*n], Gab.T @ Va), np.allclose(-I[2*n:], Gac.T @ Va))

# (b) float c (zero net current), b at virtual ground
A = slice(0, 2 * n); C = slice(2 * n, N)
Lred = L[A, A] - L[A, C] @ np.linalg.solve(L[C, C], L[C, A])   # Kron reduction
Dc = Gac.sum(0) + Gbc.sum(0)
Geff = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
Ib = -(Lred @ np.concatenate([Va, np.zeros(n)]))[n:]
print("2b. c floating -> a->b map is Gab + Gac D^-1 Gbc^T:", np.allclose(Ib, Geff.T @ Va))
Vc = np.linalg.solve(L[C, C], -L[C, A] @ np.concatenate([Va, np.zeros(n)]))
print("    floating c wires sit at conductance-weighted means:",
      np.allclose(Vc, (Gac.T @ Va) / Dc))
x = rng.normal(size=n); y = rng.normal(size=n)
f = lambda v: -(Lred @ np.concatenate([v, np.zeros(n)]))[n:]
print("    still linear in the inputs:", np.allclose(f(2*x + 3*y), 2*f(x) + 3*f(y)))

# ---------- 3. one three-terminal (gated) device per triple point ----------
# channel a_i -> b_j with conductance W_ij * Vc_k ; b at virtual ground
def gated(W, a, c):
    out = np.zeros(n)
    for i, j, k in triples:
        out[j] += W[i, j] * c[k] * a[i]
    return out

W1 = np.ones((n, n))
a = rng.normal(size=n); c = rng.normal(size=n)
Ib = gated(W1, a, c)
full = np.convolve(a, c[::-1])            # length 2n-1
print("3a. uniform weights -> b currents = central window of conv(a, reversed c):",
      np.allclose(Ib, full[off:off + n]))
for k in range(n):
    e = np.zeros(n); e[k] = 1
    print(f"    one-hot c{k}: b = {np.round(gated(W1, a, e), 2)}")
print(f"    (a = {np.round(a, 2)})")
print("3b. bilinear, not linear: f(2a,2c) = 4 f(a,c):",
      np.allclose(gated(W1, 2*a, 2*c), 4 * Ib))

# ---------- 4. sneak paths: read one device with every other wire floating ----------
def reff(Lap, p, q):
    Lp = np.linalg.pinv(Lap)
    return Lp[p, p] + Lp[q, q] - 2 * Lp[p, q]
# uniform conductance 1 everywhere so the comparison is purely topological
Lbi = np.zeros((2*n, 2*n)); Ltri = np.zeros((N, N))
def cpl(M, p, q):
    M[p, p] += 1; M[q, q] += 1; M[p, q] -= 1; M[q, p] -= 1
for i in range(n):
    for j in range(n):
        cpl(Lbi, i, n + j)
for i, j, k in triples:
    cpl(Ltri, i, n + j); cpl(Ltri, i, 2*n + k); cpl(Ltri, n + j, 2*n + k)
print(f"4. floating read of a unit device (true R = 1): "
      f"bipartite 5x5 sees {reff(Lbi, 2, n+2):.3f}, tri-grid sees {reff(Ltri, 2, n+2):.3f}")

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
s3 = np.sqrt(3) / 2
def xy(i, j):            # lattice position of R_ij
    return (i - 0.5 * j + 1, j * s3)
for i, j, k in triples:
    x0, y0 = xy(i, j)
    ax[0].plot(x0, y0, "o", color="0.2", ms=5, zorder=3)
    ax[0].text(x0 + 0.06, y0 + 0.08, f"{i}{j}{k}", fontsize=8)
for t in range(n):
    pa = [xy(t, j) for (i, j, k) in triples if i == t]
    pb = [xy(i, t) for (i, j, k) in triples if j == t]
    pc = [xy(i, j) for (i, j, k) in triples if k == t]
    for pts, col in ((pa, "tab:red"), (pb, "goldenrod"), (pc, "tab:green")):
        pts = np.array(sorted(pts)); d = pts[-1] - pts[0]; d = d / np.linalg.norm(d)
        ends = np.array([pts[0] - 0.8 * d, pts[-1] + 0.8 * d])
        ax[0].plot(ends[:, 0], ends[:, 1], color=col, lw=2, alpha=0.7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Triple points labelled (i j k):  red a$_i$, yellow b$_j$, green c$_k$\n"
                "every point obeys  k = i − j + 2")
ax[1].stem(np.arange(n) - 0.08, Ib, linefmt="C0-", markerfmt="C0o", basefmt="k-",
           label="tri-grid b currents (gated devices)")
ax[1].stem(np.arange(n) + 0.08, full[off:off + n], linefmt="C1--", markerfmt="C1x", basefmt="k-",
           label="numpy convolution, central window")
ax[1].set_xlabel("b wire index j"); ax[1].set_ylabel("current (arb.)")
ax[1].set_title("Uniform weights: the grid convolves a with c"); ax[1].legend()
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid.png", dpi=140)
print("saved trigrid.png")
