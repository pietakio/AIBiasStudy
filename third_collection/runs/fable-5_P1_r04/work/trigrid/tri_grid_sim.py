import numpy as np
rng = np.random.default_rng(42)

# ---------- Mode 2: floating third layer = Schur complement ----------
N, M = 6, 3            # 6 a-lines / b-lines, only 3 floating c-lines (bottleneck)
Gab = rng.uniform(0.1, 1.0, (N, N))   # a_i -- b_j devices
Gac = rng.uniform(0.1, 1.0, (N, M))   # a_i -- c_k devices
Gcb = rng.uniform(0.1, 1.0, (M, N))   # c_k -- b_j devices
Va  = rng.uniform(-1, 1, N)

# Full KCL solve: unknowns are floating c-line voltages; b at virtual ground (0 V)
# KCL at c_k: sum_i Gac[i,k](Va_i - Vc_k) - sum_j Gcb[k,j](Vc_k - 0) = 0
d  = Gac.sum(axis=0) + Gcb.sum(axis=1)          # diagonal (no c-c coupling)
Vc = (Gac.T @ Va) / d
Ib_direct = Gab.T @ Va + Gcb.T @ Vc             # current into each virtual-ground b_j

# Claimed closed form: I_b = (A + B D^-1 C) Va
A, B, C = Gab.T, Gcb.T, Gac.T
Ib_formula = (A + B @ np.diag(1/d) @ C) @ Va

print("Mode 2: floating-layer tri-grid")
print("  max |direct KCL - formula| =", np.abs(Ib_direct - Ib_formula).max())
print("  rank of correction term B D^-1 C =",
      np.linalg.matrix_rank(B @ np.diag(1/d) @ C), f"(M = {M})")

# ---------- Mode 3: gated triple junctions = programmable convolution ----------
N = 5
Va = rng.uniform(-1, 1, N)
Vb = rng.uniform(-1, 1, N)
w  = np.ones((N, N))                            # unit weights -> pure convolution

# geometry: node (i,j) injects w_ij * Va_i * Vb_j onto diagonal line k = i+j
Ic = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        Ic[i + j] += w[i, j] * Va[i] * Vb[j]

print("\nMode 3: gated tri-grid vs numpy convolution")
print("  max |I_c - convolve(Va,Vb)| =", np.abs(Ic - np.convolve(Va, Vb)).max())

# wrap-around variant: only N green lines, k = (i+j) mod N  -> circular convolution
Ic_cyc = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ic_cyc[(i + j) % N] += Va[i] * Vb[j]
circ = np.real(np.fft.ifft(np.fft.fft(Va) * np.fft.fft(Vb)))
print("  max |I_c(cyclic) - FFT circular conv| =", np.abs(Ic_cyc - circ).max())
