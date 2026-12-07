"""
Tri-grid memristor array simulation
-----------------------------------
Geometry (matching Rachel's sketch):
  - N 'a'-lines (pink), N 'b'-lines (yellow), and c-lines (green) along
    anti-diagonals: node (i,j) touches a_i, b_j, and c_{i+j}.
  - Each node is a 3-way star of conductances (ga, gb, gc) -> by Y-Delta
    this is equivalent to three ordinary 2-terminal memristors.

Rails are either DRIVEN at a voltage or held at VIRTUAL GROUND (0 V) by a
transimpedance amplifier that reads the current. Because every node connects
only to rails (never node-to-node), KCL at each node gives its voltage in
closed form; we still verify with a full linear solve for paranoia.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5                 # 5 lines per family, like the sketch (Va0..Va4 etc.)
Kc = 2 * N - 1        # anti-diagonals k = i+j = 0..8 (sketch truncates to 5)

# ---------------------------------------------------------------- core solver
def solve_trigrid(ga, gb, gc, Va=None, Vb=None, Vc=None):
    """Any rail family given as a vector is driven; None => virtual ground.
    Returns node voltages and the current INTO each rail's TIA (for read rails)
    or OUT of the source (for driven rails)."""
    Va_ = np.zeros(N) if Va is None else np.asarray(Va, float)
    Vb_ = np.zeros(N) if Vb is None else np.asarray(Vb, float)
    Vc_ = np.zeros(Kc) if Vc is None else np.asarray(Vc, float)

    I, J = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
    K = I + J
    gtot = ga + gb + gc
    # KCL at node (i,j):  ga(v-Va_i) + gb(v-Vb_j) + gc(v-Vc_k) = 0
    v = (ga * Va_[I] + gb * Vb_[J] + gc * Vc_[K]) / gtot

    Ia = np.array([np.sum(ga[i, :] * (Va_[i] - v[i, :])) for i in range(N)])
    Ib = np.array([np.sum(gb[:, j] * (Vb_[j] - v[:, j])) for j in range(N)])
    Ic = np.zeros(Kc)
    for k in range(Kc):
        mask = (K == k)
        Ic[k] = np.sum(gc[mask] * (Vc_[k] - v[mask]))
    # current flowing INTO a virtual-ground read rail = -I_rail as defined above
    return v, Ia, Ib, Ic

def brute_force_check(ga, gb, gc, Va, Vb, Vc):
    """Full sparse-style KCL solve over all node voltages (rails ideal)."""
    I, J = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
    K = I + J
    Va_ = np.zeros(N) if Va is None else np.asarray(Va, float)
    Vb_ = np.zeros(N) if Vb is None else np.asarray(Vb, float)
    Vc_ = np.zeros(Kc) if Vc is None else np.asarray(Vc, float)
    n = N * N
    A = np.zeros((n, n)); rhs = np.zeros(n)
    for idx in range(n):
        i, j = divmod(idx, N)
        g = ga[i, j] + gb[i, j] + gc[i, j]
        A[idx, idx] = g
        rhs[idx] = ga[i, j]*Va_[i] + gb[i, j]*Vb_[j] + gc[i, j]*Vc_[i+j]
    return (np.linalg.solve(A, rhs)).reshape(N, N)

# random conductances (mS), memristor-ish range
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

x = rng.uniform(-0.2, 0.2, N)   # input voltages on a-lines (signed via diff pairs)
y = rng.uniform(-0.2, 0.2, N)   # second input on b-lines

print("=" * 72)
print("TEST 0: closed-form node voltages vs full KCL solve")
v, *_ = solve_trigrid(ga, gb, gc, Va=x, Vb=y, Vc=None)
v2 = brute_force_check(ga, gb, gc, x, y, None)
print(f"  max |diff| = {np.abs(v - v2).max():.3e}   (should be ~0)")

# ---------------------------------------------------------- effective matrices
def effective_matrix(drive, read):
    """Probe with unit vectors to get the effective linear map drive->read."""
    dimd = N
    M = []
    for t in range(dimd):
        e = np.zeros(dimd); e[t] = 1.0
        kw = {"Va": None, "Vb": None, "Vc": None}; kw[drive] = e
        _, Ia, Ib, Ic = solve_trigrid(ga, gb, gc, **kw)
        out = {"Va": Ia, "Vb": Ib, "Vc": Ic}[read]
        M.append(-out)         # current INTO the TIA at the read rail
    return np.array(M).T

print("=" * 72)
print("TEST 1: one input, TWO matrix products at once (fan-out mode)")
print("  Drive a-lines with x; b-lines and c-lines both at virtual ground.")
M_ab = effective_matrix("Va", "Vb")       # N x N
M_ac = effective_matrix("Va", "Vc")       # Kc x N  (Hankel-masked support!)
_, Ia, Ib, Ic = solve_trigrid(ga, gb, gc, Va=x)
print(f"  ||(-Ib) - M_ab @ x|| = {np.linalg.norm(-Ib - M_ab @ x):.3e}")
print(f"  ||(-Ic) - M_ac @ x|| = {np.linalg.norm(-Ic - M_ac @ x):.3e}")
print("  -> same array, same instant, two different matrices applied to x.")
print("  Support mask of M_ac (nonzero pattern, rows k=0..8, cols i=0..4):")
print((np.abs(M_ac) > 1e-12).astype(int))

print("=" * 72)
print("TEST 2: fused multiply-add  z = M x + N y   (one shot)")
print("  Drive a-lines with x AND b-lines with y; read c-lines.")
N_bc = effective_matrix("Vb", "Vc")
_, Ia, Ib, Ic = solve_trigrid(ga, gb, gc, Va=x, Vb=y)
pred = M_ac @ x + N_bc @ y
print(f"  ||(-Ic) - (M_ac x + N_bc y)|| = {np.linalg.norm(-Ic - pred):.3e}")
print("  -> native z = Mx + Ny, the exact shape of an RNN cell W x + U h.")

print("=" * 72)
print("TEST 3: geometry-native CONVOLUTION on the c-lines")
# Want current on c_k:  I_k = sum_i w_{k-i} x_i = (w * x)[k].
# Node (i,j) contributes alpha_ij * x_i to c_{i+j}, alpha = ga*gc/(ga+gb+gc).
# Program weight sharing along i: make alpha_ij = w_j.
g0 = 1.0                       # mS
w = np.array([0.10, 0.30, 0.45, 0.25, 0.05])      # kernel, w_j < g0/2
ga_c = np.full((N, N), g0)
gb_c = np.full((N, N), g0)
gc_c = np.zeros((N, N))
for j in range(N):             # alpha = g0*gc/(2 g0 + gc) = w_j  =>  solve gc
    gc_c[:, j] = 2 * g0 * w[j] / (g0 - w[j])
ga_s, gb_s, gc_s = ga, gb, gc  # stash
ga, gb, gc = ga_c, gb_c, gc_c
xsig = rng.uniform(0.0, 0.2, N)
_, Ia, Ib, Ic = solve_trigrid(ga, gb, gc, Va=xsig)
ref = np.convolve(xsig, w)
print(f"  kernel w            = {w}")
print(f"  input  x            = {np.round(xsig, 4)}")
print(f"  c-line currents     = {np.round(-Ic, 5)}")
print(f"  np.convolve(x, w)   = {np.round(ref, 5)}")
print(f"  max |err|           = {np.abs(-Ic - ref).max():.3e}")
# bonus: the b-lines are still reading a (uniform) matrix product simultaneously
print(f"  ...and b-lines simultaneously read Ib = {np.round(-Ib, 5)}")
ga, gb, gc = ga_s, gb_s, gc_s

print("=" * 72)
print("TEST 4: six directed access modes (transpose-style reuse)")
modes = [("Va", "Vb"), ("Vb", "Va"), ("Va", "Vc"),
         ("Vb", "Vc")]
for d, r in modes:
    Mm = effective_matrix(d, r)
    print(f"  drive {d} -> read {r}: effective map shape {Mm.shape}, "
          f"||M||_F = {np.linalg.norm(Mm):.3f}")
Mab, Mba = effective_matrix("Va", "Vb"), effective_matrix("Vb", "Va")
print(f"  reciprocity check ||M_ab - M_ba^T|| = "
      f"{np.linalg.norm(Mab - Mba.T):.3e}  (passive network => reciprocal)")
print("=" * 72)
