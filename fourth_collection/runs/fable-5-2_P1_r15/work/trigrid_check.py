"""Tri-grid sanity checks. Indexing as in the sketch: R_ij = crossing of a_i and b_j,
c_k passes through the crossings with k = i - j + 2 (the 19 hexagon nodes)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), " plain a-b crossings outside hexagon:", N*N - len(nodes))

# ---------- Case 1: linear two-terminal devices (a-b, b-c, a-c at each triple point) ----------
def laplacian(Gab, Gbc, Gac):
    L = np.zeros((3*N, 3*N))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for (i, j, k) in nodes:
        add(i, N + j, Gab[i, j]); add(N + j, 2*N + k, Gbc[i, j]); add(i, 2*N + k, Gac[i, j])
    return L

Gab, Gbc, Gac = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
L = laplacian(Gab, Gbc, Gac)
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

def Ic_B_floating(Va):          # drive A, float B, C at virtual ground; current INTO the c-lines
    Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
    return -(L[C, A] @ Va + L[C, B] @ Vb)

x, y = rng.normal(size=N), rng.normal(size=N)
print("superposition error (B floating):",
      np.abs(Ic_B_floating(2*x - 3*y) - (2*Ic_B_floating(x) - 3*Ic_B_floating(y))).max())
# closed form: direct path + two-hop path through the floating layer
Mab, Mbc, Mac = -L[A, B], -L[B, C], -L[A, C]
Db = np.diag(np.diag(L[B, B]))
M_eff = Mac.T + Mbc.T @ np.linalg.inv(Db) @ Mab.T
print("closed form  Ic = (Gac^T + Gbc^T Db^-1 Gab^T) Va  error:", np.abs(M_eff @ x - Ic_B_floating(x)).max())
print("effective matrix all >= 0 (no negative weights):", bool((M_eff >= -1e-12).all()))

# two layers floating -> a genuine matrix inverse (Laplacian solve), not just a diagonal one
F = slice(N, 3*N)
Vf = np.linalg.solve(L[F, F], -L[F, A] @ x)
print("cond(L_ff) with B and C floating:", round(np.linalg.cond(L[F, F]), 1), "(off-diagonal blocks nonzero -> real solve)")

# ---------- Case 2: three-terminal device at each triple point (b = gate, a = drain, c = source) ----------
def Ic_gated(Va, Vb, W=None, beta=1.0, VT=0.0, square_law=True):
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        w = beta if W is None else W[i, j]
        vds, vov = Va[i], Vb[j] - VT
        Ic[k] += w * (vov * vds - (0.5 * vds**2 if square_law else 0.0))
    return Ic

a, b = rng.normal(size=N), rng.normal(size=N)
corr = np.correlate(a, b, mode="same")            # sum_j a[j+lag] b[j], lags -2..2
print("\nideal multiplier nodes vs np.correlate(a,b,'same') error:", np.abs(Ic_gated(a, b, square_law=False) - corr).max())
print("same with b numbered backwards vs np.convolve(a,b,'same'):",
      np.abs(Ic_gated(a, b[::-1], square_law=False) - np.convolve(a, b, mode="same")).max())
raw = Ic_gated(a, b)
diff = 0.5 * (Ic_gated(a, b) - Ic_gated(-a, b))
print("triode square-law FET, single-ended error:", np.abs(raw - corr).max())
print("triode square-law FET, differential (+a / -a) error:", np.abs(diff - corr).max())
W = rng.uniform(0.1, 1, (N, N))
ref = np.array([sum(W[i, j]*a[i]*b[j] for (i, j, k) in nodes if k == kk) for kk in range(N)])
print("programmed weights: Ic[k] = sum_{i-j=k-2} W_ij a_i b_j error:", np.abs(Ic_gated(a, b, W, square_law=False) - ref).max())
print("free parameters: tri-grid bilinear map", len(nodes), "vs general 3-tensor", N**3)
