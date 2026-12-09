"""Tripartite ("tri-grid") memristor network: full KCL solve vs. closed-form claims.

Three wire families a (Na lines), b (Nb lines), c (Nc lines).
Programmable conductance matrices:
    Gab (Na x Nb), Gcb (Nc x Nb), Gac (Na x Nc)
"""
import numpy as np

rng = np.random.default_rng(7)
Na, Nb, Nc = 5, 4, 6   # deliberately unequal to catch transpose bugs

Gab = rng.uniform(0.1, 1.0, (Na, Nb))   # conductances in mS, say
Gcb = rng.uniform(0.1, 1.0, (Nc, Nb))
Gac = rng.uniform(0.1, 1.0, (Na, Nc))
Va  = rng.uniform(-1, 1, Na)            # input voltages

# ---------------- Mode 2: c-lines floating, b-lines at virtual ground ----
# Unknowns: Vc. KCL at each c-node k:
#   sum_j Gcb[k,j]*(Vc[k]-0) + sum_i Gac[i,k]*(Vc[k]-Va[i]) = 0
Dc = np.diag(Gcb.sum(axis=1) + Gac.sum(axis=0))
Vc_float = np.linalg.solve(Dc, Gac.T @ Va)
Ib_kcl = Gab.T @ Va + Gcb.T @ Vc_float          # current into each grounded b-line

M_eff   = Gab.T + Gcb.T @ np.linalg.solve(Dc, Gac.T)   # claimed effective matrix
Ib_form = M_eff @ Va

print("Mode 2 (floating third family => one-shot 'product + skip'):")
print("  Ib from full KCL solve :", np.round(Ib_kcl, 6))
print("  Ib from  A^T + Gcb^T Dc^-1 Gac^T :", np.round(Ib_form, 6))
print("  max |error| =", np.max(np.abs(Ib_kcl - Ib_form)))

# Compare against a plain crossbar doing only Gab:
print("  (plain-crossbar answer Gab^T Va  :", np.round(Gab.T @ Va, 6), ")")

# ---------------- Mode 3: feedback -> one-shot A^{-1} B ------------------
# Square it up: pair each b-line with one op-amp driving one c-line.
Nb3 = Nc3 = 4
Gab3 = rng.uniform(0.1, 1.0, (Na, Nb3))
Gcb3 = rng.uniform(0.1, 1.0, (Nc3, Nb3))
mu = 1e7                                 # finite op-amp gain: Vc = -mu * Vb
# Unknowns: Vb (b-nodes float into op-amp inputs, which draw no current).
# KCL at b_j: sum_i Gab3[i,j]*(Va[i]-Vb[j]) + sum_k Gcb3[k,j]*(Vc[k]-Vb[j]) = 0
# with Vc = -mu*Vb  (k paired with j identically here via square Gcb3).
A = np.diag(Gab3.sum(axis=0) + Gcb3.sum(axis=0)) + mu * Gcb3.T
Vb = np.linalg.solve(A, Gab3.T @ Va)
Vc_fb = -mu * Vb

Vc_ideal = -np.linalg.solve(Gcb3.T, Gab3.T @ Va)   # claimed: -(Gcb^T)^-1 Gab^T Va
print("\nMode 3 (op-amp feedback through c-family => one-shot A^{-1}B x):")
print("  Vc from finite-gain network solve:", np.round(Vc_fb, 6))
print("  -(Gcb^T)^-1 Gab^T Va             :", np.round(Vc_ideal, 6))
print("  max |error| =", np.max(np.abs(Vc_fb - Vc_ideal)))
print("  residual |Vb| (should -> 0):", np.max(np.abs(Vb)))
