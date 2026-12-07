"""
Tri-grid (three-wire-family) resistive array: structural analysis + KCL verification.

Geometry
--------
Three families of parallel lines at 60 degrees: a_i, b_j, c_k (i,j,k = 0..L-1).
In a true triangular grid the three lines a_i, b_j, c_k are CONCURRENT
(pass through one point) exactly when  i + j + k = S  (S = L-1 here).
So every device site is a *triple point* indexed by (i, j, k) with i+j+k = S.
Number of sites = number of nonneg integer solutions = L(L+1)/2 (triangular number).

Two device models are tested:

(1) Y-node ("star") cell: each triple point has an internal node m connected to
    a_i, b_j, c_k through conductances ga, gb, gc (the programmable elements).
    Operation: drive a-lines with voltages, hold b- and c-lines at virtual ground
    (TIA readout). Prediction:
        I_c(k) = sum_{i+j = S-k}  [ga*gc/(ga+gb+gc)](i,j,k) * V_a(i)
    i.e. output index k sums over the ANTI-DIAGONAL i+j = S-k  -> convolution
    index structure, hard-wired by geometry.

(2) Delta cell: pairwise two-terminal memristors g_ab, g_bc, g_ca at each triple
    point (3 devices per site).  This variant creates 3-device loops (triangles)
    -> sneak paths when the third family floats. We quantify that.

Verification is by direct Kirchhoff solve (no reuse of the derived formulas).
"""

import numpy as np

rng = np.random.default_rng(7)
L = 5
S = L - 1
sites = [(i, j, S - i - j) for i in range(L) for j in range(L) if S - i - j >= 0]
Ns = len(sites)
print(f"L = {L} lines/family, triple points: {Ns} (formula L(L+1)/2 = {L*(L+1)//2})")

# ---------------------------------------------------------------- model (1): Y-node
# conductances per site (mS-ish arbitrary units)
ga = rng.uniform(0.2, 1.0, Ns)
gb = rng.uniform(0.2, 1.0, Ns)
gc = rng.uniform(0.2, 1.0, Ns)

def ynode_solve(Va, Vb, Vc):
    """Full KCL: unknowns are the Ns internal star nodes; lines are ideal sources.
    Returns currents flowing INTO each b-line and c-line (sign: into the line)."""
    Vm = np.empty(Ns)
    for n, (i, j, k) in enumerate(sites):
        Vm[n] = (ga[n]*Va[i] + gb[n]*Vb[j] + gc[n]*Vc[k]) / (ga[n]+gb[n]+gc[n])
    Ib = np.zeros(L); Ic = np.zeros(L)
    for n, (i, j, k) in enumerate(sites):
        Ib[j] += gb[n]*(Vm[n] - Vb[j])
        Ic[k] += gc[n]*(Vm[n] - Vc[k])
    return Ib, Ic

# effective matrices by unit-vector probing (b and c grounded)
A_eff = np.zeros((L, L))   # I_c = A_eff @ V_a
B_eff = np.zeros((L, L))   # I_b = B_eff @ V_a
for i in range(L):
    e = np.zeros(L); e[i] = 1.0
    Ib, Ic = ynode_solve(e, np.zeros(L), np.zeros(L))
    A_eff[:, i] = Ic
    B_eff[:, i] = Ib

print("\n--- Y-node cell: effective a->c matrix (rows k, cols i) ---")
print(np.array_str(A_eff, precision=3, suppress_small=True))
mask = np.zeros((L, L), dtype=int)
for (i, j, k) in sites:
    mask[k, i] = 1
print("geometric support mask (1 where a line a_i meets line c_k at a triple point):")
print(mask)
assert np.all(A_eff[mask == 0] == 0), "support violation"
print("support check PASSED: A_eff(k,i) nonzero only where i+k <= S (anti-diagonal mask)")

# closed-form prediction vs KCL
A_pred = np.zeros((L, L))
for n, (i, j, k) in enumerate(sites):
    A_pred[k, i] += ga[n]*gc[n]/(ga[n]+gb[n]+gc[n])
print(f"closed-form vs KCL max|diff| = {np.abs(A_pred - A_eff).max():.2e}")

