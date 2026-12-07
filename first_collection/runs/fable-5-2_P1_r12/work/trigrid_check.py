"""Sanity checks for the tri-grid (three wire families on a triangular lattice).

Index convention read off the drawing: vertex R_ij sits on a_i, b_j and c_k with k = i - j + 2.
Case A: three two-terminal memristors per vertex (a-b, b-c, a-c)  -> linear resistor network.
Case B: one three-terminal (gated) device per vertex               -> bilinear map.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2
verts = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple points inside the hexagon: {len(verts)} (a-b crossings in the full rhombus: {N*N})")
print(f"c-lines needed to reach all {N*N} a-b crossings: {2*N-1}")

# ---------- Case A: delta of memristors at each vertex ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
print("\nsupport pattern of G_ab (rows a_i, cols b_j):")
print((Gab > 0).astype(int))

# full 3N x 3N Laplacian, node order [a | b | c]
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)


def solve(fixed, V_fixed):
    """Nodal analysis: 'fixed' nodes held at V_fixed, all others float. Returns V, I(injected)."""
    fixed = np.asarray(fixed); free = np.setdiff1d(np.arange(3 * N), fixed)
    V = np.zeros(3 * N); V[fixed] = V_fixed
    if free.size:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V_fixed)
    return V, L @ V


x = rng.normal(size=N)
idx = np.arange(3 * N)

# Mode 1: drive a, virtual-ground b and c  -> two MVMs from one input
V, I = solve(idx, np.r_[x, np.zeros(2 * N)])
print("\nMode 1 (b,c grounded):   I_b = Gab^T x ?", np.allclose(-I[b], Gab.T @ x),
      "| I_c = Gac^T x ?", np.allclose(-I[c], Gac.T @ x))

# Mode 2: drive a, FLOAT b, virtual-ground c -> skip path + normalised two-hop path
V, I = solve(np.r_[idx[a], idx[c]], np.r_[x, np.zeros(N)])
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("Mode 2 (b floating):     I_c = (Gac^T + Gbc^T Db^-1 Gab^T) x ?", np.allclose(-I[c], Geff @ x))

# Mode 3: a = +x, b = -x, read c -> signed weights without a subtractor
V, I = solve(idx, np.r_[x, -x, np.zeros(N)])
print("Mode 3 (a=+x, b=-x):     I_c = (Gac - Gbc)^T x ?", np.allclose(-I[c], (Gac - Gbc).T @ x))
print("   ...but power burned in the a-b devices that do no computing:",
      f"{sum(Gab[i,j]*(x[i]+x[j])**2 for i,j,_ in verts):.2f} vs "
      f"{sum(Gac[i,k]*x[i]**2 + Gbc[j,k]*x[j]**2 for i,j,k in verts):.2f} in the useful ones")

# Mode 4: drive a only, float b AND c -> a genuine linear solve done by the physics
V, I = solve(idx[a], x)
T = np.linalg.solve(L[N:, N:], -L[N:, :N])          # map V_a -> [V_b; V_c]
print("Mode 4 (b,c floating):   rows of V_a->[V_b,V_c] map are probability vectors ?",
      np.allclose(T.sum(1), 1) and (T >= -1e-12).all())

# reciprocity: passive two-terminal network => symmetric terminal behaviour
print("Laplacian symmetric (reciprocal network):", np.allclose(L, L.T))

# ---------- Case B: one gated three-terminal device per vertex ----------
# idealised triode-like device: I(b_j -> c_k) = w_ij * Va_i * Vb_j, c at virtual ground
va, vb = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(2 * N - 1)                               # use all 2N-1 c-lines
for i in range(N):
    for j in range(N):
        Ic[i - j + N - 1] += 1.0 * va[i] * vb[j]       # w_ij = 1
print("\nCase B, w=1, 2N-1 c-lines: I_c == full cross-correlation(a, b) ?",
      np.allclose(Ic, np.correlate(va, vb, mode="full")))
print("Case B, the N c-lines of the hexagon give the central lags ?",
      np.allclose(Ic[N - 1 - OFF:N + OFF], np.correlate(va, vb, mode="same")))
# reverse the b index and it is polynomial multiplication / convolution
print("Case B, b index reversed: I_c == convolution(a, b) ?",
      np.allclose(Ic, np.convolve(va, vb[::-1])))
