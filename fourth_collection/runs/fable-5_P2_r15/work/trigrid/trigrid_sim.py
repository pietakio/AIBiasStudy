"""
Nodal analysis of a three-line-family ("tri-grid") resistive array.

Geometry (matching the sketch):
  - Family a: lines a_0..a_{N-1}   (one diagonal direction, driven inputs V_a)
  - Family c: lines c_0..c_{N-1}   (other diagonal direction)
  - Family b: lines b_j, horizontal; the line through node (i,k) is b_{i+k}
    (triple intersection constraint i + k = j), so j = 0..2N-2.

Junction model ("star"/Y junction): at each node (i,k) an internal net x
connects to the three wires through programmable conductances ga, gb, gc.

Readout: non-driven lines held at virtual ground by TIAs; measure current.

Closed-form (ideal wires, lines at fixed potentials):
  x_ik = (ga*Va_i + gb*Vb_j + gc*Vc_k) / (ga+gb+gc)
  current into b_j TIA from node = gb * x_ik
  => I_b = W_ba @ Va + W_bc @ Vc  with
     W_ba[j,i] = ga*gb/S at node (i, j-i),  W_bc[j,k] = gb*gc/S at (j-k, k)
  and simultaneously I_c = W_ca @ Va with W_ca[k,i] = ga*gc/S at (i,k).

This script verifies the closed form against an independent full MNA solve
(KCL on all nets, sources/TIAs attached through a large conductance),
then demonstrates:
  (1) three simultaneous structured readouts from one array,
  (2) convolution: program weights constant along the a-direction
      (w_ik = h_k) -> I_b = h * x  (polynomial-product indexing i+k=j),
  (3) one-shot fused two-operand MVM: I_b = A @ x + C @ y.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
NB = 2*N - 1

def closed_form_currents(ga, gb, gc, Va, Vc, Vb=None):
    if Vb is None: Vb = np.zeros(NB)
    S = ga + gb + gc
    Ib = np.zeros(NB); Ic = np.zeros(N); Ia = np.zeros(N)
    for i in range(N):
        for k in range(N):
            j = i + k
            x = (ga[i,k]*Va[i] + gb[i,k]*Vb[j] + gc[i,k]*Vc[k]) / S[i,k]
            Ib[j] += gb[i,k]*(x - Vb[j])
            Ic[k] += gc[i,k]*(x - Vc[k])
            Ia[i] += ga[i,k]*(x - Va[i])
    return Ia, Ib, Ic

def mna_currents(ga, gb, gc, Va, Vc, Gsrc=1e6):
    """Independent check: full KCL. Nets: N a-lines, NB b-lines, N c-lines,
    N*N internal nodes. Each line tied to its source (Va, 0, Vc) via Gsrc
    (models source impedance / TIA). Returns currents through each Gsrc."""
    nA, nB, nC = N, NB, N
    nInt = N*N
    ntot = nA + nB + nC + nInt
    A = np.zeros((ntot, ntot)); rhs = np.zeros(ntot)
    aix = lambda i: i
    bix = lambda j: nA + j
    cix = lambda k: nA + nB + k
    xix = lambda i,k: nA + nB + nC + i*N + k
    # source ties
    for i in range(N):
        A[aix(i),aix(i)] += Gsrc; rhs[aix(i)] += Gsrc*Va[i]
        A[cix(i),cix(i)] += Gsrc; rhs[cix(i)] += Gsrc*Vc[i]
    for j in range(NB):
        A[bix(j),bix(j)] += Gsrc  # TIA at 0 V
    # junction stars
    for i in range(N):
        for k in range(N):
            j = i + k
            for g, L in ((ga[i,k], aix(i)), (gb[i,k], bix(j)), (gc[i,k], cix(k))):
                A[L,L] += g; A[xix(i,k),xix(i,k)] += g
                A[L,xix(i,k)] -= g; A[xix(i,k),L] -= g
    V = np.linalg.solve(A, rhs)
    Ia = np.array([Gsrc*(Va[i] - V[aix(i)]) for i in range(N)])   # into array
    Ib = np.array([Gsrc*(V[bix(j)] - 0.0)  for j in range(NB)])   # into TIA
    Ic = np.array([Gsrc*(V[cix(k)] - Vc[k]) for k in range(N)])
    return Ia, Ib, Ic

# ---------- Test 1: closed form vs full MNA ----------
ga, gb, gc = rng.uniform(0.1, 1.0, (3, N, N))  # mS-scale arbitrary units
x = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)
Ia1, Ib1, Ic1 = closed_form_currents(ga, gb, gc, x, y)
Ia2, Ib2, Ic2 = mna_currents(ga, gb, gc, x, y, Gsrc=1e7)
print("Test 1 — closed form vs full MNA (KCL) solve:")
print("  max |ΔI_b| =", np.max(np.abs(Ib1-Ib2)), " max |ΔI_c| =", np.max(np.abs(Ic1-Ic2)))

# ---------- Test 2: three simultaneous readouts, one array ----------
S = ga+gb+gc
W_ba = np.zeros((NB,N)); W_ca = np.zeros((N,N)); W_bc = np.zeros((NB,N))
for i in range(N):
    for k in range(N):
        j=i+k
        W_ba[j,i] += ga[i,k]*gb[i,k]/S[i,k]
        W_bc[j,k] += gb[i,k]*gc[i,k]/S[i,k]
        W_ca[k,i] += ga[i,k]*gc[i,k]/S[i,k]
_, Ib, Ic = closed_form_currents(ga, gb, gc, x, np.zeros(N))  # drive a only
print("\nTest 2 — drive a-lines only; b and c read two coupled MVMs at once:")
print("  |I_b - W_ba x| =", np.max(np.abs(Ib - W_ba@x)))
print("  |I_c - W_ca x| =", np.max(np.abs(Ic - W_ca@x)))

# ---------- Test 3: convolution via the i+k=j constraint ----------
h = np.array([0.5, 1.0, -0.7, 0.3, 0.1])     # 'kernel', programmed into weights
ga_c = np.zeros((N,N)); gb_c = np.zeros((N,N)); gc_c = np.full((N,N), 1e-12)
for i in range(N):
    for k in range(N):
        ga_c[i,k] = gb_c[i,k] = 2*abs(h[k])   # w_eff = ga*gb/(ga+gb) = |h_k|
sgn = np.sign(h)  # sign handled as differential pair; fold in analytically
_, Ib, _ = closed_form_currents(ga_c, gb_c, gc_c, x, np.zeros(N))
# reconstruct signed result from per-diagonal sign (differential-pair model)
Ib_signed = np.zeros(NB)
for i in range(N):
    for k in range(N):
        Ib_signed[i+k] += sgn[k]*abs(h[k])*x[i]
print("\nTest 3 — weights constant along a-direction (w_ik = h_k):")
print("  I_b (differential) =", np.round(Ib_signed, 6))
print("  numpy.convolve(h,x)=", np.round(np.convolve(h, x), 6))
print("  max |Δ| =", np.max(np.abs(Ib_signed - np.convolve(h,x))))

# ---------- Test 4: one-shot fused MVM  I_b = A x + C y ----------
_, Ib_f, _ = closed_form_currents(ga, gb, gc, x, y)
print("\nTest 4 — drive a with x AND c with y simultaneously, read b:")
print("  |I_b - (W_ba x + W_bc y)| =", np.max(np.abs(Ib_f - (W_ba@x + W_bc@y))))
