"""Tri-grid (three wire families on a triangular lattice) -- toy models.
Indexing follows Rachel's sketch: junction R_ij is where a_i meets b_j,
and the c-wire through it is k = i - j + m  (m = 2 for the 5-wire hexagon)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n, m = 5, 2
junctions = [(i, j, i - j + m) for i in range(n) for j in range(n) if abs(i - j) <= m]
print("junctions in hexagon:", len(junctions), "(formula 3m^2+3m+1 =", 3*m*m+3*m+1, ")")
print("c-wire membership (each c_k is a DIAGONAL of the a-b matrix):")
for k in range(n):
    print(f"  c{k}:", [f"R{i}{j}" for (i, j, kk) in junctions if kk == k])

# ---------- Model 1: plain two-terminal memristors between each pair of layers
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in junctions:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# full nodal analysis: nodes = [a(5), b(5), c(5)]
N = 3 * n
L = np.zeros((N, N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in junctions:
    add(i, n + j, Gab[i, j]); add(n + j, 2*n + k, Gbc[j, k]); add(i, 2*n + k, Gac[i, k])

Va = rng.normal(size=n)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
# drive A, ground C (virtual ground), let B float -> solve KCL on B
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic_nodal = -(L @ V)[C]                       # current flowing INTO the c-wires' ground
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nModel 1 (B floating): max |I_nodal - (Gca + Gcb D^-1 Gba) Va| =",
      np.abs(Ic_nodal - Geff @ Va).max())
P = np.linalg.inv(Db) @ Gab.T
print("  floating-layer voltages are weighted averages: Vb == D^-1 Gba Va ?",
      np.allclose(Vb, P @ Va), "| row sums of that matrix <= 1:", np.round(P.sum(1), 2))
# linearity check
Va2 = rng.normal(size=n)
f = lambda v: -(L @ np.concatenate([v, np.linalg.solve(L[B, B], -L[B, A] @ v), np.zeros(n)]))[C]
print("  still linear in V (superposition holds):", np.allclose(f(Va + 2*Va2), f(Va) + 2*f(Va2)))

# ---------- Model 2: multiplying junction (amplitude on a, gate pulse-width on b, charge on c)
a = rng.normal(size=n); b = rng.uniform(0, 1, size=n)
Q = np.zeros(n)
for i, j, k in junctions:
    Q[k] += 1.0 * a[i] * b[j]                # unit conductance: Q = G * V_a * t_b
full = np.correlate(a, b, mode="full")       # lags -(n-1)..(n-1)
print("\nModel 2 (bilinear junction): c-wire charges  =", np.round(Q, 4))
print("  numpy cross-correlation, lags -2..2        =", np.round(full[n-1-m:n+m], 4))
print("  match:", np.allclose(Q, full[n-1-m:n+m]))

# ---------- Demo: parallelogram version (2n-1 c-wires) as a one-shot matched filter
nn = 24
template = rng.choice([-1.0, 1.0], size=nn)
shift = 7
sig = np.roll(template, shift) + 0.8 * rng.normal(size=nn)
Qc = np.zeros(2*nn - 1)
for i in range(nn):
    for j in range(nn):
        Qc[i - j + nn - 1] += sig[i] * template[j]
lags = np.arange(-(nn-1), nn)
print("\nMatched-filter demo: true shift =", shift, "| argmax on c-wires -> lag", lags[Qc.argmax()],
      "(or", lags[Qc.argmax()] , "/ wrap", shift - nn, ")")
print("  equals np.correlate:", np.allclose(Qc, np.correlate(sig, template, 'full')))

# ---------- Figure
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
pos = lambda i, j: (i - j/2, j*np.sqrt(3)/2)
cols = dict(a="#e8506a", b="#e0b400", c="#55b84a")
ext = 1.3
for i in range(n):
    js = [j for (ii, j, k) in junctions if ii == i]
    (x0, y0), (x1, y1) = pos(i, min(js)), pos(i, max(js))
    ax[0].plot([x0 + ext/2, x1 - ext/2], [y0 - ext*0.866, y1 + ext*0.866], color=cols["a"], lw=3, zorder=1)
    ax[0].text(x1 - ext/2 - .12, y1 + ext*0.866 + .12, f"$a_{i}$", color=cols["a"], fontsize=13, ha="center")
for j in range(n):
    is_ = [i for (i, jj, k) in junctions if jj == j]
    (x0, y0), (x1, y1) = pos(min(is_), j), pos(max(is_), j)
    ax[0].plot([x0 - .4, x1 + ext], [y0, y1], color=cols["b"], lw=3, zorder=1)
    ax[0].text(x1 + ext + .12, y1, f"$b_{j}$", color="#a88700", fontsize=13, va="center")
for k in range(n):
    pts = [(i, j) for (i, j, kk) in junctions if kk == k]
    (x0, y0), (x1, y1) = pos(*min(pts)), pos(*max(pts))
    ax[0].plot([x0 - ext/2, x1 + .2], [y0 - ext*0.866, y1 + .2*1.732], color=cols["c"], lw=3, zorder=1)
    ax[0].text(x0 - ext/2 - .1, y0 - ext*0.866 - .22, f"$c_{k}$", color="#2f7d27", fontsize=13, ha="center")
for i, j, k in junctions:
    x, y = pos(i, j)
    ax[0].scatter([x], [y], s=520, color="white", edgecolor="k", zorder=3)
    ax[0].text(x, y, f"{i}{j}", ha="center", va="center", fontsize=10, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: junction $R_{ij}$ sits on c-wire $k=i-j+2$\n(each c-wire is a diagonal of the a–b matrix)")
ax[1].stem(lags, Qc, basefmt=" ")
ax[1].axvline(shift, color=cols["a"], ls="--", label=f"true shift = {shift}")
ax[1].set_xlabel("c-wire index (lag  $i-j$)"); ax[1].set_ylabel("charge collected on c-wire")
ax[1].set_title("Bilinear junctions: all lags of a cross-correlation in one shot\n(24+24 input wires, 47 output wires, idealized)")
ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
print("\nsaved trigrid.png")
