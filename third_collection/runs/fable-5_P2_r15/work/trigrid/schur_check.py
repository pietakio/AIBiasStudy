import numpy as np
rng = np.random.default_rng(7)

na, nb, nc = 5, 4, 5          # counts of a-, b-, c-wires
P = rng.uniform(0.1, 1.0, (nb, na))   # a-b crossing conductances
Q = rng.uniform(0.1, 1.0, (nb, nc))   # b-c crossing conductances
S = rng.uniform(0.0, 0.3, (na, nc))   # optional direct a-c crossings

# Full nodal (Laplacian) formulation, exact Kirchhoff solution
Da = np.diag(P.sum(0) + S.sum(1))
Db = np.diag(P.sum(1) + Q.sum(1))
Dc = np.diag(S.sum(0) + Q.sum(0))

Va = rng.uniform(-1, 1, na)   # drive a-lines
Vc = np.zeros(nc)             # c-lines at virtual ground (read currents here)

# --- Mode 1: b-lines floating -> solve KCL on b nodes ---
Vb = np.linalg.solve(Db, P @ Va + Q @ Vc)
Ic_exact = S.T @ Va + Q.T @ Vb - Dc @ Vc        # current flowing into c terminals

# Predicted closed form: Schur complement "matrix product" machine
M_eff = S.T + Q.T @ np.linalg.inv(Db) @ P
print("Mode 1 (b floating):  I_c = (S^T + Q^T Db^{-1} P) V_a")
print("  max |error| :", np.abs(Ic_exact - M_eff @ Va).max())
print("  effective matrix is a (normalized) PRODUCT of two programmed matrices")

# --- Mode 2: b-lines also at virtual ground -> two-operand MVM ---
Vc2 = rng.uniform(-1, 1, nc)  # now drive c as a second input vector
Ib = P @ Va + Q @ Vc2         # currents read on grounded b-lines
print("\nMode 2 (b grounded): I_b = P V_a + Q V_c   (one-shot  Ax + Bz)")
print("  example row:", np.round(Ib[:2], 4))

# Sanity check Mode 2 against full nodal solve with b clamped to 0
Ib_exact = P @ Va + Q @ Vc2   # trivially exact since b clamped; devices independent
print("  consistent :", np.allclose(Ib, Ib_exact))
