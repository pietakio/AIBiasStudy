"""
Simulation of a "tri-grid" analog array: three wire families a, b, c
on a triangular grid, as in Richard's sketch.

Key geometric fact of a triangular grid: a node where a_i and b_j cross
also lies on exactly one c-line, with index k = i + j (up to orientation).
So the node set is {(i, j, k) : k = i + j}, NOT all (i,j,k) triples.

We test three things:
  1. "Clamp two families, read the third" -> exact one-shot  I_b = Gab^T x + M z
     where M is forced to be Hankel-patterned by the k = i+j constraint.
  2. What happens if the third family floats (sneak paths).
  3. Gated (memtransistor-style) junctions: c-line voltage modulates the
     a-b conductance -> the array multiplies two LIVE vectors: correlation.
"""

import numpy as np

rng = np.random.default_rng(7)
np.set_printoptions(precision=4, suppress=True)

n = 5               # a-lines i=0..4, b-lines j=0..4  (like the sketch)
K = 2 * n - 1       # c-lines k = i+j = 0..8 (the sketch truncates to middle ones)

# Three memristors per node (a "delta" of devices among the 3 wires there).
Gab = rng.uniform(0.1, 1.0, (n, n))   # a_i -- b_j        (units: mS)
Gbc = rng.uniform(0.1, 1.0, (n, n))   # b_j -- c_{i+j}
Gca = rng.uniform(0.1, 1.0, (n, n))   # c_{i+j} -- a_i

x = rng.uniform(-1, 1, n)    # voltages driven on a-lines
z = rng.uniform(-1, 1, K)    # voltages driven on c-lines

print("=" * 70)
print("DEMO 1: passive tri-grid, drive a with x, drive c with z, read b at 0V")
print("=" * 70)

# Direct physical sum: every element sits between two clamped lines,
# so currents superpose exactly (no internal free nodes => no sneak paths).
I_b = np.array([sum(Gab[i, j] * x[i] + Gbc[i, j] * z[i + j] for i in range(n))
                for j in range(n)])

# Ideal decomposition: I_b = Gab^T x + M z, with M Hankel-patterned:
# M[j, k] can only be nonzero where k - j = i is in range  (k = i + j!)
M = np.zeros((n, K))
for j in range(n):
    for i in range(n):
        M[j, i + j] = Gbc[i, j]

I_ideal = Gab.T @ x + M @ z
print("I_b (physical)     :", I_b)
print("Gab^T x + M z      :", I_ideal)
print("max |error|        : %.2e" % np.max(np.abs(I_b - I_ideal)))
print("\nSparsity pattern of M (c -> b coupling), forced by k = i + j:")
print((M != 0).astype(int))

print()
print("=" * 70)
print("DEMO 2: same array but c-lines left FLOATING (sneak-path check)")
print("=" * 70)

# Each floating c_k settles where its KCL balances:
#   sum over nodes on line k of [ Gca*(Vc - x_i) + Gbc*(Vc - 0) ] = 0
Vc = np.zeros(K)
for k in range(K):
    num = den = 0.0
    for i in range(n):
        j = k - i
        if 0 <= j < n:
            num += Gca[i, j] * x[i]
            den += Gca[i, j] + Gbc[i, j]
    Vc[k] = num / den if den > 0 else 0.0

I_b_float = np.array([sum(Gab[i, j] * x[i] + Gbc[i, j] * Vc[i + j]
                          for i in range(n)) for j in range(n)])
I_b_target = Gab.T @ x   # what a plain a->b crossbar would give
err = I_b_float - I_b_target
print("intended Gab^T x   :", I_b_target)
print("with floating c    :", I_b_float)
print("sneak-path error   :", err)
print("relative error     : %.1f %%" % (100 * np.linalg.norm(err) /
                                        np.linalg.norm(I_b_target)))

print()
print("=" * 70)
print("DEMO 3: gated junctions (memtransistor): c-voltage modulates G_ab")
print("=" * 70)

# G_ab_eff(i,j) = g0 + gamma * Vc at that node = g0 + gamma * z[i+j]
g0, gamma = 0.5, 0.2
I_b_gated = np.array([sum((g0 + gamma * z[i + j]) * x[i] for i in range(n))
                      for j in range(n)])

# Prediction: I_b[j] = g0 * sum(x)  +  gamma * sum_i x_i z_{i+j}
#                               = offset + gamma * correlate(z, x)[j]
corr = np.correlate(z, x, mode="valid")        # length n: sum_i z[j+i] x[i]
I_pred = g0 * x.sum() + gamma * corr
print("I_b (gated)        :", I_b_gated)
print("g0*sum(x)+γ*(z⋆x)  :", I_pred)
print("max |error|        : %.2e" % np.max(np.abs(I_b_gated - I_pred)))
print("\n=> one pass of the tri-grid computes the sliding correlation of two")
print("   LIVE analog vectors x and z — a passive crossbar cannot do that.")

print()
print("=" * 70)
print("DEMO 4: triality — read the c-family instead (drive a with x, b at 0)")
print("=" * 70)

# Current into c_k (held at 0) through the Gca elements:
# I_c[k] = sum_{i+j=k} Gca[i,j] * x_i   -> a weighted anti-diagonal sum,
# i.e. a banded/Toeplitz-like operator native to the third port.
I_c = np.zeros(K)
for i in range(n):
    for j in range(n):
        I_c[i + j] += Gca[i, j] * x[i]
print("I_c                :", I_c)
print("Each c output sums one ANTI-DIAGONAL of weighted inputs:")
print("I_c[k] = sum_{i+j=k} Gca[i,j] x_i   (convolution-structured port)")
