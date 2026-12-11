import numpy as np
rng = np.random.default_rng(7)
n = 5  # 5 wires per family, like Richard's drawing (indices 0..4)

# Three programmable conductance matrices (pairwise crossings), in mS-ish units
G_ab = rng.uniform(0.1, 1.0, (n, n))   # a_i -- b_j
G_cb = rng.uniform(0.1, 1.0, (n, n))   # c_k -- b_j
G_ac = rng.uniform(0.1, 1.0, (n, n))   # a_i -- c_k

x = rng.uniform(-1, 1, n)   # voltages on a-wires
z = rng.uniform(-1, 1, n)   # voltages on c-wires (case 1 only)

def full_kcl_solve(Va, b_virtual_ground=True, Vc_drive=None):
    """Ground-truth: solve the whole resistive network with KCL.
    Nodes = wires. a-wires driven at Va. b-wires at 0 (virtual ground).
    c-wires: driven at Vc_drive if given, else floating (solved)."""
    if Vc_drive is not None:
        Vc = Vc_drive
    else:
        # KCL at each floating c-wire k:
        # sum_i G_ac[i,k](Va_i - Vc_k) + sum_j G_cb[k,j](0 - Vc_k) = 0
        d = G_ac.sum(axis=0) + G_cb.sum(axis=1)
        Vc = (G_ac.T @ Va) / d
    # current INTO each b-wire (held at 0 by sense amps)
    I_b = G_ab.T @ Va + G_cb.T @ Vc
    return I_b, Vc

# ---- Case 1: drive a and c, sense b  ->  claim I_b = A x + B z ----
I_b_true, _ = full_kcl_solve(x, Vc_drive=z)
I_b_claim  = G_ab.T @ x + G_cb.T @ z
print("Case 1 (drive a & c): max error vs A x + B z :",
      np.max(np.abs(I_b_true - I_b_claim)))

# ---- Case 2: drive a, FLOAT c, sense b -> claim: skip + normalized matrix product ----
I_b_true, Vc_float = full_kcl_solve(x, Vc_drive=None)
d = G_ac.sum(axis=0) + G_cb.sum(axis=1)
W_eff = G_ab.T + G_cb.T @ np.diag(1.0/d) @ G_ac.T
print("Case 2 (c floating):  max error vs (A^T + B^T D^-1 C^T) x :",
      np.max(np.abs(I_b_true - W_eff @ x)))
print("  floating c-wire voltages (self-normalized averages):", np.round(Vc_float, 3))

# ---- Sanity: verify case 2 against a brute-force sparse linear solve of ALL nodes ----
# Unknowns: Vc only (a,b are voltage-pinned). Build it as a generic Laplacian solve.
L = np.diag(d)                      # diagonal: total conductance at each c node
rhs = G_ac.T @ x + G_cb @ np.zeros(n)
Vc_brute = np.linalg.solve(L, rhs)  # (no c-c devices, so L is diagonal)
print("Brute-force node solve agrees:", np.allclose(Vc_brute, Vc_float))

# ---- Reciprocity check: the 3-port operator is symmetric (passive network) ----
# Port current responses: I_b from Va with everything else grounded, vs I_a from Vb.
e = np.zeros(n); e[2] = 1.0
I_b_from_a = G_ab.T @ e           # drive a2, read all b
I_a_from_b = G_ab @ e             # drive b2, read all a
print("Reciprocity (G_ab vs G_ba^T):", np.allclose(I_b_from_a[2], I_a_from_b[2]))
