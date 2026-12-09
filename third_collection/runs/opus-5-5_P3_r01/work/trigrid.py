import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
N = 5
# Triple points of Rachel's sketch: a-line i, b-line j, c-line k = i - j + 2
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(pts))

rng = np.random.default_rng(1)
x, y = rng.normal(size=N), rng.normal(size=N)   # x on a-lines, y on c-lines (live inputs)

# Ideal 3-terminal cell (gated memristor / memtransistor in linear region):
# current a_i -> b_j  =  W_ij * x_i * y_k   (c-line acts as the gate)
W = np.ones((N, N))
I_b = np.zeros(N)
for i, j, k in pts:
    I_b[j] += W[i, j] * x[i] * y[k]

# Compare with plain cross-correlation, restricted to the hexagon support
ref = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("tri-grid I_b :", I_b.round(4))
print("correlation  :", ref.round(4))
print("match:", np.allclose(I_b, ref))

# Effective matrix seen by x: y gets 'painted' onto the diagonals (Toeplitz)
M = np.zeros((N, N))
for i, j, k in pts: M[j, i] = y[k]
fig, ax = plt.subplots(1, 2, figsize=(10, 4.5))
X = lambda i, j: i - 0.5 * j; Y = lambda j: j * np.sqrt(3) / 2   # hide lattice geometry
for i, j, k in pts:
    ax[0].scatter(X(i, j), Y(j), s=300, c=[plt.cm.viridis(k / 4)])
    ax[0].text(X(i, j), Y(j), f"{i}{j}\nc{k}", ha="center", va="center", fontsize=7, color="w")
ax[0].set_title("19 triple points; colour = c-line index k = i - j + 2"); ax[0].set_aspect("equal"); ax[0].axis("off")
im = ax[1].imshow(M, cmap="coolwarm"); plt.colorbar(im, ax=ax[1])
ax[1].set_title("Effective matrix: each c-line voltage sets one diagonal\n(banded Toeplitz built from live input y)")
ax[1].set_xlabel("a-line i (input x)"); ax[1].set_ylabel("b-line j (output current)")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