# ---------------------------------------------------------- convolution demo
# Share weights along the b-direction: make the effective site conductance depend
# only on j  ->  I_c(k) = sum_j w(j) * V_a(S-k-j)  = (w * V_a)(S-k)  (true convolution)
w = np.array([0.05, 0.25, 0.4, 0.25, 0.05])          # desired kernel
geff_target = w                                        # per-j effective conductance
ga2 = np.full(Ns, 1.0); gb2 = np.full(Ns, 1.0)
gc2 = np.empty(Ns)
for n, (i, j, k) in enumerate(sites):
    # solve ga*gc/(ga+gb+gc) = w_j for gc given ga=gb=1
    wj = geff_target[j]
    gc2[n] = wj*(2.0)/(1.0 - wj)                       # from gc/(2+gc)=wj
ga, gb, gc = ga2, gb2, gc2                              # reuse solver
x = rng.standard_normal(L)
_, Ic = ynode_solve(x, np.zeros(L), np.zeros(L))
full = np.convolve(w, x)                                # length 2L-1
pred = np.array([sum(w[j]*x[S-k-j] for j in range(L) if 0 <= S-k-j < L) for k in range(L)])
print("\n--- convolution demo (weights shared along b-lines) ---")
print("I_c (KCL)              :", np.array_str(Ic, precision=5))
print("conv prediction        :", np.array_str(pred, precision=5))
print("np.convolve(w,x)[S-k]  :", np.array_str(full[S::-1][:L] if False else np.array([full[S-k] for k in range(L)]), precision=5))
print(f"max|diff| = {np.abs(Ic - pred).max():.2e}")

# ------------------------------------------------- fused dual-MVM (three-port) demo
ga = rng.uniform(0.2, 1.0, Ns); gb = rng.uniform(0.2, 1.0, Ns); gc = rng.uniform(0.2, 1.0, Ns)
va = rng.standard_normal(L); vb = rng.standard_normal(L)
_, Ic_fused = ynode_solve(va, vb, np.zeros(L))
# predicted: I_c = A@va + C@vb with A(k,i), C(k,j) from closed form
A = np.zeros((L, L)); C = np.zeros((L, L))
for n, (i, j, k) in enumerate(sites):
    s = ga[n]+gb[n]+gc[n]
    A[k, i] += ga[n]*gc[n]/s
    C[k, j] += gb[n]*gc[n]/s
print("\n--- fused dual-MVM: drive a AND b, read c in one shot ---")
print(f"max|I_c - (A va + C vb)| = {np.abs(Ic_fused - (A@va + C@vb)).max():.2e}")

# ---------------------------------------------------------------- model (2): Delta
gab = rng.uniform(0.2, 1.0, Ns)
gbc = rng.uniform(0.2, 1.0, Ns)
gca = rng.uniform(0.2, 1.0, Ns)

def delta_solve(Va, c_grounded):
    """Drive a-lines, ground b-lines (read). c-lines float or are grounded.
    Unknowns: c-line voltages (if floating). Returns I_b (into b-lines)."""
    if c_grounded:
        Vc = np.zeros(L)
    else:
        num = np.zeros(L); den = np.zeros(L)
        for n, (i, j, k) in enumerate(sites):
            num[k] += gca[n]*Va[i]           # + gbc*0 from grounded b
            den[k] += gca[n] + gbc[n]
        Vc = num/den
    Ib = np.zeros(L)
    for n, (i, j, k) in enumerate(sites):
        Ib[j] += gab[n]*Va[i] + gbc[n]*Vc[k]
    return Ib

M_ideal = np.zeros((L, L))                   # intended a->b map: sum of gab on sites
for n, (i, j, k) in enumerate(sites):
    M_ideal[j, i] += gab[n]
Mg = np.zeros((L, L)); Mf = np.zeros((L, L))
for i in range(L):
    e = np.zeros(L); e[i] = 1.0
    Mg[:, i] = delta_solve(e, c_grounded=True)
    Mf[:, i] = delta_solve(e, c_grounded=False)
err_f = np.linalg.norm(Mf - M_ideal)/np.linalg.norm(M_ideal)
err_g = np.linalg.norm(Mg - M_ideal)/np.linalg.norm(M_ideal)
print("\n--- Delta cell (3 two-terminal devices per site): sneak paths ---")
print(f"c-lines FLOATING : relative error of a->b map vs intended = {err_f:.3f}")
print(f"c-lines GROUNDED : relative error of a->b map vs intended = {err_g:.1e}")
leak = Mf - M_ideal
print("sneak-path leakage matrix (floating c), note nonzeros OUTSIDE the device mask:")
print(np.array_str(leak, precision=3, suppress_small=True))
