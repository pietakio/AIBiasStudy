"""
Tri-grid (three-line-family) memristor array: circuit model and verification
of candidate operating modes.

Topology: three families of N parallel lines each: a, b, c.
Pairwise crossings carry memristive devices:
    G_ab[i,j]  between a_i and b_j
    G_bc[j,k]  between b_j and c_k
    G_ca[k,i]  between c_k and a_i
The circuit graph is tripartite; every line belongs to TWO crossbars.

Solver: nodes = lines. Each line is driven (voltage source), virtually
grounded (TIA, V=0, current measured), or floating. Solve KCL exactly.
"""
import numpy as np

rng = np.random.default_rng(7)

def build_laplacian(G_ab, G_bc, G_ca):
    N = G_ab.shape[0]
    M = 3 * N  # node order: a_0..a_{N-1}, b_0..b_{N-1}, c_0..c_{N-1}
    W = np.zeros((M, M))
    A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    W[A, B] = G_ab;      W[B, A] = G_ab.T
    W[B, C] = G_bc;      W[C, B] = G_bc.T
    W[C, A] = G_ca;      W[A, C] = G_ca.T  # G_ca[k,i]: c_k <-> a_i
    L = np.diag(W.sum(axis=1)) - W
    return L, W

def solve(G_ab, G_bc, G_ca, driven: dict, vg: list):
    """driven: {node_index: voltage}. vg: nodes held at 0 (TIA).
       Remaining nodes float. Returns (V_all, I_into_TIA at vg nodes)."""
    L, W = build_laplacian(G_ab, G_bc, G_ca)
    M = L.shape[0]
    V = np.zeros(M)
    held = sorted(set(driven) | set(vg))
    for n, v in driven.items():
        V[n] = v
    free = [n for n in range(M) if n not in held]
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, held)] @ V[held])
    # current delivered INTO each vg node by the network (TIA sinks it):
    I_vg = (W @ V)[vg]
    return V, I_vg

def report(name, got, want, tol=1e-10):
    err = np.max(np.abs(got - want)) / max(1e-30, np.max(np.abs(want)))
    print(f"{name:58s} rel.err = {err:.2e}  {'OK' if err < 1e-9 else 'FAIL'}")

N = 5
A_, B_, C_ = list(range(N)), list(range(N, 2*N)), list(range(2*N, 3*N))
G_ab = rng.uniform(0.1, 1.0, (N, N))
G_bc = rng.uniform(0.1, 1.0, (N, N))
G_ca = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)
u = rng.uniform(-1, 1, N)

print("=== Mode 1: drive a, virtual-ground b AND c (dual MVM, one pass) ===")
V, _ = solve(G_ab, G_bc, G_ca, {A_[i]: x[i] for i in range(N)}, B_ + C_)
_, I = solve(G_ab, G_bc, G_ca, {A_[i]: x[i] for i in range(N)}, B_ + C_)
I_b, I_c = I[:N], I[N:]
report("I_b = G_ab^T x", I_b, G_ab.T @ x)
report("I_c = G_ca   x", I_c, G_ca @ x)

print("\n=== Mode 2: drive a and b, virtual-ground c (state update) ===")
drv = {A_[i]: x[i] for i in range(N)} | {B_[j]: u[j] for j in range(N)}
_, I_c = solve(G_ab, G_bc, G_ca, drv, C_)
report("I_c = G_ca x + G_bc^T u", I_c, G_ca @ x + G_bc.T @ u)

print("\n=== Mode 3: drive a, FLOAT b, virtual-ground c (two-hop) ===")
# Prediction: I_c = [G_ca + G_bc^T D^{-1} G_ab^T] x,
#             D = diag(G_ab^T 1 + G_bc 1)   (total conductance on each b line)
_, I_c = solve(G_ab, G_bc, G_ca, {A_[i]: x[i] for i in range(N)}, C_)
D = np.diag(G_ab.T @ np.ones(N) + G_bc @ np.ones(N))
pred = (G_ca + G_bc.T @ np.linalg.inv(D) @ G_ab.T) @ x
report("I_c = (G_ca + G_bc^T D^-1 G_ab^T) x", I_c, pred)
# same, with the direct a-c crossbar switched off (pure normalized product):
Z = np.zeros((N, N))
_, I_c0 = solve(G_ab, G_bc, Z, {A_[i]: x[i] for i in range(N)}, C_)
D0 = np.diag(G_ab.T @ np.ones(N) + G_bc @ np.ones(N))
report("  (G_ca=0): I_c = G_bc^T D^-1 G_ab^T x (normalized 2-layer)",
       I_c0, G_bc.T @ np.linalg.inv(D0) @ G_ab.T @ x)

print("\n=== Mode 4: 3-phase (cyclic) encoding -> complex arithmetic ===")
# Lines: index 0 of each family = input phase, index 1 = output phase.
# Cyclic couplings: every 'phase p -> phase p+1' device = alpha,
#                   every 'phase p -> phase p+2' device = beta  (alpha,beta>=0)
# Encode complex xh as balanced triple V_p = (2/3) Re(xh * w^-p), w=exp(2pi i/3)
# Decode yh = I_0 + w I_1 + w^2 I_2. Prediction: yh = (alpha*w + beta*w^2) xh
w = np.exp(2j * np.pi / 3)

