"""Tri-grid crossbar: geometry + two candidate physics models.

Indexing follows Rachel's drawing: R_ij sits where wire a_i meets wire b_j,
b wires horizontal, a wires slope -sqrt(3), c wires slope +sqrt(3).
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
s3 = np.sqrt(3)
rng = np.random.default_rng(0)

# ---------- 1. geometry: where do the wires actually meet? ----------
# each line as (normal, offset):  normal . p = offset
lines = {}
for i in range(n):
    lines[("a", i)] = (np.array([1.0, 1 / s3]), float(i))        # x + y/sqrt3 = i
for j in range(n):
    lines[("b", j)] = (np.array([0.0, 1.0]), j * s3 / 2)         # y = j*sqrt3/2
for k in range(n):
    lines[("c", k)] = (np.array([1.0, -1 / s3]), float(k - 2))   # x - y/sqrt3 = k-2


def meet(l1, l2):
    (n1, d1), (n2, d2) = lines[l1], lines[l2]
    return np.linalg.solve(np.array([n1, n2]), np.array([d1, d2]))


points = {}  # rounded xy -> set of wires through it
for f1, f2 in [("a", "b"), ("a", "c"), ("b", "c")]:
    for p, q in itertools.product(range(n), range(n)):
        xy = tuple(np.round(meet((f1, p), (f2, q)), 6))
        points.setdefault(xy, set()).update({(f1, p), (f2, q)})

triple = {xy: w for xy, w in points.items() if len(w) == 3}
double = {xy: w for xy, w in points.items() if len(w) == 2}
print(f"triple points: {len(triple)}   pairwise-only points: {len(double)}")
rule_ok = all(
    dict(w)["c"] == dict(w)["a"] - dict(w)["b"] + 2 for w in triple.values()
)
print("every triple point obeys k = i - j + 2 :", rule_ok)
ab_only = sorted((dict(w)["a"], dict(w)["b"]) for w in double.values()
                 if {f for f, _ in w} == {"a", "b"})
print("a-b crossings with no c wire (R_ij):", ab_only)

# ---------- 2. passive two-terminal devices, one family floating ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))
Va = rng.uniform(-1, 1, n)
Vc = np.zeros(n)                       # c clamped at virtual ground
# brute-force nodal analysis: KCL at every floating b wire
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(Db, Gab.T @ Va + Gbc @ Vc)
Ic_brute = Gac.T @ (Va - Vc) + Gbc.T @ (Vb - Vc)      # current arriving on c
# closed form: direct path + path through the floating layer
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("\nfloating-b: brute-force KCL == (Gac + Gab Db^-1 Gbc)^T Va :",
      np.allclose(Ic_brute, Geff.T @ Va))
Gab_r = Gab[:, :2]; Gbc_r = Gbc[:2, :]                # only 2 floating wires
Db_r = np.diag(Gab_r.sum(0) + Gbc_r.sum(1))
print("rank of through-path with 2 floating wires:",
      np.linalg.matrix_rank(Gab_r @ np.linalg.inv(Db_r) @ Gbc_r))

# ---------- 3. three-terminal multiplying device at each triple point ----------
a, b, c = (rng.uniform(-1, 1, n) for _ in range(3))
Ia = np.zeros(n); Ib = np.zeros(n)
for w in triple.values():
    i, j, k = dict(w)["a"], dict(w)["b"], dict(w)["c"]
    Ia[i] += b[j] * c[k]      # read on a, drive b and c
    Ib[j] += a[i] * c[k]      # read on b, drive a and c
print("\nread a  == np.convolve(b, c, 'same')        :",
      np.allclose(Ia, np.convolve(b, c, "same")))
print("read b  == np.correlate(a, c, 'same')       :",
      np.allclose(Ib, np.correlate(a, c, "same")))

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(8, 7.5))
col = {"a": "#e8556d", "b": "#d4b100", "c": "#3fae49"}
for (f, idx), (nv, d) in lines.items():
    t = np.array([-nv[1], nv[0]]); t /= np.linalg.norm(t)
    p0 = nv * d / (nv @ nv)
    cen = np.array([1.0, s3])
    p0 = p0 + t * ((cen - p0) @ t)
    P = np.array([p0 - 4.3 * t, p0 + 4.3 * t])
    ax.plot(P[:, 0], P[:, 1], color=col[f], lw=2.5, alpha=.75, zorder=1)
    end = P[0] if f == "c" else (P[1] if f == "b" else P[0] if t[1] > 0 else P[1])
    if f == "a":
        end = P[np.argmax(P[:, 1])]
    if f == "b":
        end = P[np.argmax(P[:, 0])]
    if f == "c":
        end = P[np.argmin(P[:, 1])]
    ax.text(*end, f" {f}{idx} ", color=col[f], fontsize=12, weight="bold",
            ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=1))
for xy, w in triple.items():
    d = dict(w)
    ax.scatter(*xy, s=330, color="#4b3f72", zorder=3)
    ax.text(*xy, f"{d['a']}{d['b']}{d['c']}", color="white", fontsize=7.5,
            ha="center", va="center", zorder=4)
for xy, w in double.items():
    ax.scatter(*xy, s=90, facecolor="white", edgecolor="#4b3f72", lw=1.5, zorder=3)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid, n = 5: filled = triple points labelled (i j k), k = i − j + 2\n"
             "open = crossings where only two wires meet", fontsize=11)
fig.tight_layout()
fig.savefig("trigrid_geometry.png", dpi=150)
