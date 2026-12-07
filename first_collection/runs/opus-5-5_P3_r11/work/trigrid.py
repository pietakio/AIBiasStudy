import numpy as np
rng = np.random.default_rng(0)
N = 5
# Rachel's sketch: node R_ij sits on a_i, b_j; the c-line through it is k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), "of", N*N, "a-b crossings")

# (1) PASSIVE: delta of 3 memristors per node, b-lines at virtual ground
gab, gcb = rng.uniform(0.1, 1, (2, len(nodes)))
def passive(Va, Vc):
    Ib = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ib[j] += gab[n]*Va[i] + gcb[n]*Vc[k]
    return Ib
x, y = rng.normal(size=(2, N))
print("passive superposition holds:",
      np.allclose(passive(x, y), passive(x, 0*y) + passive(0*x, y)))

# (2) GATED: 3-terminal cell, conductance g_ij * Vc_k (linear-region memtransistor idealization)
W = np.ones(len(nodes))
def gated(Va, Vc, W=W):
    Ib = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ib[j] += W[n] * Vc[k] * Va[i]
    return Ib
signal, kernel = rng.normal(size=(2, N))
out = gated(signal, kernel)
# reference: z_j = sum_m kernel[m] * signal[j + m - 2]  (zero padded correlation)
ref = np.correlate(np.pad(signal, 2), kernel, mode="valid")
print("gated tri-grid output:", np.round(out, 4))
print("np.correlate reference:", np.round(ref, 4))
print("matches 'same' correlation:", np.allclose(out, ref))
print("bilinear (scales with both inputs):",
      np.allclose(gated(2*signal, 3*kernel), 6*out))
