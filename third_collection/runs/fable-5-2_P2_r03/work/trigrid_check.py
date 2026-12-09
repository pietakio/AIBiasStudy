"""Numerical checks for a three-layer (a, b, c) triangular-grid resistive array.
Lattice coordinates: a_i is the line u=i, b_j is v=j, c_k is u-v=k-M, M=(N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; M = (N - 1) // 2

# ---- 1. geometry: count crossings -------------------------------------
ab = {(i, j) for i in range(N) for j in range(N)}
ac = {(i, i - k + M) for i in range(N) for k in range(N)}
bc = {(j + k - M, j) for j in range(N) for k in range(N)}
triple = ab & ac & bc
print("distinct crossing points :", len(ab | ac | bc))
print("triple points            :", len(triple), " formula (3N^2+1)/4 =", (3*N*N+1)//4)
print("pairwise-only points     :", len(ab | ac | bc) - len(triple))

# ---- 2. linear network: pairwise (delta) conductances at every crossing
Gab = rng.uniform(0.1, 1, (N, N)); Gac = rng.uniform(0.1, 1, (N, N)); Gbc = rng.uniform(0.1, 1, (N, N))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # tripartite adjacency
L = np.diag(A.sum(1)) - A                                          # nodal admittance (Laplacian)
ia, ib, ic = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

# mode A: drive a and b, hold c at virtual ground -> current INTO c amplifiers
Va, Vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[ic]
print("\nfan-in  : I_c = Gac^T Va + Gbc^T Vb ?", np.allclose(Ic, Gac.T @ Va + Gbc.T @ Vb))

# mode B: drive a, ground b and c -> two MVMs at once
V = np.concatenate([Va, np.zeros(2*N)]); I = -(L @ V)
print("fan-out : I_b = Gab^T Va, I_c = Gac^T Va ?", np.allclose(I[ib], Gab.T @ Va) and np.allclose(I[ic], Gac.T @ Va))

# mode C: drive a, FLOAT b, ground c -> Kron reduction (Schur complement)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb_float = np.linalg.solve(Db, Gab.T @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)]); I = -(L @ V)
print("float b : KCL on b satisfied ?", np.allclose(I[ib], 0),
      "| I_c = (Gac^T + Gbc^T Db^-1 Gab^T) Va ?", np.allclose(I[ic], (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va))

# mode D: drive a, float b AND c -> passive solve of a non-diagonal SPD system
Lff = L[N:, N:]; rhs = np.concatenate([Gab.T @ Va, Gac.T @ Va])
Vf = np.linalg.solve(Lff, rhs)
V = np.concatenate([Va, Vf]); I = -(L @ V)
print("float b,c: KCL satisfied ?", np.allclose(I[N:], 0), "| cond(L_ff) =", round(np.linalg.cond(Lff), 2))
# linearity in the drive, regardless of mode
print("homogeneity (2*Va -> 2*Vf) ?", np.allclose(np.linalg.solve(Lff, 2*rhs), 2*Vf))

# ---- 3. multiplicative (gated) node: current a_i -> c_k with conductance ~ T_ij * Vb_j
a = rng.uniform(0, 1, N); b = rng.uniform(0, 1, N)
def c_currents(T, nk):   # nk c-lines, lag = k - (nk-1)//2
    out = np.zeros(nk); off = (nk - 1) // 2
    for i in range(N):
        for j in range(N):
            k = i - j + off
            if 0 <= k < nk: out[k] += T[i, j] * a[i] * b[j]
    return out
full = c_currents(np.ones((N, N)), 2*N - 1)
print("\ngated node, uniform T, 2N-1 c-lines == cross-correlation ?", np.allclose(full, np.correlate(a, b, 'full')))
print("with b order reversed == polynomial product (convolution) ?",
      np.allclose(np.correlate(a, b[::-1], 'full'), np.convolve(a, b)))
print("N c-lines (hexagon only) give the central lags ?", np.allclose(c_currents(np.ones((N, N)), N), np.correlate(a, b, 'full')[M:M+N]))
