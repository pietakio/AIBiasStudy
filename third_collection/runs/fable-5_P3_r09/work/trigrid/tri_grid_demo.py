"""
Tri-grid (tripartite) memristor crossbar — full Kirchhoff verification.

Three families of lines a, b, c (N each). Pairwise conductance matrices:
  Gab[i,j] : memristor between line a_i and line b_j
  Gbc[j,k] : between b_j and c_k
  Gac[i,k] : between a_i and c_k
Optional shunt g0 from each c-line to ground.

We build the exact (3N x 3N) Laplacian and solve Kirchhoff's equations,
then compare against the closed-form predictions for each operating mode.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 4

# random memristor conductances, 0.1–1.0 mS
Gab = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))

def laplacian(g0_shunt=0.0):
    """Full conductance Laplacian over nodes [a(0..N-1), b, c]."""
    Da = np.diag(Gab.sum(1) + Gac.sum(1))
    Db = np.diag(Gab.sum(0) + Gbc.sum(1))
    Dc = np.diag(Gac.sum(0) + Gbc.sum(0) + g0_shunt)
    L = np.block([
        [Da,      -Gab,     -Gac    ],
        [-Gab.T,   Db,      -Gbc    ],
        [-Gac.T,  -Gbc.T,    Dc     ],
    ])
    return L

Va = rng.uniform(-0.2, 0.2, N)   # input vector (volts)
Vc = rng.uniform(-0.2, 0.2, N)

idx_a = slice(0, N); idx_b = slice(N, 2*N); idx_c = slice(2*N, 3*N)

def currents_all_clamped(V, g0=0.0):
    """All node voltages known -> terminal currents I = L V."""
    return laplacian(g0) @ V

print("=== Mode 1: broadcast (drive a; b,c at virtual ground) ===")
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = currents_all_clamped(V)
Ib_meas, Ic_meas = -I[idx_b], -I[idx_c]       # current INTO the clamps
print("I_b  measured :", Ib_meas)
print("Gab^T Va      :", Gab.T @ Va)
print("I_c  measured :", Ic_meas)
print("Gac^T Va      :", Gac.T @ Va)
print("max |err|     : %.2e , %.2e" % (np.abs(Ib_meas - Gab.T@Va).max(),
                                       np.abs(Ic_meas - Gac.T@Va).max()))

print("\n=== Mode 2: accumulate (drive a and c; read b at virtual ground) ===")
V = np.concatenate([Va, np.zeros(N), Vc])
Ib_meas = -currents_all_clamped(V)[idx_b]
Ib_pred = Gab.T @ Va + Gbc @ Vc
print("I_b measured        :", Ib_meas)
print("Gab^T Va + Gbc Vc   :", Ib_pred)
print("max |err|           : %.2e" % np.abs(Ib_meas - Ib_pred).max())

print("\n=== Mode 3: float layer c (with shunt g0) -> Schur complement ===")
def mode3_measured(g0):
    """Drive a, clamp b=0, let c float (zero injected current), solve KCL."""
    L = laplacian(g0)
    # Unknowns: Vc.  KCL at c-nodes: L[c,a] Va + L[c,b] 0 + L[c,c] Vc = 0
    Lcc = L[idx_c, idx_c]
    Vc_float = np.linalg.solve(Lcc, -(L[idx_c, idx_a] @ Va))
    Vfull = np.concatenate([Va, np.zeros(N), Vc_float])
    return -(L @ Vfull)[idx_b]

g0 = 5.0
Dc = np.diag(Gac.sum(0) + Gbc.sum(0) + g0)
M_exact  = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T          # Schur complement
Ib_meas  = mode3_measured(g0)
print("I_b measured                      :", Ib_meas)
print("[Gab^T + Gbc (Dc+g0)^-1 Gac^T] Va :", M_exact @ Va)
print("max |err| (exact Schur formula)   : %.2e" % np.abs(Ib_meas - M_exact@Va).max())

print("\n--- matrix fused multiply-add limit:  I_b ~ (Gab^T + (1/g0) Gbc Gac^T) Va ---")
print(f"{'g0 (mS)':>10} {'rel. error of FMA approx':>26}")
for g0 in [5, 20, 100, 500, 2500]:
    Ib = mode3_measured(g0)
    Ib_fma = (Gab.T + (1.0/g0) * Gbc @ Gac.T) @ Va
    rel = np.linalg.norm(Ib - Ib_fma) / np.linalg.norm(Ib)
    print(f"{g0:>10} {rel:>26.3e}")
