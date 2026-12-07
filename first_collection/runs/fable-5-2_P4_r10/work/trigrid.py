"""Tri-grid sanity checks, using the wire labels from Rachel's drawing.

a-wires: i = 0..4 (red), b-wires: j = 0..4 (yellow, horizontal), c-wires: k = 0..4 (green)
R_ij sits where a_i crosses b_j.  Position: (i - j/2, j*sqrt(3)/2).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
H = N // 2  # = 2

# ---------- 1. geometry: which c-wire passes through R_ij? ----------
def c_of(i, j, N=N):
    k = i - j + N // 2
    return k if 0 <= k < N else None

triple = [(i, j, c_of(i, j)) for i in range(N) for j in range(N) if c_of(i, j) is not None]
orphans = [(i, j) for i in range(N) for j in range(N) if c_of(i, j) is None]
print("triple points:", len(triple), " a-b-only crossings:", len(orphans),
      ["R%d%d" % p for p in orphans])
# every pair of wires from different families meets in at most one triple point
for fam in [(0, 1), (0, 2), (1, 2)]:
    pairs = [(t[fam[0]], t[fam[1]]) for t in triple]
    assert len(pairs) == len(set(pairs))

# ---------- 2. passive (two-terminal) case: linear tripartite network ----------
# delta at every triple point: g_ab, g_bc, g_ca.  Float C, ground B, drive A.
Gab = np.zeros((N, N)); Gcb = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j] = rng.uniform(0.1, 1); Gcb[k, j] = rng.uniform(0.1, 1); Gca[k, i] = rng.uniform(0.1, 1)
# full nodal analysis: Laplacian over 3N wire nodes
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in triple:
    add(i, N + j, Gab[i, j]); add(2 * N + k, N + j, Gcb[k, j]); add(2 * N + k, i, Gca[k, i])
Va = rng.normal(size=N); Vb = np.zeros(N)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vc = np.linalg.solve(L[C, C], -(L[C, A] @ Va + L[C, B] @ Vb))        # KCL on floating C
Ib = -(L[B, A] @ Va + L[B, B] @ Vb + L[B, C] @ Vc)                   # current into grounded B
Dc = np.diag(Gca.sum(1) + Gcb.sum(1))
Ib_formula = (Gab.T + Gcb.T @ np.linalg.inv(Dc) @ Gca) @ Va
print("floating-layer (Schur) formula error:", np.abs(Ib - Ib_formula).max())
# superposition: output is linear in the drive no matter what
Va2 = rng.normal(size=N)
def Ib_of(Va):
    Vc = np.linalg.solve(L[C, C], -(L[C, A] @ Va)); return -(L[B, A] @ Va + L[B, C] @ Vc)
print("linearity check:", np.abs(Ib_of(Va + Va2) - Ib_of(Va) - Ib_of(Va2)).max())

# ---------- 3. gated (three-terminal) case: bilinear ----------
def trigrid_bilinear(a, b, W=None):
    """c_k = sum over triple points on c-wire k of W_ij * a_i * b_j."""
    N = len(a); c = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = i - j + N // 2
            if 0 <= k < N:
                c[k] += (1.0 if W is None else W[i, j]) * a[i] * b[j]
    return c

a = rng.normal(size=N); b = rng.normal(size=N)
c = trigrid_bilinear(a, b)
print("uniform weights == np.correlate(a, b, 'same'):", np.allclose(c, np.correlate(a, b, "same")))
print("b-wires relabelled in reverse == np.convolve(a, b, 'same'):",
      np.allclose(trigrid_bilinear(a, b[::-1]), np.convolve(a, b, "same")))
# one-hot on b => weighted shift of a
W = rng.uniform(0.1, 1, (N, N)); e = np.zeros(N); e[1] = 1
print("one-hot b_1 -> c =", np.round(trigrid_bilinear(a, e, W), 3),
      "\n   vs shifted w*a  =", np.round(np.array([W[k - H + 1, 1] * a[k - H + 1] if 0 <= k - H + 1 < N else 0 for k in range(N)]), 3))
# circular version: 2N-1 c-wires, tie k and k+N together
def full(a, b):
    N = len(a); c = np.zeros(2 * N - 1)
    for i in range(N):
        for j in range(N):
            c[i + j] += a[i] * b[j]
    return c
f = full(a, b); circ = f[:N].copy(); circ[:N - 1] += f[N:]
print("tied c-wires == circular convolution (FFT):",
      np.allclose(circ, np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)).real))

# ---------- 4. figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
s3 = np.sqrt(3) / 2
P = lambda i, j: np.array([i - j / 2, j * s3])
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
ext = 1.6
for i in range(N):   # a wires: direction (-1/2, s3) going up
    p0, p1 = P(i, 0), P(i, N - 1); d = (p1 - p0) / np.linalg.norm(p1 - p0)
    ax[0].plot(*zip(p0 - ext * d, p1 + ext * d), color="#e0566b", lw=2, zorder=1)
    ax[0].text(*(p1 + (ext + .25) * d), f"Va{i}", ha="center", color="#b0283f")
for j in range(N):   # b wires
    ax[0].plot([P(0, j)[0] - ext, P(N - 1, j)[0] + ext], [j * s3] * 2, color="#d9b400", lw=2, zorder=1)
    ax[0].text(P(N - 1, j)[0] + ext + .1, j * s3, f"Vb{j}", va="center", color="#8a7300")
d = np.array([.5, s3])
for k in range(N):   # c wires: i - j = k - H
    pts = [P(i, j) for i, j, kk in triple if kk == k]
    p0, p1 = min(pts, key=lambda p: p[1]), max(pts, key=lambda p: p[1])
    ax[0].plot(*zip(p0 - ext * d, p1 + ext * d), color=cols[k], lw=2.5, zorder=2)
    ax[0].text(*(p0 - (ext + .3) * d), f"Vc{k}", ha="center", color=cols[k])
for i, j, k in triple:
    ax[0].scatter(*P(i, j), s=330, color=cols[k], edgecolor="k", zorder=3)
    ax[0].text(*P(i, j), f"{i}{j}", ha="center", va="center", color="w", fontsize=8, zorder=4, weight="bold")
for i, j in orphans:
    ax[0].scatter(*P(i, j), s=330, color="white", edgecolor="grey", zorder=3)
    ax[0].text(*P(i, j), f"{i}{j}", ha="center", va="center", color="grey", fontsize=8, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("R$_{ij}$ coloured by the c-wire through it:  $k = i - j + 2$\n(white = a–b crossings no c-wire reaches)")

M = 41; x = np.arange(M)
tmpl = np.exp(-0.5 * ((x - M // 2) / 2.0) ** 2) * np.cos((x - M // 2) * 1.3)
sig = 0.25 * rng.normal(size=M); shift = 9
sig += np.roll(tmpl, shift) * (np.abs(x - M // 2 - shift) < 8)
out = trigrid_bilinear(sig, tmpl)
ax[1].plot(x - M // 2, sig, color="#e0566b", label="a-wires: noisy signal (template hidden at +9)")
ax[1].plot(x - M // 2, tmpl - 2.2, color="#d9b400", label="b-wires: template (offset)")
ax[1].plot(x - M // 2, out / np.abs(out).max() - 4.4, color="#31688e", lw=2, label="c-wire currents (normalised, offset)")
ax[1].plot(x - M // 2, np.correlate(sig, tmpl, "same") / np.abs(out).max() - 4.4, "k:", label="np.correlate(a, b, 'same')")
ax[1].axvline(shift, color="grey", lw=.8, ls="--")
ax[1].set_xlabel("wire index (centred) / lag"); ax[1].set_yticks([]); ax[1].legend(fontsize=8, loc="lower left")
ax[1].set_title("Gated tri-grid, N = 41: one settling step = full cross-correlation")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
print("argmax of c-wire current at lag", int(np.argmax(out)) - M // 2)
