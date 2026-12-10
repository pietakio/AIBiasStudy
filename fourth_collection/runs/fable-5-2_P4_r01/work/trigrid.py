"""Tri-grid crossbar: what does it compute?  Uses the labelling from Richard's sketch:
vertex R_ij sits on a_i, b_j and c_k with k = i - j + 2  (5 lines per family, 19 vertices)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n, off = 5, 2
rng = np.random.default_rng(0)
V = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
print("vertices:", len(V))

# ---------- Case 1: three passive linear memristors (a-b, b-c, c-a) at every vertex ----------
Gab, Gbc, Gca = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))   # [i,j], [j,k], [k,i]
for i, j, k in V:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
L = np.zeros((3 * n, 3 * n))                       # brute-force graph Laplacian, nodes = wires
def edge(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in V:
    edge(i, n + j, Gab[i, j]); edge(n + j, 2 * n + k, Gbc[j, k]); edge(2 * n + k, i, Gca[k, i])
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Va = rng.normal(size=n)
# a driven, c at virtual ground (read-out), b floating
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic_brute = -(L[C, A] @ Va + L[C, B] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("linear, b floating: closed form matches nodal solve:", np.allclose(Ic_brute, Ic_formula))
# b also grounded -> two independent MVMs from one input vector
print("linear, b grounded: I_b = Gab^T Va, I_c = Gca Va (two MVMs at once)")

# ---------- Case 2: multiplicative three-terminal element at every vertex ----------
def out(x, y, read, W=None):
    """current on the 'read' family when the other two carry x, y and each vertex multiplies them"""
    I = np.zeros(n)
    for v in V:
        idx = dict(zip("abc", v))
        (p, q) = [f for f in "abc" if f != read]
        w = 1.0 if W is None else W[v]
        I[idx[read]] += w * x[idx[p]] * y[idx[q]]
    return I
a, b, c = rng.normal(size=n), rng.normal(size=n), rng.normal(size=n)
print("read a  (inputs b,c): == convolve(b,c,'same')      ", np.allclose(out(b, c, "a"), np.convolve(b, c, "same")))
print("read b  (inputs a,c): == correlate(a,c,'same')     ", np.allclose(out(a, c, "b"), np.correlate(a, c, "same")))
print("read c  (inputs a,b): == correlate(a,b,'same')     ", np.allclose(out(a, b, "c"), np.correlate(a, b, "same")))
# one-hot on c = shift operator acting on b
for k in range(n):
    e = np.zeros(n); e[k] = 1
    print(f"  c one-hot at {k}: a-lines read", np.round(out(b, e, "a"), 2), " b =", np.round(b, 2) if k == 0 else "")
# stored weights: voltage-programmed banded matrix
W = {v: rng.uniform(0.1, 1) for v in V}
M = np.zeros((n, n))
for (i, j, k) in V: M[i, j] = W[(i, j, k)] * c[k]
print("with weights: I_a = M(c) b, M_ij = W_ij * c_(i-j+2):", np.allclose(out(b, c, "a", W), M @ b))

# ---------- Case 3: exponential (subthreshold) element -> soft max-plus convolution ----------
for T in (1.0, 0.1, 0.01):
    soft = T * np.log(out(np.exp(b / T), np.exp(c / T), "a"))
    hard = np.array([max(b[j] + c[k] for (i, j, k) in V if i == ii) for ii in range(n)])
    print(f"  T={T}: max |T*log(I) - maxplus conv| = {np.abs(soft - hard).max():.4f}")

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
h = np.sqrt(3) / 2
pos = {(i, j, k): (i - j / 2, j * h) for (i, j, k) in V}
col = dict(a="#e4572e", b="#d4a900", c="#3aa655")
for fam, ax_i in zip("abc", range(3)):
    for m in range(n):
        pts = np.array([pos[v] for v in V if v[ax_i] == m])
        d = pts[-1] - pts[0]; d = d / np.linalg.norm(d)
        p0, p1 = pts[0] - 1.1 * d, pts[-1] + 1.1 * d
        ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color=col[fam], lw=2.5, alpha=.8, zorder=1)
        end = p0 if fam != "b" else p1
        ax[0].text(*(end + (0.28 * (-d if fam != "b" else d))), f"{fam}{m}", color=col[fam], ha="center", va="center", fontsize=11, weight="bold")
for v, (x, y) in pos.items():
    ax[0].scatter(x, y, s=520, color="white", edgecolor="k", zorder=2)
    ax[0].text(x, y, "%d%d%d" % v, ha="center", va="center", fontsize=8.5, zorder=3)
ax[0].set_title("Each vertex = (i, j, k) on a$_i$, b$_j$, c$_k$ with  k = i − j + 2\nany two indices fix the third", fontsize=11)
ax[0].set_aspect("equal"); ax[0].axis("off")
x = np.arange(n); wdt = 0.38
ax[1].bar(x - wdt / 2, out(b, c, "a"), wdt, label="tri-grid: current on a-lines", color=col["a"])
ax[1].bar(x + wdt / 2, np.convolve(b, c, "same"), wdt, label="np.convolve(b, c, 'same')", color="0.35")
ax[1].set_xticks(x); ax[1].set_xticklabels([f"a{m}" for m in x]); ax[1].axhline(0, color="k", lw=.6)
ax[1].set_title("Multiplicative vertices: the lattice itself is the convolution", fontsize=11); ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
