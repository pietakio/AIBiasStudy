"""Tri-grid crossbar sanity checks, using the labelling in Rachel's drawing.

Wires: a_i, b_j, c_k  (i, j, k = 0..N-1).  Node R_ij sits where a_i crosses b_j.
From the drawing, c-wires run along the diagonals of R:  k = i - j + (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
h = (N - 1) // 2

# ---------- 1. geometry: which (i, j, k) triples actually meet? ----------
nodes = [(i, j, i - j + h) for i in range(N) for j in range(N) if 0 <= i - j + h < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + h < N]
print(f"triple points: {len(nodes)}   formula (3N^2+1)/4 = {(3*N*N+1)//4}")
print(f"a-b crossings with no c-wire: {ab_only}")

# ---------- 2. linear two-terminal devices (a-b, b-c, a-c at each node) ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# full 3N x 3N nodal conductance matrix, wire order [a, b, c]
W = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W          # I_injected = L @ V
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va, Vb = rng.normal(size=N), rng.normal(size=N)

# 2a. everything driven, c at virtual ground
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = (L @ V)[C]
print("\n[all driven]  I_c == -(Gac^T Va + Gbc^T Vb):",
      np.allclose(Ic, -(Gac.T @ Va + Gbc.T @ Vb)))

# 2b. b floats (KCL solve for its voltages), a driven, c grounded
Vb_float = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
Ic = (L @ V)[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("[b floating]  I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic, -M_eff @ Va))
print("              floating b-wires sit at a weighted mean of what they touch:",
      np.allclose(Vb_float, (Gab.T @ Va) / np.diag(Db)))

# ---------- 3. three-terminal (gated / multiplying) nodes ----------
# each node passes a current proportional to gamma_ij * Va[i] * Vb[j] into its c-wire
gamma = np.zeros((N, N))
for i, j, k in nodes:
    gamma[i, j] = 1.0
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += gamma[i, j] * Va[i] * Vb[j]
full = np.correlate(Va, Vb, mode="full")          # lags -(N-1) .. (N-1)
central = full[(N - 1) - h:(N - 1) + h + 1]       # lags -h .. h
print("\n[gated nodes, uniform gamma]  I_c == cross-correlation(Va, Vb), central lags:",
      np.allclose(Ic, central))

# same device read the other way: c-wires program a banded Toeplitz matrix for a -> b
Vc = rng.normal(size=N)
M = np.zeros((N, N))
for i, j, k in nodes:
    M[j, i] = Vc[k]
print("[gated nodes]  matrix seen by a->b, set live by the 5 c-voltages:")
print(np.round(M, 2))
toeplitz = all(np.allclose(np.diag(M, d), np.diag(M, d)[0]) for d in range(-h, h + 1))
print("  constant along every diagonal (Toeplitz):", toeplitz)

# ---------- 4. device budget vs an ordinary crossbar on the same 3N wires ----------
for n in (5, 51, 501):
    tri = 3 * (3 * n * n + 1) // 4
    bip = (3 * n // 2) * (3 * n - 3 * n // 2)
    print(f"N={n:4d}: tri-grid pairwise devices {tri:8d} | bipartite crossbar, same 3N wires {bip:8d}")
