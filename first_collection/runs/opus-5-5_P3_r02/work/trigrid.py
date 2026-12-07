"""Tri-grid (triangular 3-line-family) crossbar explorations for Rachel's sketch.
Indexing taken from the drawing: node R_ij = a_i ∩ b_j, and green line c_k passes
through it iff k = i - j + OFF (OFF=2 for the 5-line hexagon, OFF=N-1 for the full rhombus).
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5

def nodes(n_c, off):
    return [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < n_c]

hexa = nodes(5, 2)          # Rachel's drawing: 19 triple points
rhombus = nodes(2*N-1, N-1) # all 25 a-b crossings become triple points
print("triple points: hexagon =", len(hexa), " full rhombus =", len(rhombus))

# ---------- 1) Purely resistive: Delta of 3 conductances at each triple point ----------
def laplacian(nd, n_c):
    nA, nB, nC = N, N, n_c; n = nA + nB + nC
    L = np.zeros((n, n)); Gab = np.zeros((nA, nB)); Gac = np.zeros((nA, nC)); Gbc = np.zeros((nB, nC))
    for i, j, k in nd:
        g = rng.uniform(0.1, 1, 3)
        Gab[i, j] += g[0]; Gac[i, k] += g[1]; Gbc[j, k] += g[2]
        for (p, q, gg) in [(i, nA+j, g[0]), (i, nA+nB+k, g[1]), (nA+j, nA+nB+k, g[2])]:
            L[p, p] += gg; L[q, q] += gg; L[p, q] -= gg; L[q, p] -= gg
    return L, Gab, Gac, Gbc

L, Gab, Gac, Gbc = laplacian(hexa, 5)
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(5)])        # c lines held at virtual ground
I = L @ V
Ic = -I[10:]                                      # current flowing INTO c-line amplifiers
print("resistive: I_c == Gac^T Va + Gbc^T Vb ?", np.allclose(Ic, Gac.T @ Va + Gbc.T @ Vb))
print("  -> linear in inputs: just two banded MVMs summed. (No products of inputs.)")

# ---------- 2) Three-terminal (gated) device: b line = gate, current a -> c ----------
def gated_readout(nd, n_c, Va, Vb, g, Vbias=1.0, Vth=0.3):
    """Triode-region FET/memtransistor: I = g*(Vgate - Vth)*Vds, Vds = Va (c at virtual gnd)."""
    Ic = np.zeros(n_c)
    for i, j, k in nd:
        Ic[k] += g[i, j] * (Vbias + Vb[j] - Vth) * Va[i]
    return Ic

def correlation_engine(nd, n_c, x, y, g):
    on = gated_readout(nd, n_c, x, y, g)
    ref = gated_readout(nd, n_c, x, np.zeros_like(y), g)  # reference pass removes linear term
    return on - ref

x, y = rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
full = correlation_engine(rhombus, 2*N-1, x, y, ones)
# c_k collects sum_j x[j+k-(N-1)] * y[j]  == cross-correlation of x with y
ref = np.correlate(x, y, mode='full')
print("gated, uniform g, full rhombus == np.correlate(x,y,'full') ?", np.allclose(full, ref))
hx = correlation_engine(hexa, 5, x, y, ones)
print("gated, Rachel's hexagon == central 5 lags (-2..2) ?", np.allclose(hx, ref[2:7]))

# polynomial multiplication: reverse the b-input order -> convolution
p, q = np.array([1, 2, 0, -1, 3.]), np.array([2, -1, 1, 0, 1.])
conv = correlation_engine(rhombus, 2*N-1, p, q[::-1], ones)
print("poly product coeffs:", conv, " numpy:", np.convolve(p, q), np.allclose(conv, np.convolve(p, q)))

# programmed g -> sparse 3-tensor T_ijk = g_ij * delta(k, i-j+off)
gW = rng.uniform(0, 1, (N, N))
out = correlation_engine(rhombus, 2*N-1, x, y, gW)
T = np.zeros((N, N, 2*N-1))
for i, j, k in rhombus: T[i, j, k] = gW[i, j]
print("programmed g == einsum('ijk,i,j->k', T, x, y) ?", np.allclose(out, np.einsum('ijk,i,j->k', T, x, y)))

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
pos = lambda i, j: (i - 0.5*j, j*np.sqrt(3)/2)
a0 = ax[0]
for i in range(N):
    a0.plot(*zip(pos(i, -0.4), pos(i, N-0.6)), color='tomato', lw=2)
for j in range(N):
    a0.plot(*zip(pos(-0.6+0.5*j - 0.0, j) if False else (pos(0, j)[0]-0.6, pos(0, j)[1]), (pos(N-1, j)[0]+0.6, pos(N-1, j)[1])), color='gold', lw=2)
for k in range(5):
    d = k - 2
    js = [j for j in range(N) if 0 <= j + d < N]
    a0.plot(*zip(pos(js[0]+d-0.4, js[0]-0.4), pos(js[-1]+d+0.4, js[-1]+0.4)), color='limegreen', lw=2)
for i in range(N):
    for j in range(N):
        k = i - j + 2; tri = 0 <= k < 5
        a0.plot(*pos(i, j), 'o', ms=13 if tri else 8, color=plt.cm.viridis(k/4) if tri else 'lightgray', mec='k')
        a0.text(*pos(i, j), f"{i}{j}", ha='center', va='center', fontsize=6, color='w' if tri else 'k')
a0.set_title("Rachel's tri-grid: node R_ij, green line k = i - j + 2\n19 triple points (colored), 6 a-b-only corners (gray)")
a0.set_aspect('equal'); a0.axis('off')

for nm, M, col in [("G_ab", Gab, 'Reds'), ("G_ac", Gac, 'Greens'), ("G_bc", Gbc, 'Blues')]:
    pass
im = np.block([[Gab, np.zeros((5,1)), Gac, np.zeros((5,1)), Gbc]])
ax[1].imshow(im > 0, cmap='Greys')
ax[1].set_title("Resistive Δ version: the three pairwise\nconductance blocks G_ab | G_ac | G_bc (all banded)")
ax[1].set_xticks([2, 8, 14]); ax[1].set_xticklabels(["a×b", "a×c", "b×c"]); ax[1].set_yticks([])

lags = np.arange(-(N-1), N)
ax[2].bar(lags-0.2, ref, 0.4, label='np.correlate(x, y)')
ax[2].bar(lags+0.2, full, 0.4, label='gated tri-grid c-line currents')
ax[2].axvspan(-2.5, 2.5, color='orange', alpha=0.15, label="lags your 5 green lines cover")
ax[2].set_xlabel("c-line (lag)"); ax[2].legend(fontsize=8)
ax[2].set_title("Gated (3-terminal) version: one-shot\ncross-correlation of two input vectors")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
