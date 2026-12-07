"""Tri-grid (triangular 3-family crossbar) model, indexing read from the sketch.
a_i: red diagonals, b_j: yellow horizontals, c_k: green diagonals.
Triple point (i,j) exists iff |i-j| <= m, and lies on c_k with k = i - j + m."""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; m = (N - 1) // 2
pts = [(i, j, i - j + m) for j in range(N) for i in range(N) if abs(i - j) <= m]
print("triple points:", len(pts), " (3N^2+1)/4 =", (3*N**2 + 1)//4)

# ---------- Passive Delta cell: three 2-terminal memristors per triple point ----------
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for i, j, k in pts:
    Gab[i, j] = rng.uniform(1, 10); Gbc[j, k] = rng.uniform(1, 10); Gac[i, k] = rng.uniform(1, 10)
nodes = N * 3                                      # a0..a4, b0..b4, c0..c4
A = np.zeros((nodes, nodes))
A[:N, N:2*N] = Gab; A[N:2*N, 2*N:] = Gbc; A[:N, 2*N:] = Gac
A = A + A.T
L = np.diag(A.sum(1)) - A                          # nodal (Laplacian) matrix

def solve(L, fixed, Vfixed):
    """Nodes in `fixed` are voltage-driven (incl. virtual grounds); others float (zero net current)."""
    free = [n for n in range(nodes) if n not in fixed]
    V = np.zeros(nodes); V[fixed] = Vfixed
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
    return V, L @ V                                 # current injected into each node

Va = rng.uniform(-1, 1, N)
a, b, c = list(range(N)), list(range(N, 2*N)), list(range(2*N, 3*N))
# Mode 1: drive a, virtual-ground b and c  -> two MVMs in one read
V, I = solve(L, a + b + c, np.r_[Va, np.zeros(2*N)])
print("Mode 1  I_b = -Gab^T Va:", np.allclose(I[b], -Gab.T @ Va), "| I_c = -Gac^T Va:", np.allclose(I[c], -Gac.T @ Va))
# Mode 2: drive a, virtual-ground b, float c  -> Kron reduction (hidden layer)
V, I = solve(L, a + b, np.r_[Va, np.zeros(N)])
Dc = np.diag(Gbc.sum(0) + Gac.sum(0))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("Mode 2  I_b = -(Gab + Gac Dc^-1 Gbc^T)^T Va:", np.allclose(I[b], -Geff.T @ Va))
print("        support of Gab (band):\n", (Gab > 0).astype(int))
print("        support of Geff:\n", (Geff > 1e-12).astype(int))
# Linearity check: superposition holds for any passive config
V1, I1 = solve(L, a + b, np.r_[Va, np.zeros(N)]); Va2 = rng.uniform(-1, 1, N)
V2, I2 = solve(L, a + b, np.r_[Va2, np.zeros(N)]); V3, I3 = solve(L, a + b, np.r_[Va + Va2, np.zeros(N)])
print("        superposition holds (output linear in inputs):", np.allclose(I3, I1 + I2))

# ---------- Gated cell: channel a_i -> b_j, gate on c_k (memtransistor-like) ----------
# linear-region small-signal model: I_ij = w_ij * u_k * (V_ai - V_bj), u_k = gate-controlled factor
w = np.ones((N, N)); x = rng.uniform(-1, 1, N); u = rng.uniform(0, 1, N)
Ib = np.zeros(N)
for i, j, k in pts:
    Ib[j] += w[i, j] * u[k] * x[i]                 # b held at virtual ground
T = np.array([[u[i - j + m] if abs(i - j) <= m else 0 for j in range(N)] for i in range(N)])
print("Gated   I_b = T(u)^T x with T Toeplitz:", np.allclose(Ib, T.T @ x))
xc = np.correlate(np.r_[np.zeros(m), x, np.zeros(m)], u, mode="valid")  # sum_i x_i u_{i-j+m}
print("        equals 1-D cross-correlation of x with u:", np.allclose(Ib, xc))

# ---------- Figure ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3)/2])
for i, j, k in pts:
    p = i*e1 + j*e2 - j*e1                        # simple triangular embedding
    p = (i - 0.5*j)*e1 + j*np.array([0, np.sqrt(3)/2]) + 0*e2
    ax[0].plot(*p, "ko"); ax[0].annotate(f"{i}{j}{k}", p + [0.05, 0.08], fontsize=8)
ax[0].set_title("Triple points (i,j,k), k = i - j + 2"); ax[0].set_aspect("equal"); ax[0].axis("off")
M = np.full((N, N), np.nan)
for i, j, k in pts: M[i, j] = k
im = ax[1].imshow(M, cmap="viridis"); plt.colorbar(im, ax=ax[1], label="c-line index k")
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("a-b coupling matrix: c-lines address its diagonals")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=150)
