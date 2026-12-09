"""Tri-grid sanity checks, using the indexing from Rachel's sketch.

Wires: a_i (red), b_j (yellow), c_k (green), i,j,k in 0..N-1.
Reading the sketch: c_0 passes through R02,R13,R24 and c_4 through R20,R31,R42,
so the three wires meet where  k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; s = (N - 1) // 2

sites = [(i, j, i - j + s) for i in range(N) for j in range(N) if 0 <= i - j + s < N]
print(f"triple points: {len(sites)} of {N*N} a-b crossings, of {N**3} possible (i,j,k) triples")

# ---------- Mode 1 & 2: passive two-terminal devices (a 'delta' at each site) ----------
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

# full nodal (Laplacian) matrix on the 3N wires, ordered [a, b, c]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
print("Laplacian symmetric (reciprocal network):", np.allclose(L, L.T))

# Float the b layer: drive a, hold c at 0 V, solve KCL on b, read current into c
Va = rng.normal(size=N); Vc = np.zeros(N)
Lbb = L[N:2*N, N:2*N]
Vb = np.linalg.solve(Lbb, -(L[N:2*N, :N] @ Va + L[N:2*N, 2*N:] @ Vc))
Ic_nodal = -(L[2*N:] @ np.concatenate([Va, Vb, Vc]))       # current flowing into c wires

Db = Gab.sum(0) + Gbc.sum(1)                                # total conductance on each b wire
Geff = Gac.T + Gbc.T @ np.diag(1 / Db) @ Gab.T             # direct + two-hop through b
print("floating-b = Schur complement  G_ca + G_cb D_b^-1 G_ba :", np.allclose(Ic_nodal, Geff @ Va))

P = np.diag(1 / Db) @ np.hstack([Gab.T, Gbc])               # b voltages = weighted average
print("floating wires average their neighbours (rows sum to 1):", np.allclose(P.sum(1), 1))

# ---------- Mode 3: three-terminal devices, c wire gates the a-b conductance ----------
b = rng.normal(size=N); c = rng.normal(size=N)
Ia = np.zeros(N)
for i, j, k in sites:
    Ia[i] += c[k] * b[j]                                    # unit weights, G_ij = g * V_c,k
print("gated mode, unit weights == np.convolve(b, c, 'same'):", np.allclose(Ia, np.convolve(b, c, "same")))
