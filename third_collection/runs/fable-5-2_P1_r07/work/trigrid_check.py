"""Sanity checks for the tri-grid (three wire families a, b, c meeting at triple points).

Geometry: N lines per family; a_i, b_j, c_k meet at one point iff i + j + k = S.
Each check solves the full Kirchhoff network and compares against a closed form.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
S = 3 * (N - 1) // 2          # = 6 for N = 5 -> hexagonal patch
sites = [(i, j, S - i - j) for i in range(N) for j in range(N) if 0 <= S - i - j < N]
print(f"N={N} lines/family, {3*N} wires, {len(sites)} triple points "
      f"(vs {N*N} crossings in an NxN crossbar; 3N^2/4 = {0.75*N*N})")

A, B, C = range(0, N), range(N, 2 * N), range(2 * N, 3 * N)

def laplacian(Gab, Gbc, Gca):
    """Gab[i,j], Gbc[j,k], Gca[k,i] pairwise conductances (0 where no crossing)."""
    W = np.zeros((3 * N, 3 * N))
    W[np.ix_(A, B)] = Gab; W[np.ix_(B, C)] = Gbc; W[np.ix_(C, A)] = Gca
    W = W + W.T
    return np.diag(W.sum(1)) - W

def solve(L, fixed, free):
    """fixed: {node: voltage}. Returns node voltages and currents injected at every node."""
    v = np.zeros(3 * N)
    idx = list(fixed); v[idx] = list(fixed.values())
    if free:
        v[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, idx)] @ v[idx])
    return v, L @ v      # current flowing INTO the network at each node

# ---- 1. independent pairwise devices at each triple point ------------------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
L = laplacian(Gab, Gbc, Gca)
Va = rng.normal(size=N)

# 1a. drive a, hold b and c at virtual ground -> two MVMs from one input
v, I = solve(L, {**dict(zip(A, Va)), **{n: 0 for n in B}, **{n: 0 for n in C}}, [])
print("1a  two simultaneous MVMs:      ",
      np.allclose(-I[list(B)], Gab.T @ Va), np.allclose(-I[list(C)], Gca @ Va))

# 1b. drive a, FLOAT b, read c at virtual ground -> Schur complement
v, I = solve(L, {**dict(zip(A, Va)), **{n: 0 for n in C}}, list(B))
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("1b  floating-b = Schur compl.:  ", np.allclose(-I[list(C)], M_eff @ Va))
print("    floating b voltages are convex-weighted averages:",
      np.allclose(v[list(B)], np.linalg.inv(Db) @ Gab.T @ Va))

# ---- 2. ONE symmetric device per triple point (the R_ij of the sketch) ------
g = np.zeros((N, N))
for i, j, k in sites:
    g[i, j] = rng.uniform(0.1, 1)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:          # symmetric Y of conductance g  ==  delta of g/3
    Gab[i, j] = Gbc[j, k] = Gca[k, i] = g[i, j] / 3
L = laplacian(Gab, Gbc, Gca)

# 2a. all a and b lines at 1 V, c at ground: c_k reads the anti-diagonal sum i+j = S-k
v, I = solve(L, {**{n: 1 for n in A}, **{n: 1 for n in B}, **{n: 0 for n in C}}, [])
anti = np.array([sum(g[i, j] for i, j, kk in sites if kk == k) for k in range(N)])
print("2a  c-lines read anti-diagonal sums (third projection):",
      np.allclose(-I[list(C)], 2 / 3 * anti))

# 2b. shift-invariant kernel g[i,j] = h[j] -> c-lines read a (truncated) convolution
h = rng.uniform(0.1, 1, N)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j] = Gbc[j, k] = Gca[k, i] = h[j] / 3
L = laplacian(Gab, Gbc, Gca)
v, I = solve(L, {**dict(zip(A, Va)), **{n: 0 for n in B}, **{n: 0 for n in C}}, [])
conv = np.array([sum(h[j] * Va[i] for i, j, kk in sites if kk == k) for k in range(N)])
full = np.convolve(Va, h)      # index m = i + j, and k = S - m
print("2b  c-lines read conv(Va, h):   ", np.allclose(-I[list(C)], conv / 3),
      "| matches np.convolve on i+j = S-k:",
      np.allclose(conv, [full[S - k] for k in range(N)]))

# ---- 3. multiplying three-terminal node: I_c = w * Va * Vb (ideal) ----------
# N a-lines, N b-lines, 2N-1 c-lines so every (i,j) has a c-line k = i + j.
w = np.ones((N, N))
p, q = rng.integers(-3, 4, N), rng.integers(-3, 4, N)
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic[i + j] += w[i, j] * p[i] * q[j]
print("3   multiplier nodes: c-currents = polynomial product coefficients:",
      np.allclose(Ic, np.polymul(p[::-1], q[::-1])[::-1]))
