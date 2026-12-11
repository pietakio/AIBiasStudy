"""
Tri-grid (three wire families a, b, c on a triangular lattice) -- sanity checks.

Labelling follows Richard's drawing:
  R_ij sits where a_i crosses b_j; the c-wire through that point is c_k with k = i - j + h,
  h = (n-1)/2.  A site only exists as a *triple* point if 0 <= k < n.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5
h = (n - 1) // 2

# ---------------------------------------------------------------- geometry
sites = [(i, j, i - j + h) for i in range(n) for j in range(n) if 0 <= i - j + h < n]
print(f"a-b crossings: {n*n},  triple points: {len(sites)},  formula (3n^2+1)/4 = {(3*n*n+1)//4}")
for k in range(n):
    print(f"  c{k} passes through:", " ".join(f"R{i}{j}" for (i, j, kk) in sites if kk == k))

# any two sites share at most one wire (a 3-net / Latin-square property)
worst = max(sum(x == y for x, y in zip(s, t)) for s in sites for t in sites if s != t)
print("max wires shared by two distinct triple points:", worst)

# ---------------------------------------------------------------- 1) linear, passive
# Each triple point holds a delta of three 2-terminal conductances (ab, bc, ca).
# (A star with a floating centre is equivalent by Y-Delta, so this is the general
#  linear reciprocal 3-terminal element: 3 numbers per site.)
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gca = np.zeros((n, n))
for (i, j, k) in sites:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

N = 3 * n
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
W = np.zeros((N, N))
W[A, B] = Gab; W[B, C] = Gbc; W[C, A] = Gca
W = W + W.T
L = np.diag(W.sum(1)) - W          # wire-level Laplacian: I = L V
print("\nfree parameters:", 3 * len(sites), "on", N, "wires  (2-layer crossbar: ", n * n, ")")

# mode 1: drive a and b, hold c at virtual ground, read c currents
Va, Vb = rng.normal(size=n), rng.normal(size=n)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic = (L @ V)[C]
print("mode 1 (a,b driven, c grounded):  I_c == -(Gca Va + Gbc^T Vb)?",
      np.allclose(Ic, -(Gca @ Va + Gbc.T @ Vb)))

# mode 2: drive a, FLOAT b (no net current), ground c -> b settles by itself
Lbb = L[B, B]                       # diagonal, because b wires never touch each other
Vb_float = np.linalg.solve(Lbb, -(L[B, A] @ Va))
V = np.concatenate([Va, Vb_float, np.zeros(n)])
Ic_float = (L @ V)[C]
Db = np.diag(np.diag(Lbb))
Geff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T      # skip path + path through hidden layer
print("mode 2 (b floating):  I_c == -(Gca + Gbc^T Db^-1 Gab^T) Va ?",
      np.allclose(Ic_float, -Geff @ Va))
print("   Gca nonzeros:", int((Gca > 0).sum()), "  effective a->c matrix nonzeros:",
      int((np.abs(Geff) > 1e-12).sum()), "of", n * n)

# ---------------------------------------------------------------- 2) multiplicative junction
# Suppose the junction is a genuine 3-terminal device: the b wire *gates* the a-c channel,
# g_ij(Vb) = g0_ij + w_ij * Vb_j.  Then with c at virtual ground:
#   I_c[k] = sum_{i-j = k-h} (g0_ij + w_ij Vb_j) Va_i
g0 = np.zeros((n, n)); w = np.zeros((n, n))
for (i, j, k) in sites:
    g0[i, j] = rng.uniform(0.2, 1.0)
    w[i, j] = 1.0                                  # uniform gate sensitivity first

def Ic_gated(Va, Vb, w=w):
    out = np.zeros(n)
    for (i, j, k) in sites:
        out[k] += (g0[i, j] + w[i, j] * Vb[j]) * Va[i]
    return out

bil = 0.5 * (Ic_gated(Va, Vb) - Ic_gated(Va, -Vb))   # differential drive kills the linear term
xc = np.correlate(Va, Vb, mode="full")[n - 1 - h: n - 1 + h + 1]
print("\ngated junctions, uniform w:  c-currents == cross-correlation of Va,Vb at lags -h..h ?",
      np.allclose(bil, xc))
print("   centre wire c%d == dot(Va,Vb)?" % h, np.isclose(bil[h], Va @ Vb))

# with programmed weights: c_k reads the k-th diagonal of  w o (Va Vb^T)
w2 = np.zeros((n, n))
for (i, j, k) in sites:
    w2[i, j] = rng.uniform(-1, 1)
bil2 = 0.5 * (Ic_gated(Va, Vb, w2) - Ic_gated(Va, -Vb, w2))
M = w2 * np.outer(Va, Vb)
diag_sums = np.array([np.trace(M, offset=-(k - h)) for k in range(n)])
print("programmed w:  c_k == sum of k-th diagonal of (w o Va Vb^T)?", np.allclose(bil2, diag_sums))
print("   sum over all c wires == bilinear form Va^T w Vb ?", np.isclose(bil2.sum(), Va @ w2 @ Vb))

# one-hot (coincidence) use: the lattice is a hard-wired subtraction table
for (ia, jb) in [(4, 3), (1, 3), (2, 2)]:
    ea, eb = np.eye(n)[ia], np.eye(n)[jb]
    out = 0.5 * (Ic_gated(ea, eb) - Ic_gated(ea, -eb))
    print(f"   one-hot a{ia}, b{jb} -> lights c{int(np.argmax(out))}  (i-j+h = {ia-jb+h})")

# ---------------------------------------------------------------- figure
def xy(i, j):
    return np.array([i - j / 2.0, j * np.sqrt(3) / 2.0])

fig, ax = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={"width_ratios": [1.25, 1]})
p = ax[0]
ext = 1.3
col = {"a": "#e4572e", "b": "#e0b100", "c": "#3fa34d"}
for i in range(n):                                   # a wires: fixed i
    js = [j for (ii, j, k) in sites if ii == i]
    p0, p1 = xy(i, max(js)), xy(i, min(js))
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    q = p0 - ext * d
    p.plot(*zip(q, p1 + 0.3 * d), color=col["a"], lw=3, alpha=.8)
    p.text(*(q - 0.3 * d), f"$a_{i}$", color=col["a"], ha="center", va="center", fontsize=12)
for j in range(n):                                   # b wires: fixed j
    is_ = [i for (i, jj, k) in sites if jj == j]
    p0, p1 = xy(min(is_), j), xy(max(is_), j)
    q = p1 + np.array([ext, 0])
    p.plot(*zip(p0 - np.array([0.3, 0]), q), color=col["b"], lw=3, alpha=.8)
    p.text(*(q + np.array([0.3, 0])), f"$b_{j}$", color="#a07d00", ha="center", va="center", fontsize=12)
for k in range(n):                                   # c wires: fixed i-j
    pts = [xy(i, j) for (i, j, kk) in sites if kk == k]
    p0, p1 = pts[0], pts[-1]
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    q = p0 - ext * d
    p.plot(*zip(q, p1 + 0.3 * d), color=col["c"], lw=5 if k == h else 3, alpha=1 if k == h else .7)
    p.text(*(q - 0.3 * d), f"$c_{k}$", color=col["c"], ha="center", va="center", fontsize=12)
for (i, j, k) in sites:
    x, y = xy(i, j)
    p.plot(x, y, "o", color="k", ms=5, zorder=5)
    p.text(x + 0.08, y + 0.13, f"$R_{{{i}{j}}}$", fontsize=8.5, zorder=6)
p.set_aspect("equal"); p.axis("off")
p.set_title("Your labelling: $c_k$ runs along the diagonal $i-j=k-2$\n"
            "(thick green = main diagonal $R_{00}\\ldots R_{44}$)", fontsize=11)

q = ax[1]
lags = np.arange(-h, h + 1)
q.bar(lags - 0.18, xc, width=0.36, label="np.correlate($V_a$,$V_b$)", color="#555")
q.bar(lags + 0.18, bil, width=0.36, label="tri-grid $c$-wire currents", color=col["c"])
q.set_xticks(lags); q.set_xticklabels([f"$c_{k}$\nlag {l:+d}" for k, l in enumerate(lags)])
q.axhline(0, color="k", lw=.6); q.legend(frameon=False)
q.set_title("Gated (multiplicative) junctions:\nthe $c$ wires read out the cross-correlation", fontsize=11)
plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid.png", dpi=140)
print("\nsaved trigrid.png")
