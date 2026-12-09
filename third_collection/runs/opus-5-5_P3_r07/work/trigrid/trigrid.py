import numpy as np, matplotlib.pyplot as plt
n = 5
# Index rule read off the sketch: c-line k passes through junction (a_i, b_j) when k = i - j + 2
# (R00 sits on c2, R10 on c3, R01 on c1, ...)
off = 2
junc = [(i, j, i - j + off) for i in range(n) for j in range(n)]
in_hex = [(i, j, k) for i, j, k in junc if 0 <= k < n]
print("junctions with all three lines (the shaded hexagon):", len(in_hex), "of", n*n)

rng = np.random.default_rng(1)
x = rng.uniform(0, 1, n)   # input on a-lines (e.g. gate pulse width)
y = rng.uniform(0, 1, n)   # input on b-lines (e.g. read voltage)

# Multiplicative 3-terminal junction, all weights equal: charge onto c_k is the sum of x_i*y_j
# Use the full set of c-lines (k = -2..6, i.e. adding the dashed lines in the sketch)
Q = {}
for i, j, k in junc:
    Q[k] = Q.get(k, 0) + x[i] * y[j]
tri = np.array([Q[k] for k in sorted(Q)])
ref = np.correlate(x, y, mode="full")   # lags -(n-1)..(n-1)
print("tri-grid c-line charges:", np.round(tri, 4))
print("np.correlate(x, y)      :", np.round(ref, 4))
print("match:", np.allclose(tri, ref))

# Programmable weights: generalized ("weighted") correlation
W = rng.uniform(0.5, 1.5, (n, n))
Qw = {}
for i, j, k in junc:
    Qw[k] = Qw.get(k, 0) + W[i, j] * x[i] * y[j]
print("weighted version, c-lines:", np.round([Qw[k] for k in sorted(Qw)], 4))

# Picture: lattice with junctions colored by which c-line they sit on
fig, ax = plt.subplots(figsize=(7, 5))
for i, j, k in junc:
    px, py = i + 0.5 * j, j * np.sqrt(3) / 2    # Note: geometry sheared so c-lines are straight
    px = i - 0.5 * j                             # k = i - j + 2 -> lines of constant i - j
    inside = 0 <= k < n
    ax.scatter(px, py, s=500, c=[plt.cm.viridis((k + 2) / 8)], edgecolors="k",
               alpha=1 if inside else 0.35, zorder=3)
    ax.text(px, py, f"R{i}{j}\nc{k}", ha="center", va="center", fontsize=7,
            color="w", zorder=4)
ax.set_title("Each junction R_ij sits on c-line k = i - j + 2\n"
             "faded = outside your hexagon (needs the dashed extra c-lines)")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=130)
