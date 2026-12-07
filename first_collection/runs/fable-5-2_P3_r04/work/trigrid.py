"""
Tri-grid crossbar playground (Rachel's 5+5+5 wire drawing).

Wire families:  a_i (red), b_j (yellow), c_k (green), i,j,k in 0..4
Geometry read off the sketch: c_0 passes through R02, R13, R24 and
c_4 through R20, R31, R42  ->  triple point rule  k = i - j + 2.

Checks:
 1. Count triple points vs. plain a-b crossings.
 2. Linear 2-terminal memristors (a-b, b-c, a-c) with the b layer FLOATING:
    full nodal solve vs. Kron-reduction formula
        G_eff = G_ac + G_ab D^-1 G_bc
 3. Multiplying 3-terminal devices (triode-FET-like): c-lines read out the
    cross-correlation of the two live input vectors; reversing the b wire
    order turns it into convolution (polynomial multiplication).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = (N - 1) // 2
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- 1. geometry
triples = [(i, j, i - j + OFF) for i in range(N) for j in range(N)
           if 0 <= i - j + OFF < N]
ab_only = [(i, j) for i in range(N) for j in range(N)
           if not 0 <= i - j + OFF < N]
print(f"a-b crossings: {N*N},  triple points: {len(triples)},  a-b only: {ab_only}")

# ------------------------------------------- 2. linear devices, floating b layer
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triples:                      # a 'delta' of 3 memristors per node
    Gab[i, j] = rng.uniform(0.1, 1.0)
    Gbc[j, k] = rng.uniform(0.1, 1.0)
    Gac[i, k] = rng.uniform(0.1, 1.0)

Va = rng.uniform(-1, 1, N)
# brute-force nodal analysis: unknowns = floating b voltages; c at virtual ground
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))        # total conductance on each b wire
Vb_float = np.linalg.solve(D, Gab.T @ Va)             # KCL on each b wire
Ic_nodal = Gac.T @ Va + Gbc.T @ Vb_float              # current into grounded c wires
G_eff = Gac + Gab @ np.linalg.inv(D) @ Gbc            # Kron reduction / Schur complement
print("floating-b nodal solve == Kron formula:", np.allclose(Ic_nodal, G_eff.T @ Va))
P = np.linalg.inv(D) @ Gab.T
print("b-wire voltages are convex-ish averages (row sums of D^-1 Gab^T <= 1):",
      np.round(P.sum(axis=1), 3))

# --------------------------------------- 3. multiplying devices -> correlation
def triode_readout(Va, Vb, W, beta=1.0, VT=0.3):
    """gate = a_i, drain = b_j, source = c_k (virtual ground).
    I = beta*W*[(Vg - VT)*Vd - Vd^2/2]   (triode region, long-channel model)"""
    Ic = np.zeros(N)
    for i, j, k in triples:
        Ic[k] += beta * W[i, j] * ((Va[i] - VT) * Vb[j] - Vb[j] ** 2 / 2)
    return Ic

Va = rng.uniform(-1, 1, N); Vb = rng.uniform(-1, 1, N)
W1 = np.ones((N, N))
raw = triode_readout(Va, Vb, W1)
diff = (triode_readout(Va, Vb, W1) - triode_readout(-Va, Vb, W1)) / 2   # differential read
corr = np.correlate(Va, Vb, mode="full")[N - 1 - OFF: N - 1 + OFF + 1]  # lags -2..2
print("raw single-ended read == correlation?      ", np.allclose(raw, corr))
print("differential read    == cross-correlation? ", np.allclose(diff, corr))

# reverse the b wire order  ->  k = i + j - 2  ->  convolution / polynomial product
conv_dev = np.zeros(N)
for i, j, k in triples:
    conv_dev[k] += Va[i] * Vb[::-1][j]
# device (i, j) now holds Va[i]*Vb[N-1-j]; i - j + OFF = k  <=> i + j' = k + N-1-OFF
conv_ref = np.convolve(Va, Vb)[N - 1 - OFF: N - 1 + OFF + 1]
print("b reversed           == middle coeffs of polynomial product?", np.allclose(conv_dev, conv_ref))

# weighted version: I_c[k] = sum_ij W_ij Va_i Vb_j delta(k, i-j+2)  (masked bilinear form)
W = rng.uniform(0, 1, (N, N))
T = np.zeros((N, N, N))
for i, j, k in triples:
    T[i, j, k] = W[i, j]
print("nonzeros in the 5x5x5 tensor the planar tri-grid can address:",
      int((T != 0).sum()), "of", N ** 3)

# ----------------------------------------------------------------- figure
e1 = np.array([1.0, 0.0]); e2 = np.array([-0.5, np.sqrt(3) / 2])
pos = lambda i, j: i * e1 + j * e2
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
A = ax[0]
ext = 1.6
for i in range(N):
    p, q = pos(i, -ext), pos(i, N - 1 + ext)
    A.plot(*zip(p, q), color="#e8566a", lw=2, zorder=1); A.text(*q, f"a{i}", color="#b02a40", ha="right", va="bottom")
for j in range(N):
    p, q = pos(-ext, j), pos(N - 1 + ext, j)
    A.plot(*zip(p, q), color="#d9b800", lw=2, zorder=1); A.text(*q, f" b{j}", color="#8a7400", va="center")
for k in range(N):
    # c_k: points with i - j = k - OFF, direction e1 + e2
    base = pos(k - OFF, 0) if k >= OFF else pos(0, OFF - k)
    d = e1 + e2
    n_on = N - abs(k - OFF)
    p, q = base - ext * d, base + (n_on - 1 + ext) * d
    A.plot(*zip(p, q), color="#3fae4a", lw=2, zorder=1); A.text(*p, f"c{k}", color="#1f7a2a", ha="right", va="top")
cm = plt.get_cmap("viridis")
for i, j, k in triples:
    x, y = pos(i, j)
    A.scatter(x, y, s=330, color=cm(k / (N - 1)), edgecolor="k", zorder=3)
    A.text(x, y, f"{i}{j}", ha="center", va="center", color="w" if k < 3 else "k", fontsize=9, zorder=4)
for i, j in ab_only:
    x, y = pos(i, j)
    A.scatter(x, y, s=330, facecolor="white", edgecolor="gray", ls="--", zorder=3)
    A.text(x, y, f"{i}{j}", ha="center", va="center", color="gray", fontsize=9, zorder=4)
A.set_aspect("equal"); A.axis("off")
A.set_title("Triple points R_ij coloured by which c-wire they sit on:  k = i − j + 2\n"
            "(dashed = a-b crossings with no c-wire)", fontsize=10)

B = ax[1]
x = np.arange(N); w = 0.27
B.bar(x - w, raw, w, label="single-ended read (triode FET model)", color="#bbbbbb")
B.bar(x, diff, w, label="differential read  [I(+Va) − I(−Va)]/2", color="#3fae4a")
B.bar(x + w, corr, w, label="np.correlate(Va, Vb), lags −2…+2", color="#5b4ea8")
B.set_xticks(x); B.set_xticklabels([f"c{k}" for k in x]); B.axhline(0, color="k", lw=0.6)
B.set_ylabel("current into c-wire (arb. units)")
B.set_title("Multiplying 3-terminal devices: c-wires read out\nthe cross-correlation of two live voltage vectors", fontsize=10)
B.legend(fontsize=8)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
