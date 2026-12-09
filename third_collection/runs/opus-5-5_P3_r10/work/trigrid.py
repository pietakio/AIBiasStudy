import numpy as np
N = 5
# Junction R_ij = a_i ∩ b_j ; c-line through it: k = i - j + 2 (read off the drawing)
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(pts))
print("as a slice of the cube, i + (4-j) + (4-k) =", {i + (4-j) + (4-k) for i, j, k in pts})

rng = np.random.default_rng(0)
x = rng.normal(size=N)   # voltages on a-lines (signal)
z = rng.normal(size=N)   # voltages on c-lines (gates = live kernel)
d = rng.normal(size=N)   # values on b-lines (for the backward passes)

# Gated junction: current a->b  ∝ x_i * z_k   (weights w_ij = 1)
fwd  = np.zeros(N); bwd = np.zeros(N); kgr = np.zeros(N)
for i, j, k in pts:
    fwd[j] += x[i] * z[k]   # read on b-lines
    bwd[i] += d[j] * z[k]   # read on a-lines
    kgr[k] += x[i] * d[j]   # summed along c-lines
# references: zero-padded sliding window, 5 taps centred
xp = np.pad(x, 2); dp = np.pad(d, 2)
ref_fwd = np.array([sum(xp[j + m] * z[m] for m in range(N)) for j in range(N)])
ref_bwd = np.array([sum(dp[i - m + 4] * z[m] for m in range(N)) for i in range(N)])
ref_kgr = np.array([sum(xp[j + m] * d[j] for j in range(N)) for m in range(N)])
print("forward = sliding correlation x⋆z :", np.allclose(fwd, ref_fwd))
print("a-read  = transposed conv         :", np.allclose(bwd, ref_bwd))
print("c-sum   = kernel gradient         :", np.allclose(kgr, ref_kgr))
