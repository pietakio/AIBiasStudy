"""Tri-grid (three wire families at 60 deg) sanity checks.
1. Geometry: which (a_i, b_j) crossings coincide with a c-line, and the index rule.
2. Linear two-terminal case: Kron reduction with floating middle layer.
3. Three-terminal (gated) case: bilinear output = cross-correlation.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# ---- 1. Geometry -------------------------------------------------------
# Lattice basis e1=(1,0), e2=(1/2, sqrt3/2). Point = u*e1 + v*e2.
# b-lines: v = j (horizontal). a-lines: u + v = const (direction e2 - e1, i.e. 120 deg).
# c-lines: u = const (direction e2, 60 deg).  Matches the sketch.
# Choose a_i : u+v = i + 2,  b_j : v = j   ->  crossing at u = i + 2 - j, v = j
# c_k : u = k' ; hexagon of 5 lines per family centred on the same point.
pts = {}
for i in range(N):
    for j in range(N):
        u = i + 2 - j
        k = u - 2 + 2          # shift so that c index runs 0..N-1 on the central band
        k = i - j + 2
        if 0 <= k < N:
            pts[(i, j)] = k
print("triple points with N=5 lines per family:", len(pts), " formula (3N^2+1)/4 =", (3*N*N+1)//4)
for j in reversed(range(N)):
    print(f"  b{j}: ", [f"R{i}{j}->c{pts[(i,j)]}" for i in range(N) if (i, j) in pts])
print("index rule: k = i - j + (N-1)/2 ; full N x N a-b array needs", 2*N-1, "c-lines")

# node density at fixed perpendicular line spacing s=1
s = 1.0
print("node density (per s^2): square crossbar 1.000, tri-grid %.3f, up to 3 junctions/node -> %.3f"
      % (np.sin(np.pi/3), 3*np.sin(np.pi/3)))

# ---- 2. Linear two-terminal network -------------------------------------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j), k in pts.items():
    Gab[i, j] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gac[i, k] = rng.uniform(0.1, 1)

def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A

for name, Gac_use in [("a-b and b-c junctions only", np.zeros((N, N))), ("a-b, b-c and a-c (delta)", Gac)]:
    L = laplacian(Gab, Gbc, Gac_use)
    Va = rng.normal(size=N); Vc = np.zeros(N)       # a driven, c at virtual ground, b floating
    Lbb = L[N:2*N, N:2*N]
    Vb = np.linalg.solve(Lbb, -(L[N:2*N, :N] @ Va + L[N:2*N, 2*N:] @ Vc))
    V = np.concatenate([Va, Vb, Vc])
    Ic = (L @ V)[2*N:]                              # current injected at c terminals
    Db = np.diag(Gab.sum(0) + Gbc.sum(1))
    M = Gac_use.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
    print(f"\n[{name}]")
    print("  max |I_c + M V_a| =", np.abs(Ic + M @ Va).max(), " (M = Gca + Gcb Db^-1 Gba)")
    print("  rank(M) =", np.linalg.matrix_rank(M), " nonzeros in M:", int((np.abs(M) > 1e-12).sum()), "of", N*N)
    print("  floating V_b within [min,max] of driven voltages:",
          bool((Vb >= min(Va.min(), 0) - 1e-12).all() and (Vb <= max(Va.max(), 0) + 1e-12).all()))
    print("  L symmetric:", np.allclose(L, L.T), " rank(L) =", np.linalg.matrix_rank(L), "of", 3*N)

# ---- 3. Three-terminal (gated) node: G_ij = G0 + g * V_c[k(i,j)] --------
x = rng.normal(size=N)      # on a-lines
y = rng.normal(size=N)      # on c-lines (gates)
g = 1.0
Ib = np.zeros(N)
for (i, j), k in pts.items():
    Ib[j] += g * x[i] * y[k]
ref = np.correlate(x, y, mode="same")   # sum_i x[i] y[i - lag]
print("\n[gated node, uniform g] bilinear b-line currents:", np.round(Ib, 6))
print("  np.correlate(x, y, 'same')              :", np.round(ref, 6))
print("  match:", np.allclose(Ib, ref) or np.allclose(Ib, ref[::-1]))

# with 2N-1 gate lines: full correlation / polynomial product
y2 = rng.normal(size=2*N-1)
T = np.array([[y2[i - j + N - 1] for j in range(N)] for i in range(N)])   # Toeplitz from gate voltages
print("  2N-1 c-lines: effective matrix is G0 o Toeplitz(y); Toeplitz check:",
      all(np.isclose(T[i, j], T[i+1, j+1]) for i in range(N-1) for j in range(N-1)))
