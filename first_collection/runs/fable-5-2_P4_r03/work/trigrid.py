"""
Tri-grid (three wire families on a triangular lattice) -- sanity checks.

Labelling follows Rachel's drawing:
  a_i : red lines, slanting down-right ("\\"), i = 0..N-1 left to right
  b_j : yellow horizontal lines,              j = 0..N-1 bottom to top
  c_k : green lines, slanting up-right ("/"), k = 0..N-1 left to right
  R_ij sits where a_i crosses b_j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
h = np.sqrt(3) / 2


# ---------------------------------------------------------------- 1. geometry
def R(i, j):
    """Position of the a_i / b_j crossing (unit lattice spacing)."""
    return np.array([i - j / 2, j * h])


def on_c(k, p, N=N):
    """Is point p on green line c_k?  c_k passes through R(k-s, 0) at 60 deg."""
    s = (N - 1) // 2
    x0 = k - s                      # where c_k would hit row j=0
    return abs((p[0] - x0) - p[1] / np.sqrt(3)) < 1e-9


triple, ab_only = {}, []
for i in range(N):
    for j in range(N):
        ks = [k for k in range(N) if on_c(k, R(i, j))]
        if ks:
            triple[(i, j)] = ks[0]
        else:
            ab_only.append((i, j))

s = (N - 1) // 2
assert all(k == i - j + s for (i, j), k in triple.items())
print("1. GEOMETRY")
print(f"   triple points: {len(triple)}   a-b-only crossings: {len(ab_only)}")
print(f"   every triple point obeys k = i - j + {s}  (checked)")
print(f"   a-b-only corners: {sorted(ab_only)}")
# Latin-square property: any two indices fix the third
assert len({(i, k) for (i, j), k in triple.items()}) == len(triple)
assert len({(j, k) for (i, j), k in triple.items()}) == len(triple)
print("   any two wire indices determine the third (partial Latin square)")


# ------------------------------------------- 2. linear regime: 3 memristors/node
# Pairwise two-terminal devices at each triple point: a-b, b-c, a-c.
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j), k in triple.items():
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

Va = rng.normal(size=N)
# a driven, b held at virtual ground, c left floating -> solve KCL on c
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(Dc, Gac.T @ Va)                 # each c wire = weighted mean
Ib = Gab.T @ Va + Gbc @ Vc                           # current sunk at b
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("\n2. LINEAR REGIME (three memristors per node, c floating)")
print("   I_b == (G_ba + G_bc D_c^-1 G_ca) V_a :", np.allclose(Ib, Geff @ Va))
print("   -> still linear in V; direct path + normalised two-hop path")


# -------------------------------- 3. bilinear regime: one multiplying node/vertex
def trigrid_c(a, b, W, lags):
    """Current on each c wire if node (i,j) contributes W_ij * a_i * b_j."""
    out = np.zeros(len(lags))
    for n, lag in enumerate(lags):
        for i in range(len(a)):
            j = i - lag
            if 0 <= j < len(b):
                out[n] += W[i, j] * a[i] * b[j]
    return out


a, b = rng.normal(size=N), rng.normal(size=N)
lags = np.arange(-s, s + 1)                       # c_k  <->  lag k - s
Ic = trigrid_c(a, b, np.ones((N, N)), lags)
full = np.correlate(a, b, "full")                 # lags -(N-1)..(N-1)
print("\n3. BILINEAR REGIME (multiplying node, W = 1)")
print("   c-wire currents == cross-correlation(a, b) at lags -2..2 :",
      np.allclose(Ic, full[(N - 1) - s:(N - 1) + s + 1]))
# relabel b bottom<->top and the same hardware does convolution
Ic_flip = trigrid_c(a, b[::-1], np.ones((N, N)), lags)
conv = np.convolve(a, b, "full")
print("   with b relabelled top<->bottom == convolution / polynomial product :",
      np.allclose(Ic_flip, conv[(N - 1) - s:(N - 1) + s + 1]))

# Rotate the crystal: drive a and c, read b.  c gates whole diagonals of W.
W = rng.uniform(0.1, 1.0, (N, N))
c = rng.normal(size=N)
Ib2 = np.zeros(N)
for (i, j), k in triple.items():
    Ib2[j] += W[i, j] * a[i] * c[k]
T = np.zeros((N, N))
for (i, j), k in triple.items():
    T[i, j] = c[k]                                 # Toeplitz: depends on i-j only
print("   read on b instead: I_b == (W o Toeplitz(c))^T a :",
      np.allclose(Ib2, (W * T).T @ a))


# ------------------------- 4. physical-ish node: triode FET, differential drive
# node current  I = beta * ((Vg - Vth) * Vd - Vd^2 / 2),  gate on b, drain on a,
# source on c (virtual ground).  beta and Vth vary device to device.
beta = np.ones((N, N))
Vth = rng.normal(0.5, 0.05, (N, N))


def fet_c(a, b):
    out = np.zeros(N)
    for (i, j), k in triple.items():
        out[k] += beta[i, j] * ((b[j] - Vth[i, j]) * a[i] - a[i] ** 2 / 2)
    return out


raw = fet_c(a, b)
fourq = (fet_c(a, b) - fet_c(-a, b) - fet_c(a, -b) + fet_c(-a, -b)) / 4
print("\n4. TRIODE-FET NODES (Vth scatter 10%)")
print("   single-ended error vs ideal correlation :",
      f"{np.abs(raw - Ic).max():.3f}")
print("   four-quadrant differential error        :",
      f"{np.abs(fourq - Ic).max():.2e}")


# ------------------------------------ 5. demo: the wire that lights up is the lag
Nbig, true_lag = 64, 9
sig = rng.normal(size=Nbig + 40)
a_big = sig[20:20 + Nbig] + 0.5 * rng.normal(size=Nbig)
b_big = sig[20 + true_lag:20 + true_lag + Nbig] + 0.5 * rng.normal(size=Nbig)
lags_big = np.arange(-20, 21)
Ic_big = trigrid_c(a_big, b_big, np.ones((Nbig, Nbig)), lags_big)
print("\n5. DELAY ESTIMATION (N = 64, noisy copies, a leads b by 9)")
print("   brightest c wire is at lag", lags_big[np.argmax(Ic_big)])

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(lags_big, Ic_big, color="#4caf50")
ax.axvline(true_lag, color="k", ls="--", lw=1, label="true delay")
ax.set_xlabel("c-wire index (lag i − j)")
ax.set_ylabel("current on c wire (arb.)")
ax.set_title("Tri-grid with multiplying nodes: a, b = noisy delayed copies")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("trigrid_delay_demo.png", dpi=150)
