"""
Tri-grid crossbar: three wire families a, b, c on a triangular lattice.

Indexing read off Rachel's drawing (N = 5, m = 2):
    node R_ij sits on a_i and b_j, and c_k passes through it iff k = i - j + m.

Checks:
  1. Geometry: count triple points and pair-only crossings.
  2. Linear two-terminal devices: the network is a tripartite graph Laplacian;
     floating the middle layer gives a Schur complement (skip path + two-hop path).
  3. Multiplicative three-terminal devices: uniform array computes cross-correlation.
  4. Nonlinear two-terminal devices: delta vs star wiring. Which one mixes a and c?
"""
import itertools
import numpy as np
from scipy.optimize import fsolve

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2


def k_of(i, j):
    return i - j + m


# ---------------------------------------------------------------- 1. geometry
triple = [(i, j, k_of(i, j)) for i in range(N) for j in range(N) if 0 <= k_of(i, j) < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= k_of(i, j) < N]
print("1. GEOMETRY")
print(f"   triple points: {len(triple)}   formula (3N^2+1)/4 = {(3 * N * N + 1) // 4}")
print(f"   a-b crossings with no c wire: {len(ab_only)} -> {ab_only}")
print(f"   pair-only crossings, all three pairs: {3 * len(ab_only)}")
print(f"   total pairwise crossings: {3 * len(triple) + 3 * len(ab_only)} (= 3N^2 = {3 * N * N})")

# ------------------------------------------ 2. linear devices, delta at each node
# Conductance matrices for each pair of layers. Every pair of wires from two
# different families crosses exactly once, so each matrix is full N x N.
Gab = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))

Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W  # current flowing OUT of each wire's source = L @ V

A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# drive a, hold c at virtual ground, leave b floating (zero net current)
Va = rng.normal(size=N)
Vc = np.zeros(N)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(L[B, B], -(L[B, A] @ Va + L[B, C] @ Vc))  # KCL at floating wires
V = np.concatenate([Va, Vb, Vc])
Ic_direct = (L @ V)[C]
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\n2. LINEAR DEVICES, MIDDLE LAYER FLOATING")
print(f"   max |I_c - (-(Gac^T + Gbc^T Db^-1 Gab^T) Va)| = {np.abs(Ic_direct + M_eff @ Va).max():.2e}")
print(f"   rank of direct path Gac^T: {np.linalg.matrix_rank(Gac.T)}, "
      f"rank of two-hop path: {np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(Db) @ Gab.T)}")

# ---------------------------------- 3. multiplicative three-terminal devices
# Channel between a_i and b_j with conductance g_ij * Vc_k, b held at virtual ground.
a = rng.normal(size=N)
c = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in triple:
    Ib[j] += 1.0 * a[i] * c[k]
print("\n3. MULTIPLICATIVE DEVICES, UNIFORM g")
print(f"   tri-grid I_b            : {np.round(Ib, 4)}")
ref = np.correlate(a, c, mode="same")
print(f"   np.correlate(a,c,'same'): {np.round(ref, 4)}")
print(f"   max difference: {np.abs(Ib - ref).max():.2e}")

# reading on c instead, with a and b as inputs: lagged correlation, centre wire = dot product
Icc = np.zeros(N)
for i, j, k in triple:
    Icc[k] += a[i] * Va[j]
print(f"   reading on c: centre wire c_{m} = {Icc[m]:.6f},  a.b = {a @ Va:.6f}")

# effective matrix seen between a and b is a Hadamard product of stored weights
# with a Toeplitz matrix set by the c voltages
g = rng.uniform(0.1, 1.0, (N, N))
T = np.array([[c[k_of(i, j)] if 0 <= k_of(i, j) < N else 0.0 for j in range(N)] for i in range(N)])
Ib_g = np.zeros(N)
for i, j, k in triple:
    Ib_g[j] += g[i, j] * a[i] * c[k]
print(f"   with stored g: max |I_b - (g o Toeplitz(c))^T a| = {np.abs(Ib_g - (g * T).T @ a).max():.2e}")

# ------------------------------- 4. nonlinear two-terminal devices: delta vs star
beta = 0.3


def f(v, gg=1.0):
    """Two-terminal device with a weak quadratic nonlinearity."""
    return gg * (v + beta * v * v)


def Ib_delta(Va, Vb, Vc):
    """Devices directly between each pair of wires, all wires voltage-driven."""
    out = np.zeros(N)
    for i, j, k in triple:
        out[j] += f(Va[i] - Vb[j]) + f(Vc[k] - Vb[j])
    return out


def Ib_star(Va, Vb, Vc):
    """One internal node per triple point, a device from it to each of the 3 wires."""
    out = np.zeros(N)
    for i, j, k in triple:
        kcl = lambda u: f(Va[i] - u) + f(Vb[j] - u) + f(Vc[k] - u)
        u = fsolve(kcl, (Va[i] + Vb[j] + Vc[k]) / 3, xtol=1e-13)[0]
        out[j] += -f(Vb[j] - u)  # same device, same orientation as in the KCL line
    return out


def mixed_tensor(fun, h=1e-2):
    """H[j,i,k] = d^2 I_b[j] / dVa[i] dVc[k] at the origin (central differences)."""
    H = np.zeros((N, N, N))
    z = np.zeros(N)
    for i, k in itertools.product(range(N), range(N)):
        ea, ec = np.eye(N)[i] * h, np.eye(N)[k] * h
        H[:, i, k] = (fun(ea, z, ec) - fun(ea, z, -ec) - fun(-ea, z, ec) + fun(-ea, z, -ec)) / (4 * h * h)
    return H


Hd = mixed_tensor(Ib_delta)
Hs = mixed_tensor(Ib_star)
support = {(j, i, k) for i, j, k in triple}
nz = {tuple(ix) for ix in np.argwhere(np.abs(Hs) > 1e-3)}
print("\n4. NONLINEAR TWO-TERMINAL DEVICES: a x c MIXING TERM IN I_b")
print(f"   delta wiring: max |d2Ib/dVa dVc| = {np.abs(Hd).max():.2e}")
print(f"   star wiring : max |d2Ib/dVa dVc| = {np.abs(Hs).max():.4f}")
print(f"   star wiring : nonzero entries = {len(nz)}, equal to the triple-point set: {nz == support}")
print(f"   star wiring : value at each triple point = {Hs[0, 0, k_of(0, 0)]:.5f} (analytic -4*beta/9 = {-4 * beta / 9:.5f})")

# same star node, but with a polarity-symmetric device (odd I-V curve)
f_quadratic = f
f = lambda v, gg=1.0: gg * np.sinh(v)
Hodd = mixed_tensor(Ib_star)
print(f"   star wiring, odd (sinh) devices: max |d2Ib/dVa dVc| = {np.abs(Hodd).max():.2e}")
