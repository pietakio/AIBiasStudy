import numpy as np, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

# ---------- 1. Geometry: which (a_i, b_j) crossings also sit on a c-wire? ----------
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print("triple points:", len(triple), " | a-b only crossings:", pair_only)
cube_slice = [(i, j, k) for i, j, k in itertools.product(range(N), repeat=3) if i + j + k == 6]
print("points of 5x5x5 cube on plane i+j+k=6:", len(cube_slice))
# same set after flipping the c labels k -> 4-k and b labels? check i + (4-j) + (4-k)... 
print("same set after relabelling a_i -> a_(4-i):", sorted((4 - i, j, k) for i, j, k in triple) == sorted(cube_slice))

# ---------- 2. Passive version: 2-terminal memristors between each pair of wires ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
# full nodal analysis: nodes 0-4 = a, 5-9 = b, 10-14 = c
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(i, N + j, Gab[i, j]); add(N + i, 2 * N + j, Gbc[i, j]); add(i, 2 * N + j, Gac[i, j])
Va = rng.uniform(-1, 1, N)
# (a) all three driven, b at virtual ground -> just two matrix-vector products added
Vc = rng.uniform(-1, 1, N)
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = -(L @ V)[N:2 * N]
print("driven mode  : I_b == Gab^T Va + Gbc Vc ?", np.allclose(Ib, Gab.T @ Va + Gbc @ Vc))
# (b) b floating, c at virtual ground
f = slice(N, 2 * N); d = np.r_[0:N, 2 * N:3 * N]
Vd = np.concatenate([Va, np.zeros(N)])
Vb = np.linalg.solve(L[f, f], -L[f][:, d] @ Vd)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[2 * N:]
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(D) @ Gbc
print("floating mode: I_c == (Gac + Gab D^-1 Gbc)^T Va ?", np.allclose(Ic, Geff.T @ Va))

# ---------- 3. Multiplicative 3-terminal device at each triple point ----------
def trigrid(a, c, g):
    I = np.zeros(N)
    for i, j, k in triple:
        I[j] += g[i, j] * a[i] * c[k]
    return I
a = rng.uniform(-1, 1, N); c = rng.uniform(-1, 1, N)
ones = np.ones((N, N))
out = trigrid(a, c, ones)
ref = np.correlate(a, c, mode="full")[2:7]
print("uniform g    : b-currents == cross-correlation of a and c (lags -2..2)?", np.allclose(out, ref))
print("uniform g    : == middle coeffs of polynomial product a(x)*c_rev(x)?",
      np.allclose(out, np.convolve(a, c[::-1])[2:7]))
for k in range(N):
    onehot = np.eye(N)[k]
    print(f"c = one-hot at {k}: b-currents =", np.round(trigrid(np.arange(1, 6.), onehot, ones), 1))

# ---------- figure ----------
h = np.sqrt(3) / 2
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
P = lambda i, j: (i - j / 2, j * h)
for j in range(N):
    ax[0].plot([-2.2, 4.6], [j * h, j * h], color="gold", lw=3, zorder=1)
    ax[0].text(4.7, j * h, f"$V_{{b{j}}}$", va="center")
for i in range(N):
    xs = np.array([-1.0, 5.0]); 
    ax[0].plot([i - (-1) / 2 / h * 1, i - 5 / 2], [-1 * h * 1 / h * h, 5 * h], color="salmon", lw=3, zorder=1)
    ax[0].text(i - 5 / 2 - .1, 5 * h + .08, f"$V_{{a{i}}}$", ha="center")
for k in range(N):
    # c-wire k: points with i - j = k - 2  ->  x = (k-2) + j/2
    ax[0].plot([(k - 2) - 1 / 2, (k - 2) + 5 / 2], [-h, 5 * h], color="yellowgreen", lw=3, zorder=1)
    ax[0].text((k - 2) - 1 / 2 - .1, -h - .2, f"$V_{{c{k}}}$", ha="center")
for i, j, k in triple:
    ax[0].plot(*P(i, j), "o", color="k", ms=7, zorder=3)
    ax[0].text(P(i, j)[0] + .08, P(i, j)[1] + .1, f"R{i}{j}", fontsize=8)
for i, j in pair_only:
    ax[0].plot(*P(i, j), "o", mfc="w", mec="k", ms=7, zorder=3)
    ax[0].text(P(i, j)[0] + .08, P(i, j)[1] + .1, f"R{i}{j}", fontsize=8, color="gray")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid from the rule  k = i − j + 2\n(filled = 19 triple points, open = 6 a–b-only crossings)")

a = np.array([0, 0.2, 1.0, 0.2, 0]); 
lags = np.arange(-2, 3)
for shift, col in zip([-1, 0, 2], ["tab:blue", "tab:purple", "tab:red"]):
    c = np.roll(a, shift) if shift else a.copy()
    c = np.zeros(N); 
    for n in range(N):
        if 0 <= n - shift < N: c[n] = a[n - shift]
    ax[1].plot(range(N), trigrid(a, c, ones), "o-", color=col, label=f"pattern on c shifted by {shift:+d}")
ax[1].set_xticks(range(N)); ax[1].set_xticklabels([f"$I_{{b{j}}}$" for j in range(N)])
ax[1].set_ylabel("output current (arb.)"); ax[1].legend()
ax[1].set_title("Multiplicative tri-grid as a correlator:\nthe peak lands on the b-wire that encodes the shift")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
