"""Tri-grid crossbar sanity checks, using the indexing in Richard's sketch:
a_i (red), b_j (yellow), c_k (green), 5 wires each, c_k passing through the
a_i/b_j crossings with k = i - j + 2."""
import numpy as np

n, off = 5, 2
rng = np.random.default_rng(0)

# ---------- 1. geometry / combinatorics ----------
triples = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
print("triple points:", len(triples), "| a-b crossings with no c wire:", n * n - len(triples))
print("vertices per b-row:", [sum(1 for t in triples if t[1] == j) for j in range(n)])

# worst-case number of shared wires between two distinct triple points
share = max(sum(x == y for x, y in zip(s, t)) for s in triples for t in triples if s != t)
print("max wires shared by two different vertices:", share)

# ---------- 2. linear case: a triangle of 3 two-terminal memristors per vertex ----------
Gab, Gbc, Gac = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
for i, j, k in triples:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

W = np.block([[np.zeros((n, n)), Gab, Gac],
              [Gab.T, np.zeros((n, n)), Gbc],
              [Gac.T, Gbc.T, np.zeros((n, n))]])
L = np.diag(W.sum(1)) - W          # I = L @ V for all 15 wires
print("\nL symmetric:", np.allclose(L, L.T), "| rank:", np.linalg.matrix_rank(L), "of", 3 * n)

Va = rng.normal(size=n)
V = np.concatenate([Va, np.zeros(2 * n)])      # drive a, virtual-ground b and c
I = L @ V
print("two VMMs from one input:", np.allclose(-I[n:2*n], Gab.T @ Va), np.allclose(-I[2*n:], Gac.T @ Va))

# ---------- 3. float the b layer (no current in or out of b wires) ----------
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Vc = np.zeros(n)
Vb = np.linalg.solve(L[B, B], -(L[B, A] @ Va + L[B, C] @ Vc))   # KCL on floating wires
Ic = L[C, A] @ Va + L[C, B] @ Vb + L[C, C] @ Vc
Db_inv = np.diag(1 / (Gab.sum(0) + Gbc.sum(1)))
print("floating-b transfer = Gac^T + Gbc^T Db^-1 Gab^T :",
      np.allclose(-Ic, (Gac.T + Gbc.T @ Db_inv @ Gab.T) @ Va))
P = Db_inv @ np.hstack([Gab.T, Gbc])            # V_b = P @ [Va; Vc]
print("hidden-layer rows are convex weights (>=0, sum to 1):", bool((P >= 0).all()), np.allclose(P.sum(1), 1))

# ---------- 4. gated 3-terminal device: channel a-b, conductance set by c ----------
x, z = rng.normal(size=n), rng.normal(size=n)
Ib = np.zeros(n)
for i, j, k in triples:
    Ib[j] += z[k] * x[i]                        # unit stored weights
print("\ngated array output :", np.round(Ib, 4))
print("np.correlate(x,z)  :", np.round(np.correlate(x, z, mode="same"), 4))

# same thing with stored weights: effective matrix is G (stored) times a Toeplitz mask (live)
G = rng.uniform(0.1, 1.0, (n, n))
Tz = np.array([[z[i - j + off] if 0 <= i - j + off < n else 0 for j in range(n)] for i in range(n)])
Ib2 = np.zeros(n)
for i, j, k in triples:
    Ib2[j] += G[i, j] * z[k] * x[i]
print("weighted: I_b = (G o Toeplitz(z))^T x :", np.allclose(Ib2, (G * Tz).T @ x))
