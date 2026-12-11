import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Labeling read off Richard's sketch: R_ij sits on a-line i and b-line j;
# the c-line through it is k = i - j + 2  (R00->c2, R01->c1, R02->c0, R10->c3 ...)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("nodes in the hexagon:", len(nodes), "(full 5x5 a-b crossbar would be 25)")
print("devices per b-line:", [sum(1 for n in nodes if n[1] == j) for j in range(N)])
# (111)-slice check: flip b and c indices -> i + j' + k' = const
print("i + (4-j) + (4-k) values:", {i + (4-j) + (4-k) for i, j, k in nodes})

# ---- 1) Gated / multiplicative node: I_b = G * V_a * f(V_c)  (memtransistor-like)
x = rng.normal(size=N); z = rng.normal(size=N)
y = np.zeros(N)
for i, j, k in nodes: y[j] += x[i] * z[k]
full = np.correlate(x, z, mode="full")          # lags -4..4
print("\ngated tri-grid output  :", np.round(y, 4))
print("np.correlate lags -2..+2:", np.round(full[2:7], 4))

# with programmed weights W: y_j = x^T (W masked to one diagonal) z  -> structured bilinear map
W = rng.uniform(0.2, 1, size=(N, N))
yW = np.zeros(N)
for i, j, k in nodes: yW[j] += W[i, k] * x[i] * z[k]
yW2 = [x @ (W * (np.subtract.outer(np.arange(N), np.arange(N)) == j - 2)) @ z for j in range(N)]
print("weighted version matches diagonal-bilinear formula:", np.allclose(yW, yW2))

# ---- 2) Passive version: each node = star of three memristor arms to a floating hub
ga, gb, gc = (rng.uniform(1e-6, 1e-4, len(nodes)) for _ in range(3))
def passive(Va, Vb, Vc):
    Ib, Ic = np.zeros(N), np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Vh = (ga[n]*Va[i] + gb[n]*Vb[j] + gc[n]*Vc[k]) / (ga[n]+gb[n]+gc[n])
        Ib[j] += gb[n]*(Vh - Vb[j]); Ic[k] += gc[n]*(Vh - Vc[k])
    return Ib, Ic
Va = rng.uniform(0, .2, N); zero = np.zeros(N)
Ib, Ic = passive(Va, zero, zero)            # b and c lines at virtual ground (TIAs)
Gab = np.zeros((N, N)); Gac = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    S = ga[n]+gb[n]+gc[n]; Gab[j, i] = ga[n]*gb[n]/S; Gac[k, i] = ga[n]*gc[n]/S
print("\npassive: b-currents == Y-Delta matrix @ Va:", np.allclose(Ib, Gab @ Va))
print("passive: c-currents == Y-Delta matrix @ Va:", np.allclose(Ic, Gac @ Va))
# drive a AND c: is there any a*c product term? test superposition
Vc = rng.uniform(0, .2, N)
lhs = passive(Va, zero, Vc)[0]; rhs = passive(Va, zero, zero)[0] + passive(zero, zero, Vc)[0]
print("passive obeys superposition (no products):", np.allclose(lhs, rhs))

# ---- figure
fig = plt.figure(figsize=(12, 5.5))
ax = fig.add_subplot(121)
s3 = np.sqrt(3)/2
pos = lambda i, j: (i + 0.5*j, s3*j)   # a-lines go up-right... (orientation only cosmetic)
P = {n: pos(n[0]-0.5*n[1]+0.5*n[1]*0, n[1]) for n in nodes}
def P2(i, j): return np.array([i - 0.5*j, s3*j])   # mirror so a-lines lean like the sketch
for fam, col, idx in [("a", "tab:red", 0), ("b", "gold", 1), ("c", "tab:green", 2)]:
    for v in range(N):
        pts = sorted([P2(n[0], n[1]) for n in nodes if n[idx] == v], key=lambda p: (p[1], p[0]))
        if len(pts) > 1:
            pts = np.array(pts); ax.plot(pts[:, 0], pts[:, 1], color=col, lw=3, alpha=.8)
for (i, j, k) in nodes:
    p = P2(i, j); ax.plot(*p, "ko", ms=6); ax.text(p[0]+.06, p[1]+.08, f"R{i}{j}\nc{k}", fontsize=7)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Richard's tri-grid: 19 triple-junctions\n(red a, yellow b, green c)")
ax3 = fig.add_subplot(122, projection="3d")
cube = np.array(list(itertools.product(range(N), repeat=3)))
on = cube.sum(1) == 6
ax3.scatter(*cube[~on].T, s=6, c="lightgray", alpha=.4)
ax3.scatter(*cube[on].T, s=40, c="purple")
ax3.set_xlabel("a"); ax3.set_ylabel("b (flipped)"); ax3.set_zlabel("c (flipped)")
ax3.set_title("Same 19 nodes = hexagonal (111) slice\nof a 5x5x5 'cube crossbar'")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("\nsaved trigrid.png")
