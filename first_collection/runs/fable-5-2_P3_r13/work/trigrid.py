"""Tri-grid (three wire families, triangular lattice) sanity checks.
Labelling follows Rachel's sketch: node R_ij sits on a_i and b_j, and the
c-line through it is fixed by geometry: k = i - j + 2 (5-5-5 hexagon, 19 nodes)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points in 5-5-5 hexagon:", len(nodes))

# --- geometric fact: any two lines meet at most once -> no two cells share 2 lines
share2 = 0
for p in nodes:
    for q in nodes:
        if p != q and sum(x == y for x, y in zip(p, q)) >= 2:
            share2 += 1
print("pairs of distinct cells sharing >=2 lines:", share2)

# ---------- Case 1: two-terminal (linear) devices, a 'delta' at each node ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)

# full 15-terminal Laplacian, ordering [a | b | c]
L = np.zeros((3*N, 3*N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in nodes:
    add(i, N+j, Gab[i, j]); add(N+j, 2*N+k, Gbc[j, k]); add(i, 2*N+k, Gac[i, k])

Va = rng.uniform(-1, 1, N)
# (1a) b and c both held at virtual ground: plain MVMs
V = np.concatenate([Va, np.zeros(2*N)])
I = L @ V                       # current flowing INTO network at each terminal
print("1a  b-currents == Gab^T Va :", np.allclose(-I[N:2*N], Gab.T @ Va))
print("1a  c-currents == Gac^T Va :", np.allclose(-I[2*N:], Gac.T @ Va))

# (1b) c floats (no net current), b at virtual ground
Lcc = L[2*N:, 2*N:]; Lca = L[2*N:, :N]
Vc = np.linalg.solve(Lcc, -Lca @ Va)
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = -(L @ V)[N:2*N]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("1b  floating-c: Ib == (Gab^T + Gbc Dc^-1 Gac^T) Va :", np.allclose(Ib, Geff @ Va))
print("1b  floating c voltages are weighted averages:",
      np.allclose(Vc, (Gac.T @ Va) / np.diag(Dc)))

# ---------- Case 2: three-terminal multiplicative devices ----------
a = rng.uniform(-1, 1, N); b = rng.uniform(-1, 1, N)
y = np.zeros(N)
for i, j, k in nodes:
    y[k] += a[i] * b[j]          # uniform weights
ref = np.correlate(a, b, mode="full")[N-1-2:N-1+3]   # lags -2..+2
print("2   uniform gated tri-grid == cross-correlation(a,b), lags -2..2 :", np.allclose(y, ref))

# bigger demo: find a buried, delayed template; ideal multiplier vs triode-FET model
M = 64
tmpl = rng.choice([-1.0, 1.0], M) * np.hanning(M)
true_lag = 11
sig = np.roll(tmpl, true_lag) + 0.8 * rng.normal(size=M)
lags = np.arange(-M//2, M//2)
def trigrid(sig, tmpl, model):
    out = np.zeros(len(lags))
    for i in range(M):
        for j in range(M):
            k = i - j
            if -M//2 <= k < M//2:
                out[k + M//2] += model(sig[i], tmpl[j])
    return out
ideal = trigrid(sig, tmpl, lambda v, g: v * g)
# triode FET: I = K[(Vg - Vth) Vd - Vd^2/2]; signal on drain (scaled small), template on gate overdrive.
# gate overdrive must be >= 0, so template is offset (single-ended) -> adds a term prop. to sum(sig)
vs, off = 0.1, 1.5
def fet(v, g):
    vd = vs * v; vov = g + off
    return (vov * vd - 0.5 * vd**2 * np.sign(vd)) / vs   # symmetric-device approx for vd<0
real = trigrid(sig, tmpl, fet)
print("demo: true lag", true_lag, "| ideal peak at", lags[ideal.argmax()], "| FET-model peak at", lags[real.argmax()])

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].plot(sig, label="signal on a-lines (noisy, delayed)"); ax[0].plot(tmpl, label="template on b-lines")
ax[0].set_title("inputs"); ax[0].set_xlabel("line index"); ax[0].legend(fontsize=8)
ax[1].plot(lags, ideal, label="ideal multiplier cells")
ax[1].plot(lags, real, "--", label="triode-FET cells (offset gate, no correction)")
ax[1].axvline(true_lag, color="k", lw=0.6, ls=":")
ax[1].set_title("currents on c-lines = cross-correlation"); ax[1].set_xlabel("c-line index (lag = i - j)")
ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("trigrid_correlator.png", dpi=130)
