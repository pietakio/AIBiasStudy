"""
Tri-grid (3-partite) memristive crossbar: KCL verification of operating modes.

Topology: three line families a (Na lines), b (Nb), c (Nc).
Devices (conductances) between pairs of lines:
    Gab[i,j] between a_i and b_j
    Gbc[j,k] between b_j and c_k
    Gac[i,k] between a_i and c_k
Each line is an ideal equipotential node (wire resistance neglected).

We solve full nodal analysis (KCL) and compare against closed-form
predictions for three operating modes.
"""
import numpy as np

rng = np.random.default_rng(7)
Na, Nb, Nc = 3, 4, 2

# random positive conductances (mS scale)
Gab = rng.uniform(0.1, 1.0, (Na, Nb))
Gbc = rng.uniform(0.1, 1.0, (Nb, Nc))
Gac = rng.uniform(0.1, 1.0, (Na, Nc))

Va = rng.uniform(-1, 1, Na)
Vc_drive = rng.uniform(-1, 1, Nc)

def solve_network(Gab, Gbc, Gac, driven, voltages):
    """Full nodal analysis.
    driven: dict family->bool array (True = voltage source attached)
    voltages: dict family->array of source values (ignored where not driven)
    Returns node voltages and source currents (current INTO each driven line).
    Node ordering: a (0..Na-1), b (Na..Na+Nb-1), c (...).
    """
    N = Na + Nb + Nc
    # build Laplacian of the conductance graph
    L = np.zeros((N, N))
    def add(g, i, j):
        L[i, i] += g; L[j, j] += g; L[i, j] -= g; L[j, i] -= g
    for i in range(Na):
        for j in range(Nb):
            add(Gab[i, j], i, Na + j)
    for j in range(Nb):
        for k in range(Nc):
            add(Gbc[j, k], Na + j, Na + Nb + k)
    for i in range(Na):
        for k in range(Nc):
            add(Gac[i, k], i, Na + Nb + k)

    fixed = np.zeros(N, bool)
    vfix = np.zeros(N)
    fam_slice = {'a': slice(0, Na), 'b': slice(Na, Na + Nb),
                 'c': slice(Na + Nb, N)}
    for fam in 'abc':
        s = fam_slice[fam]
        d = driven.get(fam, np.zeros({'a':Na,'b':Nb,'c':Nc}[fam], bool))
        fixed[s] = d
        if fam in voltages:
            vfix[s] = np.where(d, voltages[fam], 0.0)

    free = ~fixed
    # L_ff V_f = -L_fd V_d
    Vfree = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ vfix[fixed])
    V = vfix.copy()
    V[free] = Vfree
    I_into_sources = (L @ V)  # current delivered BY each source into network
    return V, I_into_sources, fam_slice

ok = lambda x, y: np.allclose(x, y, rtol=1e-10, atol=1e-12)

# ---------- MODE 1: drive a; b and c at virtual ground (0 V) ----------
driven = {'a': np.ones(Na, bool), 'b': np.ones(Nb, bool), 'c': np.ones(Nc, bool)}
volts = {'a': Va, 'b': np.zeros(Nb), 'c': np.zeros(Nc)}
V, I, fs = solve_network(Gab, Gbc, Gac, driven, volts)
Ib = -I[fs['b']]   # current flowing INTO the b virtual grounds
Ic = -I[fs['c']]
print("MODE 1 (b,c virtual ground): two simultaneous MVMs from one input")
print("  Ib == Gab^T Va :", ok(Ib, Gab.T @ Va))
print("  Ic == Gac^T Va :", ok(Ic, Gac.T @ Va))

# ---------- MODE 2: drive a and c; read b at virtual ground ----------
volts = {'a': Va, 'b': np.zeros(Nb), 'c': Vc_drive}
V, I, fs = solve_network(Gab, Gbc, Gac, driven, volts)
Ib = -I[fs['b']]
print("\nMODE 2 (a,c driven; b virtual ground): fused sum of two MVMs")
print("  Ib == Gab^T Va + Gbc Vc :", ok(Ib, Gab.T @ Va + Gbc @ Vc_drive))

# ---------- MODE 3: a driven, b FLOATING, c virtual ground, Gac off ----------
Gac_off = np.zeros_like(Gac)   # a-c devices programmed to high resistance
driven3 = {'a': np.ones(Na, bool), 'b': np.zeros(Nb, bool), 'c': np.ones(Nc, bool)}
volts3 = {'a': Va, 'c': np.zeros(Nc)}
V, I, fs = solve_network(Gab, Gbc, Gac_off, driven3, volts3)
Ic = -I[fs['c']]
# closed form: Vb = D^-1 Gab^T Va, D = diag(col-sums of Gab + row-sums of Gbc)
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
Ic_pred = Gbc.T @ np.linalg.inv(D) @ Gab.T @ Va
print("\nMODE 3 (b floating): one-shot chained product with built-in normalization")
print("  Ic == Gbc^T D^-1 Gab^T Va :", ok(Ic, Ic_pred))
print("  Vb (floating) :", np.round(V[fs['b']], 4))
print("  Ic            :", np.round(Ic, 5))

# ---------- Shared-node (Y-junction) variant: star-delta check ----------
import itertools
print("\nY-JUNCTION variant: effective pairwise coupling (star->delta)")
ga, gb, gc = 0.7, 0.3, 0.9
# 3 nodes a,b,c joined via center node m
L4 = np.zeros((4, 4))
for (n, g) in [(0, ga), (1, gb), (2, gc)]:
    L4[n, n] += g; L4[3, 3] += g; L4[n, 3] -= g; L4[3, n] -= g
# eliminate center node (Schur complement) -> effective 3-node Laplacian
Leff = L4[:3, :3] - np.outer(L4[:3, 3], L4[3, :3]) / L4[3, 3]
print("  G_ab_eff =", -Leff[0, 1], " expected ga*gb/(ga+gb+gc) =", ga*gb/(ga+gb+gc))
