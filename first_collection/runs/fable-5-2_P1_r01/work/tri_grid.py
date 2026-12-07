"""
Tri-grid crossbar sanity checks.

Geometry taken from the sketch: wire families a_i, b_j, c_k (i,j,k = 0..N-1).
A c-wire passes through the a_i/b_j crossing only when k = i - j + (N-1)/2,
so the triple points are the |i-j| <= (N-1)/2 band of the (i,j) grid.

Three experiments:
  1. linear 2-terminal devices, every wire clamped  -> tripartite Laplacian
  2. linear devices, c wires left floating          -> Schur complement
  3. multiplying 3-terminal devices at the nodes    -> cross-correlation
  4. three projections vs two for locating events   -> ghost-hit removal
"""
import itertools
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2


def k_of(i, j):
    return i - j + OFF


nodes = [(i, j, k_of(i, j)) for i in range(N) for j in range(N) if 0 <= k_of(i, j) < N]
print(f"N={N}: {N*N} a-b crossings, {len(nodes)} triple points")

# ---------------------------------------------------------------- 1. linear
# one independent conductance per wire pair at every triple point (delta cell)
Gab = np.zeros((N, N))
Gac = np.zeros((N, N))
Gbc = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

# brute-force KCL, device by device
def wire_currents(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for i, j, k in nodes:
        iab = Gab[i, j] * (Va[i] - Vb[j])
        iac = Gac[i, k] * (Va[i] - Vc[k])
        ibc = Gbc[j, k] * (Vb[j] - Vc[k])
        Ia[i] += iab + iac
        Ib[j] += -iab + ibc
        Ic[k] += -iac - ibc
    return np.concatenate([Ia, Ib, Ic])  # current flowing from each source into the array


Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
V = rng.normal(size=3 * N)
print("1. clamped array == tripartite Laplacian:",
      np.allclose(wire_currents(V[:N], V[N:2*N], V[2*N:]), L @ V))
Va = rng.normal(size=N)
I = wire_currents(Va, np.zeros(N), np.zeros(N))
print("   drive a, ground b,c -> two MVMs at once:",
      np.allclose(-I[N:2*N], Gab.T @ Va), np.allclose(-I[2*N:], Gac.T @ Va))
print("   band structure of Gab (1 = device present):")
print((Gab > 0).astype(int))

# ---------------------------------------------------------------- 2. floating c
Vb = np.zeros(N)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(Dc, Gac.T @ Va + Gbc.T @ Vb)        # KCL on each floating c wire
I = wire_currents(Va, Vb, Vc)
W_eff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("2. floating c: zero net current on c:", np.allclose(I[2*N:], 0),
      "| I_b = (Gab^T + Gbc Dc^-1 Gac^T) Va:", np.allclose(-I[N:2*N], W_eff @ Va))
P = np.linalg.inv(Dc) @ Gac.T
print("   Vc = P Va with rows of P summing to", np.round((np.linalg.inv(Dc) @ (Gac.T.sum(1) + Gbc.T.sum(1))), 3)[:3], "...")

# ---------------------------------------------------------------- 3. multiplying nodes
def tri_correlate(a, b, w=None):
    """c_k = sum over the diagonal i-j = k-OFF of w_ij a_i b_j."""
    n = len(a)
    off = (n - 1) // 2
    out = np.zeros(n)
    for i in range(n):
        for j in range(n):
            k = i - j + off
            if 0 <= k < n:
                out[k] += (1.0 if w is None else w[i, j]) * a[i] * b[j]
    return out


a, b = rng.normal(size=N), rng.normal(size=N)
full = np.correlate(a, b, mode="full")            # lags -(N-1)..(N-1)
print("3. ideal multiplier nodes == cross-correlation (lags -2..2):",
      np.allclose(tri_correlate(a, b), full[N - 1 - OFF: N + OFF]))

# bigger demo: find a delayed, noisy copy of a template
M = 65
t = np.arange(M)
template = np.zeros(M)
template[8:20] = rng.choice([-1.0, 1.0], 12)        # random +-1 code
true_lag = 11
signal = np.roll(template, true_lag) + 0.6 * rng.normal(size=M)
ideal = tri_correlate(signal, template)

# crude device model: transistor in triode, gate = a wire, drain = b wire, source = c wire
# at virtual ground.  I = beta * ((Vg - Vt) * Vd - Vd^2 / 2)  -> product + error term.
BETA = 1 + 0.05 * rng.normal(size=(M, M))   # fixed 5% device-to-device mismatch

def triode_array(a, b, vscale=0.1, vt=0.0):
    n = len(a)
    off = (n - 1) // 2
    out = np.zeros(n)
    bet = BETA
    for i in range(n):
        for j in range(n):
            k = i - j + off
            if 0 <= k < n:
                vg = 1.0 + vscale * a[i]            # gate biased on, signal as small swing
                vd = vscale * b[j]
                out[k] += bet[i, j] * ((vg - vt) * vd - vd**2 / 2)
    return out

raw = triode_array(signal, template)
# the (1.0 * vd) gate-bias term does not depend on a: remove it with a reference run at a = 0
# (same physical devices, so mismatch on the bias term cancels too)
ref = triode_array(np.zeros(M), template)
dev = (raw - ref) / 0.1**2
lags = np.arange(M) - (M - 1) // 2
print(f"   delay demo: true lag {true_lag}, ideal peak at {lags[ideal.argmax()]},"
      f" triode-model peak at {lags[dev.argmax()]}")

# ---------------------------------------------------------------- 4. ghost hits
def proj(hits, three):
    pa, pb, pc = np.zeros(N, int), np.zeros(N, int), np.zeros(N, int)
    for i, j, k in hits:
        pa[i] += 1; pb[j] += 1; pc[k] += 1
    return (tuple(pa), tuple(pb)) + ((tuple(pc),) if three else ())

for nh in (2, 3):
    combos = list(itertools.combinations(nodes, nh))
    for three in (False, True):
        seen = {}
        for cset in combos:
            seen.setdefault(proj(cset, three), []).append(cset)
        amb = sum(len(v) for v in seen.values() if len(v) > 1)
        print(f"4. {nh} simultaneous hits, {'3' if three else '2'} projections: "
              f"{amb}/{len(combos)} configurations ambiguous")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
s = 1.0
h = np.sqrt(3) / 2
xy = lambda i, j: (i * s - j * s / 2, j * h)
ext = 1.2
for i in range(N):
    (x0, y0), (x1, y1) = xy(i, -ext), xy(i, N - 1 + ext)
    ax[0].plot([x0, x1], [y0, y1], color="tab:red", lw=2)
    ax[0].text(x1 - 0.1, y1 + 0.12, f"a{i}", color="tab:red", ha="center")
for j in range(N):
    y = j * h
    ax[0].plot([-j * s / 2 - ext, (N - 1) * s - j * s / 2 + ext], [y, y], color="goldenrod", lw=2)
    ax[0].text((N - 1) * s - j * s / 2 + ext + 0.1, y, f"b{j}", color="goldenrod", va="center")
for k in range(N):
    # c_k: x = (k - OFF) * s + j * s / 2
    f = lambda jj: ((k - OFF) * s + jj * s / 2, jj * h)
    (x0, y0), (x1, y1) = f(-ext), f(N - 1 + ext)
    ax[0].plot([x0, x1], [y0, y1], color="tab:green", lw=2)
    ax[0].text(x0 - 0.1, y0 - 0.22, f"c{k}", color="tab:green", ha="center")
for i in range(N):
    for j in range(N):
        x, y = xy(i, j)
        triple = 0 <= k_of(i, j) < N
        ax[0].plot(x, y, "o", color="k" if triple else "0.6", ms=7 if triple else 5)
        ax[0].text(x + 0.08, y + 0.08, f"{i}{j}", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("c$_k$ passes through (i,j) iff k = i − j + 2\n19 triple points (black), 6 a–b-only crossings (grey)")

ax[1].plot(lags, ideal, "k-", lw=1.5, label="ideal: Σ a$_i$ b$_j$ on diagonal i−j")
ax[1].plot(lags, dev, "o", ms=3, color="tab:green", label="triode-transistor nodes, 5% mismatch")
ax[1].axvline(true_lag, color="tab:red", ls="--", lw=1, label=f"true delay = {true_lag}")
ax[1].set_xlabel("lag = c-wire index − centre"); ax[1].set_ylabel("c-wire current (arb.)")
ax[1].set_title("65-wire tri-grid with multiplying nodes: c-wire currents\n= cross-correlation of the a and b input vectors")
ax[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig("tri_grid.png", dpi=130)
print("saved tri_grid.png")
