"""
Verification of tri-grid (three-family triangular crossbar) properties.

Model: each line is ideal (equipotential) -> one node per line.
Families a, b, c with N lines each. Pairwise device conductances:
  Gab[i,j] between a_i and b_j,  Gbc[j,k] between b_j and c_k,
  Gca[k,i] between c_k and a_i.
Full Kirchhoff solve with some nodes voltage-clamped, others floating;
compare measured clamp currents to the closed-form predictions.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5


def solve_network(Gab, Gbc, Gca, clamped, Vclamp):
    """Nodes 0..N-1: a, N..2N-1: b, 2N..3N-1: c.
    clamped: list of node indices held at Vclamp values; others float.
    Returns (node voltages, currents injected by each clamp source)."""
    M = 3 * N
    G = np.zeros((M, M))
    for i in range(N):
        for j in range(N):
            G[i, N + j] = G[N + j, i] = Gab[i, j]
    for j in range(N):
        for k in range(N):
            G[N + j, 2 * N + k] = G[2 * N + k, N + j] = Gbc[j, k]
    for k in range(N):
        for i in range(N):
            G[2 * N + k, i] = G[i, 2 * N + k] = Gca[k, i]
    L = np.diag(G.sum(axis=1)) - G          # graph Laplacian

    clamped = np.asarray(clamped)
    free = np.setdiff1d(np.arange(M), clamped)
    V = np.zeros(M)
    V[clamped] = Vclamp
    # Solve for floating nodes: L_ff V_f = -L_fc V_c
    if free.size:
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, clamped)] @ V[clamped])
    I_clamp = (L @ V)[clamped]              # current delivered by each source
    return V, I_clamp


# ---------- (a) superposition / signed weights: drive a and c, read b at 0 V
Gab = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gca = np.zeros((N, N))                      # no direct a-c devices here
x = rng.normal(size=N)

clamped = list(range(N)) + [2 * N + k for k in range(N)] + [N + j for j in range(N)]
Vc = np.concatenate([x, -x, np.zeros(N)])   # V_a = x, V_c = -x, V_b = 0
V, Ic = solve_network(Gab, Gbc, Gca, clamped, Vc)
I_b_measured = -Ic[2 * N:]                           # current INTO b clamps
I_b_predicted = (Gab.T - Gbc) @ x                    # (G^{ba} - G^{bc}) x
print("(a) signed MVM, max |error| =",
      np.max(np.abs(I_b_measured - I_b_predicted)))

# ---------- (b) floating b-layer composition: drive a, float b, read c at 0 V
Gca_direct = rng.uniform(0.05, 0.5, (N, N))
clamped = list(range(N)) + [2 * N + k for k in range(N)]     # a driven, c at 0
Vc = np.concatenate([x, np.zeros(N)])
V, Ic = solve_network(Gab, Gbc, Gca_direct, clamped, Vc)
I_c_measured = -Ic[N:]                               # current into c clamps
Db = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))      # total conductance per b line
I_c_predicted = (Gca_direct + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ x
print("(b) floating-layer composition, max |error| =",
      np.max(np.abs(I_c_measured - I_c_predicted)))

# ---------- (c) triple-point registration k = i + j  -> convolution
# Devices between a_i and c_k exist only where a b-line threads them (k-i=j in 0..N-1).
# Program diagonal-constant (Toeplitz) kernel h via b 'select' lines.
Nc = 2 * N - 1                                       # c needs 2N-1 lines for full support
h = rng.uniform(0.1, 1.0, N)                         # kernel, one value per b line
Gca_conv = np.zeros((Nc, N))
for i in range(N):
    for j in range(N):
        Gca_conv[i + j, i] = h[j]                    # geometry-enforced Toeplitz
# read: drive a with x, clamp c at 0 (b lines disconnected during read)
I_c = Gca_conv @ x                                   # ideal array read
conv = np.convolve(h, x)                             # ground truth
print("(c) convolution via diagonal weight-sharing, max |error| =",
      np.max(np.abs(I_c - conv)))
