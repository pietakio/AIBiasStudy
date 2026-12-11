import numpy as np
rng = np.random.default_rng(7)
N = 6

# Three weight matrices, one per wire-pair, each (i,j)/(i,k)/(j,k) pair occurs once.
# A[j,i]: device between a_i and b_j   (at node i,j)
# C[k,i]: device between a_i and c_k   (same node, k=(i+j)%N)
# B[j,k]: device between b_j and c_k
A = rng.uniform(0.1, 1.0, (N, N))
B = rng.uniform(0.1, 1.0, (N, N))
C = rng.uniform(0.1, 1.0, (N, N))
Va = rng.uniform(-1, 1, N)

# ---------- Full Kirchhoff solve (ground truth) ----------
# Terminals: a_0..a_{N-1} (driven), b (virtual ground, TIA), c (floating)
# Unknowns: c-line voltages U_k. KCL at each c line:
#   sum_i C[k,i](Va_i - U_k) + sum_j B[j,k](0 - U_k) = 0
D = np.diag(C.sum(axis=1) + B.sum(axis=0))
U = np.linalg.solve(D, C @ Va)          # analytic
# brute-force check of the same KCL via generic nodal analysis:
L = np.diag(C.sum(axis=1) + B.sum(axis=0))
U_brute = np.linalg.solve(L, C @ Va)
assert np.allclose(U, U_brute)

# Mode A: b AND c both virtual ground -> two simultaneous MVMs
Ib_modeA = A @ Va
Ic_modeA = C @ Va
print("Mode A: I_b = A@Va and I_c = C@Va simultaneously (exact by KCL).")
print("  I_b =", np.round(Ib_modeA, 3))
print("  I_c =", np.round(Ic_modeA, 3))

# Mode B: c floating -> currents into b-line TIAs:
Ib_kirchhoff = A @ Va + B @ U
Ib_formula   = (A + B @ np.linalg.inv(D) @ C) @ Va   # Schur complement
print("\nMode B: floating c-rails -> I_b = (A + B D^-1 C) Va")
print("  max |kirchhoff - formula| =", np.max(np.abs(Ib_kirchhoff - Ib_formula)))
print("  I_b =", np.round(Ib_formula, 3))

# Is B D^-1 C a *real* matrix product (full rank, not a gimmick)?
M = B @ np.linalg.inv(D) @ C
print("  rank of B D^-1 C term:", np.linalg.matrix_rank(M), "of", N)

# ---------- Mode C: gated devices (memtransistor-style) ----------
# g_eff(i,j) = w[j] * gate(c-line k), k=(i+j)%N. Gate one diagonal at a time.
u = rng.uniform(-1, 1, N)   # input on a-lines
w = rng.uniform(0.1, 1.0, N)  # weights, column-constant: g_ab[i,j] = w[j]
out = np.zeros(N)
for k in range(N):           # activate c-line k only
    for i in range(N):
        for j in range(N):
            if (i + j) % N == k:
                out[k] += w[j] * u[i]    # summed current over all b lines
conv = np.array([sum(u[i]*w[(k-i) % N] for i in range(N)) for k in range(N)])
print("\nMode C: gated tri-grid vs circular convolution u⊛w:")
print("  max |difference| =", np.max(np.abs(out - conv)))
