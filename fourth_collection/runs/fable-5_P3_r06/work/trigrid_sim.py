"""
Tri-grid memristor array: three wire families (a, b, c), devices at every
pairwise crossing.  We solve the full Kirchhoff network exactly and compare
against the closed-form predictions for each operating mode.

Conductance matrices:
  A : Na x Nb   devices between a-lines and b-lines
  B : Nb x Nc   devices between b-lines and c-lines
  C : Na x Nc   devices between a-lines and c-lines
Wires are ideal (each line = one node).
"""
import numpy as np

rng = np.random.default_rng(42)

def solve_network(A, B, C, Va, Vb=None, Vc=None):
    """Exact nodal analysis.  Va/Vb/Vc: fixed potentials (array) or None=floating.
    Returns dict of measured currents flowing FROM the array INTO each fixed rail's
    source/TIA (i.e. -L.phi restricted to that family), and floating potentials."""
    Na, Nb = A.shape
    Nc = B.shape[1]
    N = Na + Nb + Nc
    ia = np.arange(Na); ib = Na + np.arange(Nb); ic = Na + Nb + np.arange(Nc)

    # Build graph Laplacian
    L = np.zeros((N, N))
    L[np.ix_(ia, ib)] -= A;  L[np.ix_(ib, ia)] -= A.T
    L[np.ix_(ib, ic)] -= B;  L[np.ix_(ic, ib)] -= B.T
    L[np.ix_(ia, ic)] -= C;  L[np.ix_(ic, ia)] -= C.T
    np.fill_diagonal(L, 0)
    np.fill_diagonal(L, -L.sum(axis=1))

    phi = np.zeros(N)
    fixed = np.zeros(N, dtype=bool)
    for idx, V in ((ia, Va), (ib, Vb), (ic, Vc)):
        if V is not None:
            phi[idx] = V; fixed[idx] = True
    free = ~fixed
    if free.any():
        phi[free] = np.linalg.solve(L[np.ix_(free, free)],
                                    -L[np.ix_(free, fixed)] @ phi[fixed])
    I = -(L @ phi)          # current from array into external source at each node
    return {"Ia": I[ia], "Ib": I[ib], "Ic": I[ic], "phi_c": phi[ic], "phi_b": phi[ib]}

# ---------------- setup ----------------
Na, Nb, Nc = 6, 5, 4
A = rng.uniform(0.1, 1.0, (Na, Nb))      # mS
B = rng.uniform(0.1, 1.0, (Nb, Nc))
C = rng.uniform(0.1, 1.0, (Na, Nc))
V = rng.uniform(-0.2, 0.2, Na)           # read voltages
Vc_in = rng.uniform(-0.2, 0.2, Nc)

ok = lambda x, y: f"max err = {np.abs(x - y).max():.2e}"

# Mode 1: guarded MVM  (drive a, read b, ground c)
r = solve_network(A, B, C, V, Vb=np.zeros(Nb), Vc=np.zeros(Nc))
print("Mode 1  guarded MVM      I_b = A^T V          ", ok(r["Ib"], A.T @ V))

# Mode 2: dual readout     (same solve: read c too)
print("Mode 2  dual readout     I_c = C^T V          ", ok(r["Ic"], C.T @ V))

# Mode 3: fused MAC        (drive a and c, read b)
r = solve_network(A, B, C, V, Vb=np.zeros(Nb), Vc=Vc_in)
print("Mode 3  fused MAC        I_b = A^T V + B Vc   ", ok(r["Ib"], A.T @ V + B @ Vc_in))

# Mode 4: floating rail    (drive a, read b, c floats)
r = solve_network(A, B, C, V, Vb=np.zeros(Nb), Vc=None)
D = np.diag(C.sum(axis=0) + B.sum(axis=0))
W_eff = A.T + B @ np.linalg.inv(D) @ C.T
print("Mode 4  floating rail    I_b = (A^T + B D^-1 C^T) V")
print("                         prediction vs network:", ok(r["Ib"], W_eff @ V))
print("                         hidden u = D^-1 C^T V:", ok(r["phi_c"], np.linalg.inv(D) @ C.T @ V))

# ---------------- LoRA-in-physics demo ----------------
# Base matrix in A, low-rank adapter via only Nc=2 floating c-lines.
Nc2 = 2
B2 = rng.uniform(0.1, 1.0, (Nb, Nc2))
C2 = rng.uniform(0.1, 1.0, (Na, Nc2))
# Probe the effective operator column by column through the exact solver
W_probe = np.column_stack([
    solve_network(A, B2, C2, e, Vb=np.zeros(Nb), Vc=None)["Ib"]
    for e in np.eye(Na)
])
delta = W_probe - A.T            # adapter = effective minus base
sv = np.linalg.svd(delta, compute_uv=False)
print("\nLoRA demo: adapter singular values (2 floating c-lines):")
print("  ", np.array2string(sv, precision=4))
print(f"   numerical rank of adapter: {(sv > 1e-10 * sv[0]).sum()}  (c-lines: {Nc2})")