def complex_gain_once(alpha, beta, xh, Nl=2):
    Gab = np.zeros((Nl, Nl)); Gbc = np.zeros((Nl, Nl)); Gca = np.zeros((Nl, Nl))
    # input lines: a0 (phase0), b0 (phase1), c0 (phase2)
    # output lines: a1 (phase0), b1 (phase1), c1 (phase2)
    Gab[0, 1] = alpha   # a0(p0) -> b1(p1): +1
    Gbc[0, 1] = alpha   # b0(p1) -> c1(p2): +1
    Gca[0, 1] = alpha   # c0(p2) -> a1(p0): +1
    Gca[1, 0] = beta    # a0(p0) -> c1(p2): +2   (device c1-a0)
    Gab[1, 0] = beta    # b0(p1) -> a1(p0): +2   (device a1-b0)
    Gbc[1, 0] = beta    # c0(p2) -> b1(p1): +2   (device b1-c0)
    Vp = [(2/3) * (xh * w**(-p)).real for p in range(3)]
    driven = {0: Vp[0], Nl: Vp[1], 2*Nl: Vp[2]}          # a0, b0, c0
    vgs = [1, Nl + 1, 2*Nl + 1]                           # a1, b1, c1
    _, I = solve(Gab, Gbc, Gca, driven, vgs)
    return I[0] + w * I[1] + w**2 * I[2]

xh = 0.7 - 0.4j
alpha, beta = 0.8, 0.3
yh = complex_gain_once(alpha, beta, xh)
report("yh = (alpha*w + beta*w^2) * xh", np.array([yh]),
       np.array([(alpha * w + beta * w**2) * xh]))
print("  -> single tri-grid: complex weights restricted to cone spanned by")
print("     {w, w^2} (arguments 120..240 deg), since alpha,beta >= 0.")

print("\n=== Mode 4b: differential 3-phase (6 lines/element) -> FULL C ===")
# Two input triples carrying +x and -x. lambda = (a+ - a-) w + (b+ - b-) w^2
# {w, w^2} is an R-basis of C  =>  any complex weight, all conductances >= 0.
def complex_gain_diff(lam, xh, Nl=3):
    # solve lam = r1*w + r2*w^2 over the reals, split into +/- parts
    Mb = np.array([[w.real, (w**2).real], [w.imag, (w**2).imag]])
    r1, r2 = np.linalg.solve(Mb, [lam.real, lam.imag])
    a_p, a_m = max(r1, 0), max(-r1, 0)
    b_p, b_m = max(r2, 0), max(-r2, 0)
    Gab = np.zeros((Nl, Nl)); Gbc = np.zeros((Nl, Nl)); Gca = np.zeros((Nl, Nl))
    # line 0: +input, line 1: -input, line 2: output (per family)
    for Gp1, Gp2 in [(None, None)]:
        pass
    # '+1' couplings from +triple (a_p) and -triple (a_m):
    Gab[0, 2] = a_p; Gbc[0, 2] = a_p; Gca[0, 2] = a_p
    Gab[1, 2] = a_m; Gbc[1, 2] = a_m; Gca[1, 2] = a_m
    # '+2' couplings from +triple (b_p) and -triple (b_m):
    Gca[2, 0] = b_p; Gab[2, 0] = b_p; Gbc[2, 0] = b_p
    Gca[2, 1] = b_m; Gab[2, 1] = b_m; Gbc[2, 1] = b_m
    Vp = [(2/3) * (xh * w**(-p)).real for p in range(3)]
    driven = {}
    for fam in range(3):          # a,b,c carry phases 0,1,2
        driven[fam * Nl + 0] = Vp[fam]      # +x
        driven[fam * Nl + 1] = -Vp[fam]     # -x
    vgs = [2, Nl + 2, 2 * Nl + 2]
    _, I = solve(Gab, Gbc, Gca, driven, vgs)
    yh = I[0] + w * I[1] + w**2 * I[2]
    # subtract the minus-triple's '+1'/'+2' contribution sign convention check:
    return yh

for lam in [1.5 + 0.0j, -0.3 + 1.1j, 0.9 - 0.8j, 1j]:
    yh = complex_gain_diff(lam, xh)
    report(f"lam={lam:+.2f}: yh = lam*xh", np.array([yh]), np.array([lam * xh]))

print("\n=== Sanity: power overhead in Mode 2 (a-b crossbar is parasitic) ===")
Vfull, _ = solve(G_ab, G_bc, G_ca, drv, C_)
L, W = build_laplacian(G_ab, G_bc, G_ca)
P_tot = Vfull @ L @ Vfull
# power dissipated only in the 'useful' crossbars (ca and bc):
L2, _ = build_laplacian(np.zeros((N, N)), G_bc, G_ca)
P_use = Vfull @ L2 @ Vfull
print(f"fraction of power burned in the idle a-b crossbar: "
      f"{1 - P_use / P_tot:.1%}")
