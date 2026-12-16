"""
Tri-grid (three line-family) resistive array: analysis of the sketch.

Index convention read from the drawing:
  a-lines (red)    : i = 0..4, running upper-left -> lower-right
  b-lines (yellow) : j = 0..4, horizontal (b0 at bottom)
  c-lines (green)  : k = 0..4, running lower-left -> upper-right
  Site R_ij sits at the a_i / b_j crossing; the c-line through it is
  k = i - j + 2  (e.g. R02 -> c0, R01 -> c1, R00 -> c2, R13 -> c0).
  Triple-crossing sites exist only where 0 <= k <= 4, i.e. |i - j| <= 2
  -> 19 sites (the shaded hexagon).  With j' = 4 - j this is the plane
  i + j' + (4-k) = const through the 5x5x5 index cube.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(1)
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple-crossing sites: {len(sites)}")

# node numbering: a0..a4, b0..b4, c0..c4
A = lambda i: i
B = lambda j: N + j
C = lambda k: 2 * N + k
nL = 3 * N


def solve(G, driven, Vdrv):
    """Nodal analysis. G: conductance matrix incl. internal nodes.
    driven: indices of voltage-sourced nodes; returns all node voltages and
    the current injected by each source into the network."""
    n = G.shape[0]
    L = np.diag(G.sum(1)) - G
    free = [m for m in range(n) if m not in driven]
    V = np.zeros(n)
    V[driven] = Vdrv
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, driven)] @ Vdrv)
    I = L @ V
    return V, I


# ---------------------------------------------------------------- 1. passive DELTA
gab, gbc, gac = (rng.uniform(1, 10, len(sites)) for _ in range(3))  # uS
Gd = np.zeros((nL, nL))
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for s, (i, j, k) in enumerate(sites):
    for (p, q, g) in [(A(i), B(j), gab[s]), (B(j), C(k), gbc[s]), (A(i), C(k), gac[s])]:
        Gd[p, q] += g; Gd[q, p] += g
    Gab[i, j], Gbc[j, k], Gac[i, k] = gab[s], gbc[s], gac[s]

x = rng.uniform(-0.2, 0.2, N)            # inputs on a-lines (V)
allnodes = list(range(nL))
V, I = solve(Gd, allnodes, np.r_[x, np.zeros(2 * N)])   # b, c at virtual ground
Ib, Ic = -I[N:2 * N], -I[2 * N:]
print("\n[1] Delta, drive a, sense b & c at virtual ground")
print("   I_b == Gab^T x :", np.allclose(Ib, Gab.T @ x))
print("   I_c == Gac^T x :", np.allclose(Ic, Gac.T @ x))
print("   -> one step gives [Gab | Gac]^T x  (a 5x10 crossbar equivalent)")

# ---------------------------------------------------------------- 2. Y (star) vs Delta
gA, gB, gC = (rng.uniform(1, 10, len(sites)) for _ in range(3))
nY = nL + len(sites)
Gy = np.zeros((nY, nY))
for s, (i, j, k) in enumerate(sites):
    n0 = nL + s
    for p, g in [(A(i), gA[s]), (B(j), gB[s]), (C(k), gC[s])]:
        Gy[p, n0] += g; Gy[n0, p] += g
S = gA + gB + gC
Gd2 = np.zeros((nL, nL))
for s, (i, j, k) in enumerate(sites):       # star -> delta transform
    for (p, q, g) in [(A(i), B(j), gA[s] * gB[s] / S[s]), (B(j), C(k), gB[s] * gC[s] / S[s]),
                      (A(i), C(k), gA[s] * gC[s] / S[s])]:
        Gd2[p, q] += g; Gd2[q, p] += g
Vin = rng.uniform(-0.2, 0.2, nL)
_, Iy = solve(Gy, allnodes, Vin)
_, Id = solve(Gd2, allnodes, Vin)
print("\n[2] Star (3-terminal cell, floating internal node) == Delta after Y-Delta:",
      np.allclose(Iy[:nL], Id))

# ---------------------------------------------------------------- 3. floating family -> Schur complement
driven = list(range(2 * N))                     # a driven, b grounded, c floating
V, I = solve(Gd, driven, np.r_[x, np.zeros(N)])
L = np.diag(Gd.sum(1)) - Gd
ab, cc = np.arange(2 * N), np.arange(2 * N, 3 * N)
Leff = L[np.ix_(ab, ab)] - L[np.ix_(ab, cc)] @ np.linalg.solve(L[np.ix_(cc, cc)], L[np.ix_(cc, ab)])
print("\n[3] c-lines left floating: a->b map equals Kron-reduced (Schur) Laplacian:",
      np.allclose(I[ab], Leff @ np.r_[x, np.zeros(N)]))
print("   effective a-b coupling = Gab + Gac D_c^-1 Gbc^T  (rational in the weights, still linear in V)")

# ---------------------------------------------------------------- 4. gated (memtransistor) cell
# triode: I_ds = beta*W*(Vg - Vt)*Vds ; a = drain (x_i), b = source (virtual gnd), c = gate (Vt + y_k)
x = rng.uniform(0, 0.1, N)
y = rng.uniform(0, 1.0, N)
W = np.ones(len(sites))
Ib = np.zeros(N)
for s, (i, j, k) in enumerate(sites):
    Ib[j] += W[s] * y[k] * x[i]
# expected: I_b[j] = sum_i x_i y_{i-j+2} = cross-correlation at lag m = 2 - j
xc = np.array([sum(x[i] * y[i + m] for i in range(N) if 0 <= i + m < N) for m in range(-2, 3)])
print("\n[4] Gated cell, uniform W: I_b[j] equals xcorr(x,y) at lag 2-j:",
      np.allclose(Ib, xc[::-1]))
full = np.correlate(y, x, mode="full")         # lags -4..4
print("   lags available in hexagon: -2..2 of full range -4..4")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
h = np.sqrt(3) / 2
P = lambda i, j: np.array([i - 0.5 * j, h * j])      # site (i,j); a down-right, c up-right
js = np.array([-0.6, 4.6])
for j in range(N):
    ax[0].plot([-2.6, 4.6], [h * j] * 2, color="gold", lw=2, alpha=.6, zorder=0)
for i in range(N):
    ax[0].plot(i - 0.5 * js, h * js, color="tomato", lw=2, alpha=.5, zorder=0)
for k in range(N):
    ax[0].plot(k - 2 + 0.5 * js, h * js, color="limegreen", lw=2, alpha=.5, zorder=0)
for (i, j, k) in sites:
    p = P(i, j)
    ax[0].plot(*p, "ko", ms=5)
    ax[0].annotate(f"R{i}{j}", p, fontsize=7, ha="center", va="bottom", xytext=(0, 4),
                   textcoords="offset points")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("a (red), b (yellow), c (green); 19 triple sites, k = i - j + 2")

lags = np.arange(-4, 5)
ax[1].bar(lags, full, color="lightgray", label="full cross-correlation of x and y")
ax[1].plot(2 - np.arange(N), Ib, "ro", label="b-line currents, gated cells, W = 1")
ax[1].set_xlabel("lag m"); ax[1].set_ylabel("arb. units"); ax[1].legend()
ax[1].set_title("Gated tri-grid: b outputs = correlation of a and c inputs")
plt.tight_layout(); plt.savefig("trigrid_analysis.png", dpi=150)
print("\nsaved trigrid_analysis.png")
