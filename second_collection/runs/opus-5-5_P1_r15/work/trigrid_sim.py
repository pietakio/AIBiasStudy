"""
Tri-grid memristor array: nodal-analysis sanity checks.

Geometry: three wire families A_i, B_j, C_k at 60 deg. In a regular triangular
lattice the three families are concurrent, so A_i and B_j meet on line C_{i+j}.
At each triple point we place a "Y" junction: a hidden node connected to each of
the three wires by its own memristor (conductances gA, gB, gC).
A and B are driven with voltages; C lines are held at virtual ground and their
currents are read out (the same readout as a standard crossbar).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 4                      # lines in A and B
K = 2 * N - 1              # C lines needed: k = i + j
gA, gB, gC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens


def solve(Va, Vb):
    """Return currents into each C line (virtual ground) via nodal analysis."""
    I = np.zeros(K)
    # Ideal wires: each hidden node sees fixed voltages, so it can be solved independently.
    for i in range(N):
        for j in range(N):
            k = i + j
            g = np.array([gA[i, j], gB[i, j], gC[i, j]])
            v_hidden = (g[0] * Va[i] + g[1] * Vb[j] + g[2] * 0.0) / g.sum()
            I[k] += g[2] * v_hidden
    return I


# 1) Superposition: is the output linear, with no A x B product term?
Va, Vb = rng.normal(size=N), rng.normal(size=N)
I_both = solve(Va, Vb)
I_sum = solve(Va, 0 * Vb) + solve(0 * Va, Vb)
print("max |I(Va,Vb) - [I(Va,0)+I(0,Vb)]| =", np.abs(I_both - I_sum).max())

# 2) Y-Delta equivalence: the same output from purely pairwise (2-terminal) couplings
S = gA + gB + gC
G_AC = gA * gC / S   # equivalent A-C conductance (Kennelly Y-Delta)
G_BC = gB * gC / S
I_delta = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_delta[i + j] += G_AC[i, j] * Va[i] + G_BC[i, j] * Vb[j]
print("max |I_Y - I_Delta|                =", np.abs(I_both - I_delta).max())

# 3) This is a crossbar with a fixed sparsity pattern: write it as one matrix W
W = np.zeros((K, 2 * N))
for i in range(N):
    for j in range(N):
        W[i + j, i] += G_AC[i, j]
        W[i + j, N + j] += G_BC[i, j]
print("max |W @ [Va;Vb] - I|              =", np.abs(W @ np.r_[Va, Vb] - I_both).max())
print("\nSparsity of W (rows = C lines k, cols = [A_i | B_j]):")
for row in W:
    print("".join("#" if x else "." for x in row))
