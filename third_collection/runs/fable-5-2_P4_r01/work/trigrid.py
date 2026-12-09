"""Tri-grid crossbar sanity checks (ideal wires, 5 wires per family, Rachel's labelling)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: which (a_i, b_j) crossings also sit on a c wire? ---------------------
# From the drawing: c0 runs through R02,R13,R24 and c4 through R20,R31,R42  ->  k = i - j + 2
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print(f"triple points: {len(triple)}   a-b-only crossings: {len(ab_only)} -> {['R%d%d'%p for p in ab_only]}")

# --- 2. Linear two-terminal devices: drive a, float b, read c at virtual ground ---------
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))   # siemens
Va = rng.uniform(-0.2, 0.2, N)
# brute-force nodal analysis: full 3N x 3N Laplacian, unknowns = floating b voltages
L = np.zeros((3*N, 3*N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        stamp(i, N+j, Gab[i, j]); stamp(N+i, 2*N+j, Gbc[i, j]); stamp(i, 2*N+j, Gac[i, j])
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)          # KCL at floating b wires (Vc = 0)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_brute = -(L @ V)[c]                                 # current flowing into the c amplifiers
# closed form: skip path + (normalised) product path
D = np.diag(1 / (Gab.sum(0) + Gbc.sum(1)))
Ic_formula = (Gac.T + Gbc.T @ D @ Gab.T) @ Va
print("Schur-complement formula matches nodal analysis:", np.allclose(Ic_brute, Ic_formula))
print("  |skip term| / |product term| =",
      np.linalg.norm(Gac.T @ Va) / np.linalg.norm(Gbc.T @ D @ Gab.T @ Va))

# --- 3. Three-terminal (gated) node: b = gate, a = drive, c = read ----------------------
av, bv = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
Ik = np.zeros(N)
for i, j, k in triple:
    Ik[k] += av[i] * bv[j]                             # unit weights
ref = np.correlate(av, bv, mode="full")                # lags -4..4
print("c-wire currents == cross-correlation at lags -2..2:", np.allclose(Ik, ref[2:7]))

# same thing with a real-ish triode FET, I = beta*((Vg-Vt)*Vd - Vd^2/2), to see the error
for vd_max in (0.01, 0.05, 0.2):
    Ik = np.zeros(N); beta, Vt = 1.0, 0.5
    for i, j, k in triple:
        Vd, Vg = vd_max * av[i], Vt + bv[j]
        Ik[k] += beta * ((Vg - Vt) * Vd - Vd**2 / 2)
    err = np.linalg.norm(Ik / vd_max - ref[2:7]) / np.linalg.norm(ref[2:7])
    print(f"  triode FET, drive amplitude {vd_max:4.2f} V: relative error {err:.1%}")
