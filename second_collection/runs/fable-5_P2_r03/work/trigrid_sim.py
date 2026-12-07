"""
Tri-grid (triangular) memristor array: three line families a, b, c.
Pairwise device conductance matrices:
    Gab[i,j] : device between line a_i and line b_j
    Gbc[j,k] : device between line b_j and line c_k
    Gca[k,i] : device between line c_k and line a_i
Each line is assumed ideally conductive (equipotential node).
Full network = graph with 3n nodes and a weighted Laplacian; we solve KCL
exactly and compare against closed-form predictions for each operating mode.
"""
import numpy as np

rng = np.random.default_rng(7)
n = 5  # matches the 5x5x5 sketch

def laplacian(Gab, Gbc, Gca):
    na, nb = Gab.shape
    nc = Gbc.shape[1]
    N = na + nb + nc
    L = np.zeros((N, N))
    # off-diagonal blocks
    L[:na, na:na+nb]      = -Gab
    L[na:na+nb, :na]      = -Gab.T
    L[na:na+nb, na+nb:]   = -Gbc
    L[na+nb:, na:na+nb]   = -Gbc.T
    L[na+nb:, :na]        = -Gca
    L[:na, na+nb:]        = -Gca.T
    np.fill_diagonal(L, -L.sum(axis=1))
    return L

def solve_network(L, driven_idx, V_driven, float_idx):
    """Exact KCL solve: driven nodes at fixed V, floating nodes carry no
    external current. Returns (V_all, I_external_at_driven_nodes)."""
    N = L.shape[0]
    V = np.zeros(N)
    V[driven_idx] = V_driven
    if len(float_idx):
        Lff = L[np.ix_(float_idx, float_idx)]
        Lfd = L[np.ix_(float_idx, driven_idx)]
        V[float_idx] = np.linalg.solve(Lff, -Lfd @ V_driven)
    I_ext = L @ V            # current injected externally at each node
    return V, I_ext

# random positive conductances (realistic memristor range ~ 1-100 uS)
Gab = rng.uniform(1e-6, 100e-6, (n, n))
Gbc = rng.uniform(1e-6, 100e-6, (n, n))
Gca = rng.uniform(1e-6, 100e-6, (n, n))
Va  = rng.uniform(-0.2, 0.2, n)        # input vector (read voltages)

ia = np.arange(0, n); ib = np.arange(n, 2*n); ic = np.arange(2*n, 3*n)

print("=== Mode A: drive a, hold b and c at virtual ground (TIA readout) ===")
L = laplacian(Gab, Gbc, Gca)
driven = np.concatenate([ia, ib, ic])
Vd = np.concatenate([Va, np.zeros(n), np.zeros(n)])
V, I = solve_network(L, driven, Vd, np.array([], dtype=int))
Ib_pred = -Gab.T @ Va        # current flowing OUT of b lines into TIAs
Ic_pred = -Gca @ Va
print("I_b matches  Gab^T Va :", np.allclose(I[ib], Ib_pred))
print("I_c matches  Gca  Va  :", np.allclose(I[ic], Ic_pred))

print("\n=== Mode B: drive a, b FLOATING, c at virtual ground, Gca absent ===")
L = laplacian(Gab, Gbc, 0*Gca)
V, I = solve_network(L, np.concatenate([ia, ic]),
                     np.concatenate([Va, np.zeros(n)]), ib)
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))   # per-b-line total conductance
Vb_pred = np.linalg.solve(D, Gab.T @ Va)         # divisively-normalized MVM
Ic_pred = -Gbc.T @ Vb_pred                       # second stage, passive
print("V_b matches D^-1 Gab^T Va        :", np.allclose(V[ib], Vb_pred))
print("I_c matches Gbc^T D^-1 Gab^T Va  :", np.allclose(I[ic], Ic_pred))

print("\n--- Mode B': add trim conductances on b lines -> exact product ---")
g_tot = 1.2 * (Gab.sum(axis=0) + Gbc.sum(axis=1)).max()
g_trim = g_tot - (Gab.sum(axis=0) + Gbc.sum(axis=1))   # per-b-line, to ground
# model trim as extra diagonal on b-block (a shunt to ground at each b node)
L = laplacian(Gab, Gbc, 0*Gca)
L[ib, ib] += g_trim
V, I = solve_network(L, np.concatenate([ia, ic]),
                     np.concatenate([Va, np.zeros(n)]), ib)
Ic_pred = -(Gbc.T @ Gab.T @ Va) / g_tot
print("I_c = (1/g_tot) Gbc^T Gab^T Va   :", np.allclose(I[ic], Ic_pred))
print("  -> one-shot (Gab Gbc)^T matrix-chain product, scale 1/g_tot =",
      f"{1/g_tot:.3e} ohm")

print("\n=== Mode C: same as B' but with Gca present (skip connection) ===")
L = laplacian(Gab, Gbc, Gca)
L[ib, ib] += g_trim
V, I = solve_network(L, np.concatenate([ia, ic]),
                     np.concatenate([Va, np.zeros(n)]), ib)
Ic_pred = -((Gbc.T @ Gab.T) / g_tot + Gca) @ Va
print("I_c = [Gbc^T Gab^T / g_tot + Gca] Va :", np.allclose(I[ic], Ic_pred))

print("\n=== Mode D: implicit solve — inject currents on a, float a, ground c,")
print("    b floating, read V_a  (grid inverts a matrix) ===")
L = laplacian(Gab, Gbc, Gca)
# ground c, float a and b, inject known currents into a lines:
Iin = rng.uniform(-1e-6, 1e-6, n)
Lff = L[np.ix_(np.concatenate([ia, ib]), np.concatenate([ia, ib]))]
rhs = np.zeros(2*n); rhs[:n] = Iin
Vfloat = np.linalg.solve(Lff, rhs)
# Schur complement seen from the a-terminals:
M = Lff[:n, :n] - Lff[:n, n:] @ np.linalg.solve(Lff[n:, n:], Lff[n:, :n])
print("V_a = M^-1 I_in with M = Schur complement:",
      np.allclose(Vfloat[:n], np.linalg.solve(M, Iin)))
print("cond(M) =", f"{np.linalg.cond(M):.2f}")
