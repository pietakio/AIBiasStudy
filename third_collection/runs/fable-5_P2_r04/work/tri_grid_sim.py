"""
Tri-grid ("triangular crossbar") analysis.

Three wire families: a (n_a wires), b (n_b wires), c (n_c wires).
Memristive devices sit at pairwise crossings:
    A[i,j] = conductance between a_i and b_j
    B[k,j] = conductance between c_k and b_j
    C[i,k] = conductance between a_i and c_k

Wires are ideal (equipotential). Full nodal analysis (MNA) over all wires,
then comparison against closed-form predictions for two operating modes:

Mode 1 (all clamped): V_a driven, V_c driven, b held at virtual ground.
    Prediction: I_b = A^T V_a + B^T V_c   (fused multiply-add)

Mode 2 (c floating): V_a driven, b at virtual ground, c open.
    Prediction: V_c = D^{-1} C^T V_a,  D = diag(C^T 1_a + B 1_b)
                I_b = (A^T + B^T D^{-1} C^T) V_a
    i.e. a Schur complement / Kron reduction of the floating family.
"""
import numpy as np

rng = np.random.default_rng(7)
n_a, n_b, n_c = 5, 4, 6

# conductances in a plausible memristor range (uS to ~mS), all positive
A = rng.uniform(1e-6, 1e-3, (n_a, n_b))
B = rng.uniform(1e-6, 1e-3, (n_c, n_b))
C = rng.uniform(1e-6, 1e-3, (n_a, n_c))

N = n_a + n_b + n_c
ia = slice(0, n_a)
ib = slice(n_a, n_a + n_b)
ic = slice(n_a + n_b, N)

# Full conductance (Laplacian) matrix of the network
G = np.zeros((N, N))
G[ia, ib] = -A
G[ib.start:ib.stop, ic.start:ic.stop] = -B.T
G[ia, ic] = -C
G = G + G.T
np.fill_diagonal(G, -G.sum(axis=1))

V_a = rng.uniform(-0.2, 0.2, n_a)   # input vector (read voltages)


def solve(G, clamped_idx, clamped_V, floating_idx):
    """Solve MNA: returns (V_all, I_injected_at_clamped)."""
    V = np.zeros(N)
    V[clamped_idx] = clamped_V
    if len(floating_idx):
        Gff = G[np.ix_(floating_idx, floating_idx)]
        Gfc = G[np.ix_(floating_idx, clamped_idx)]
        V[floating_idx] = np.linalg.solve(Gff, -Gfc @ clamped_V)
    I = G @ V      # current injected into each node by its source
    return V, I


idx_a = np.arange(n_a)
idx_b = np.arange(n_a, n_a + n_b)
idx_c = np.arange(n_a + n_b, N)

# ---------- Mode 1: everything clamped ----------
V_c_in = rng.uniform(-0.2, 0.2, n_c)
clamped = np.concatenate([idx_a, idx_b, idx_c])
Vcl = np.concatenate([V_a, np.zeros(n_b), V_c_in])
_, I = solve(G, clamped, Vcl, np.array([], dtype=int))
I_b_circuit = -I[ib]                      # current flowing INTO the b virtual grounds
I_b_pred = A.T @ V_a + B.T @ V_c_in
print("Mode 1 (fused MAC)  max rel err:",
      np.max(np.abs(I_b_circuit - I_b_pred)) / np.max(np.abs(I_b_pred)))

# ---------- Mode 2: c floating ----------
clamped = np.concatenate([idx_a, idx_b])
Vcl = np.concatenate([V_a, np.zeros(n_b)])
V_all, I = solve(G, clamped, Vcl, idx_c)
I_b_circuit = -I[ib]

D = np.diag(C.sum(axis=0) + B.sum(axis=1))      # row sums seen by each c wire
V_c_pred = np.linalg.solve(D, C.T @ V_a)
M_eff = A.T + B.T @ np.linalg.solve(D, C.T)
I_b_pred = M_eff @ V_a

print("Mode 2 floating V_c max rel err:",
      np.max(np.abs(V_all[ic] - V_c_pred)) / np.max(np.abs(V_c_pred)))
print("Mode 2 (Schur)      max rel err:",
      np.max(np.abs(I_b_circuit - I_b_pred)) / np.max(np.abs(I_b_pred)))

# Sanity: M_eff equals the Schur complement of the full G w.r.t. the c block
Gbb_eff = -(G[np.ix_(idx_b, idx_a)]
            - G[np.ix_(idx_b, idx_c)] @ np.linalg.solve(G[np.ix_(idx_c, idx_c)],
                                                        G[np.ix_(idx_c, idx_a)]))
print("Schur-complement identity err:", np.max(np.abs(Gbb_eff - M_eff)))

# ---------- How big is the second-order (two-hop) term? ----------
direct = A.T
twohop = B.T @ np.linalg.solve(D, C.T)
print("\n||direct A^T||_F =", np.linalg.norm(direct))
print("||two-hop  B^T D^-1 C^T||_F =", np.linalg.norm(twohop))
