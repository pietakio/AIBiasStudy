import numpy as np
rng = np.random.default_rng(7)

Na, Nb, Nc = 5, 5, 5
# random memristor conductance matrices between the three rail families
Gab = rng.uniform(0.1, 1.0, (Nb, Na))   # b<-a devices
Gca = rng.uniform(0.1, 1.0, (Nc, Na))   # c<-a devices
Gbc = rng.uniform(0.1, 1.0, (Nb, Nc))   # b<-c devices
Va  = rng.uniform(-1, 1, Na)

# ---- Full nodal (KCL) solve: a driven, b virtual ground, c floating ----
# unknowns: Vc. KCL at each c node: sum_i Gca[k,i](Va_i - Vc_k) + sum_j Gbc[j,k](0 - Vc_k) = 0
Dc = np.diag(Gca.sum(axis=1) + Gbc.sum(axis=0))
Vc_exact = np.linalg.solve(Dc, Gca @ Va)
Ib_exact = Gab @ Va + Gbc @ Vc_exact       # current into virtual-ground b rails

# ---- Closed-form claim: Ib = (Gab + Gbc Dc^-1 Gca) Va ----
M = Gab + Gbc @ np.linalg.inv(Dc) @ Gca
Ib_formula = M @ Va
print("Schur-complement formula max error:", np.max(np.abs(Ib_exact - Ib_formula)))

# ---- Sanity: fully independent brute-force solve of the whole resistor graph ----
# nodes = [a (fixed), b (fixed 0 via ideal TIA), c (free)]; solve only free nodes -> same thing,
# so instead check limiting behavior: clamp c to ground with huge termination -> product term dies
gt = 1e9
Dc_t = Dc + gt*np.eye(Nc)
M_clamped = Gab + Gbc @ np.linalg.inv(Dc_t) @ Gca
print("clamped-c result equals plain crossbar Gab:", np.allclose(M_clamped, Gab, atol=1e-6))

# ---- Low-rank demo: only 2 c-rails -> product term rank 2 ----
Nc2 = 2
Gca2 = rng.uniform(0.1, 1.0, (Nc2, Na)); Gbc2 = rng.uniform(0.1, 1.0, (Nb, Nc2))
Dc2 = np.diag(Gca2.sum(axis=1) + Gbc2.sum(axis=0))
P = Gbc2 @ np.linalg.inv(Dc2) @ Gca2
print("product-term singular values (Nc=2):", np.round(np.linalg.svd(P, compute_uv=False), 4))

# ---- Three orientations of the SAME array give different effective matrices ----
def eff(Gro, Grf, Gfo_from_drive):  # read<-drive direct, read<-float, float<-drive
    D = np.diag(Gfo_from_drive.sum(axis=1) + Grf.sum(axis=0))
    return Gro + Grf @ np.linalg.inv(D) @ Gfo_from_drive
M_ab = eff(Gab, Gbc, Gca)        # drive a, read b, float c
M_ac = eff(Gca, Gbc.T, Gab)      # drive a, read c, float b
M_bc = eff(Gbc.T, Gca, Gab.T)    # drive b, read c, float a
for name, X in [("M_ab",M_ab),("M_ac",M_ac),("M_bc",M_bc)]:
    print(name, "||.||_F =", round(np.linalg.norm(X),4))
