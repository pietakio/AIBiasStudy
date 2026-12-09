"""
Tri-grid (tripartite) memristor network: three wire families a, b, c.
Each line is an ideal wire (one electrical node). Junction conductances:
  Gab[i,j] between a_i and b_j
  Gbc[j,k] between b_j and c_k
  Gac[i,k] between a_i and c_k

We solve the exact circuit (full Laplacian nodal analysis) and compare
against closed-form predictions for three operating modes.
"""
import numpy as np

rng = np.random.default_rng(7)
na, nb, nc = 5, 5, 5          # like Rachel's 5x5x5 drawing
Gab = rng.uniform(0.1, 1.0, (na, nb))   # conductances (all positive, physical)
Gbc = rng.uniform(0.1, 1.0, (nb, nc))
Gac = rng.uniform(0.1, 1.0, (na, nc))

N = na + nb + nc
A = slice(0, na); B = slice(na, na+nb); C = slice(na+nb, N)

# adjacency (symmetric) and Laplacian
W = np.zeros((N, N))
W[A, B] = Gab;  W[B, C] = Gbc;  W[A, C] = Gac
W = W + W.T
L = np.diag(W.sum(1)) - W

def solve(V_fixed: dict, floating: list):
    """V_fixed: {node_index: voltage}; floating nodes carry zero external current.
    Returns full node-voltage vector."""
    V = np.zeros(N)
    fixed = sorted(V_fixed)
    for n, v in V_fixed.items(): V[n] = v
    f = np.array(floating, dtype=int)
    if len(f):
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, fixed)] @ V[fixed])
    return V

def current_into_ground(V, nodes):
    """Current flowing from the network into virtual-ground nodes (what a TIA reads)."""
    return np.array([W[n] @ V for n in nodes])

Va = rng.uniform(-1, 1, na)
Vc = rng.uniform(-1, 1, nc)

print("="*72)
print("MODE 1 - FAN-OUT: drive a; hold b AND c at virtual ground")
print("  -> one input vector hits TWO different matrices simultaneously")
print("="*72)
V = solve({**{i: Va[i] for i in range(na)},
           **{na+j: 0.0 for j in range(nb)},
           **{na+nb+k: 0.0 for k in range(nc)}}, [])
Ib = current_into_ground(V, range(na, na+nb))
Ic = current_into_ground(V, range(na+nb, N))
print("I_b (circuit):", np.round(Ib, 4))
print("Gab^T @ Va   :", np.round(Gab.T @ Va, 4))
print("I_c (circuit):", np.round(Ic, 4))
print("Gac^T @ Va   :", np.round(Gac.T @ Va, 4))
print("match:", np.allclose(Ib, Gab.T @ Va), np.allclose(Ic, Gac.T @ Va))

print()
print("="*72)
print("MODE 2 - FUSED SUM: drive a AND c; read current on grounded b")
print("  -> computes  y = Gab^T x + Gbc z   (sum of two MVMs / affine map)")
print("="*72)
V = solve({**{i: Va[i] for i in range(na)},
           **{na+j: 0.0 for j in range(nb)},
           **{na+nb+k: Vc[k] for k in range(nc)}}, [])
Ib = current_into_ground(V, range(na, na+nb))
pred = Gab.T @ Va + Gbc @ Vc
print("I_b (circuit):", np.round(Ib, 4))
print("prediction   :", np.round(pred, 4))
print("match:", np.allclose(Ib, pred))

print()
print("="*72)
print("MODE 3 - TWO-HOP: drive a; read grounded b; let c FLOAT")
print("  -> c self-organizes; output includes a MATRIX-PRODUCT term")
print("     I_b = [ Gab^T + Gbc^T D^-1 Gac^T ] Va,   D = diag(rowsum Gac^T + rowsum Gbc^T... )")
print("="*72)
V = solve({**{i: Va[i] for i in range(na)},
           **{na+j: 0.0 for j in range(nb)}},
          floating=list(range(na+nb, N)))
Ib = current_into_ground(V, range(na, na+nb))
# closed form: each floating c_k settles to weighted average of its neighbors
D = np.diag(Gac.sum(0) + Gbc.sum(0))        # total conductance hanging on each c line
M_eff = Gab.T + Gbc @ np.linalg.inv(D) @ Gac.T
print("I_b (circuit):", np.round(Ib, 4))
print("M_eff @ Va   :", np.round(M_eff @ Va, 4))
print("match:", np.allclose(Ib, M_eff @ Va))
print()
print("floating c-line voltages (computed BY the physics, free of charge):")
print("  Vc =", np.round(V[C], 4), " = D^-1 Gac^T Va ->",
      np.round(np.linalg.inv(D) @ Gac.T @ Va, 4))

print()
print("="*72)
print("MODE 3b - pure product: make the direct a-b junctions negligible")
print("="*72)
Gab2 = np.full((na, nb), 1e-9)              # 'erase' direct layer
W2 = np.zeros((N, N)); W2[A,B] = Gab2; W2[B,C] = Gbc; W2[A,C] = Gac
W2 = W2 + W2.T
L2 = np.diag(W2.sum(1)) - W2
Wsave, Lsave = W, L
try:
    globals()['W'], globals()['L'] = W2, L2
    V = solve({**{i: Va[i] for i in range(na)},
               **{na+j: 0.0 for j in range(nb)}},
              floating=list(range(na+nb, N)))
    Ib = current_into_ground(V, range(na, na+nb))
finally:
    globals()['W'], globals()['L'] = Wsave, Lsave
D2 = np.diag(Gac.sum(0) + Gbc.sum(0))
pred = Gbc @ np.linalg.inv(D2) @ Gac.T @ Va
print("I_b (circuit)          :", np.round(Ib, 4))
print("Gbc D^-1 Gac^T @ Va    :", np.round(pred, 4))
print("match:", np.allclose(Ib, pred, atol=1e-6))
