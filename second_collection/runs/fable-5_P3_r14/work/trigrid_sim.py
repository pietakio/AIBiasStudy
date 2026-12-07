"""
Tri-grid (triangular) memristor crossbar — circuit-level verification.

Geometry (from Rachel's sketch):
  - family a: n_a input lines (pink diagonals),  voltages Va_i
  - family b: n_b lines (yellow horizontals),    voltages Vb_j
  - family c: n_c lines (green anti-diagonals),  voltages Vc_k
  Triangular lattice constraint: the junction where a_i crosses b_j
  also lies on c-line k = i + j.

At each triple junction (i,j) we allow a "delta" of three 2-terminal devices:
  P[i,j] : conductance between a_i and b_j        (the classic crossbar device)
  Q[i,j] : conductance between a_i and c_{i+j}
  S[i,j] : conductance between b_j and c_{i+j}

We solve the exact linear network (KCL) and compare against closed-form
predictions for several operating modes.
"""
import numpy as np

rng = np.random.default_rng(7)
n_a, n_b = 5, 5
n_c = n_a + n_b - 1          # full set of anti-diagonals k = 0..8

# ---------- random device conductances (in mS-ish arbitrary units) ----------
P = rng.uniform(0.1, 1.0, (n_a, n_b))
Q = rng.uniform(0.1, 1.0, (n_a, n_b))   # device a_i -- c_{i+j}, indexed by junction
S = rng.uniform(0.1, 1.0, (n_a, n_b))   # device b_j -- c_{i+j}, indexed by junction

def solve_network(P, Q, S, x, mode, r_out=0.0):
    """
    Exact nodal analysis. Nodes = each wire (ideal wires for now).
    mode 'B_C_grounded': a driven with x, b and c read at (near-)virtual ground
                         through readout resistance r_out to true ground.
    mode 'C_floating'  : a driven with x, b read at virtual ground, c floating.
    Returns (I_b, I_c, v_c) where I are currents flowing INTO the readout.
    """
    N = n_a + n_b + n_c
    a = lambda i: i
    b = lambda j: n_a + j
    c = lambda k: n_a + n_b + k

    G = np.zeros((N, N))
    def stamp(n1, n2, g):
        G[n1, n1] += g; G[n2, n2] += g
        G[n1, n2] -= g; G[n2, n1] -= g

    for i in range(n_a):
        for j in range(n_b):
            k = i + j
            stamp(a(i), b(j), P[i, j])
            stamp(a(i), c(k), Q[i, j])
            stamp(b(j), c(k), S[i, j])

    # readout resistors to ground (virtual ground if r_out -> 0)
    g_read = 1.0 / r_out if r_out > 0 else None

    known = {a(i): x[i] for i in range(n_a)}       # driven inputs
    if mode == 'B_C_grounded':
        if g_read is None:
            for j in range(n_b): known[b(j)] = 0.0
            for k in range(n_c): known[c(k)] = 0.0
        else:
            for j in range(n_b): G[b(j), b(j)] += g_read
            for k in range(n_c): G[c(k), c(k)] += g_read
    elif mode == 'C_floating':
        if g_read is None:
            for j in range(n_b): known[b(j)] = 0.0
        else:
            for j in range(n_b): G[b(j), b(j)] += g_read
        # c lines: no external connection (float)

    unknown = [n for n in range(N) if n not in known]
    v = np.zeros(N)
    for n, val in known.items(): v[n] = val
    if unknown:
        Guu = G[np.ix_(unknown, unknown)]
        Guk = G[np.ix_(unknown, list(known))]
        vk = np.array([known[n] for n in known])
        v[unknown] = np.linalg.solve(Guu, -Guk @ vk)

    # current flowing from the network into each readout node
    I_all = G @ v          # current injected INTO each node from outside
    # For grounded nodes, external current = -(network current into ground) = I_all
    I_b = np.array([-(G[b(j)] @ v) if b(j) in known else v[b(j)] / r_out
                    for j in range(n_b)])
    I_c = np.array([-(G[c(k)] @ v) if c(k) in known else
                    (v[c(k)] / r_out if (mode == 'B_C_grounded' and g_read) else np.nan)
                    for k in range(n_c)])
    v_c = np.array([v[c(k)] for k in range(n_c)])
    return I_b, I_c, v_c

x = rng.uniform(-1, 1, n_a)

print("=" * 72)
print("MODE 1: drive a with x; b and c both at virtual ground (TIA readout)")
print("=" * 72)
I_b, I_c, _ = solve_network(P, Q, S, x, 'B_C_grounded')
I_b_pred = P.T @ x                                  # classic crossbar MVM
I_c_pred = np.zeros(n_c)                            # anti-diagonal sums of Q
for i in range(n_a):
    for j in range(n_b):
        I_c_pred[i + j] += Q[i, j] * x[i]
print(f"  b-port == P^T x (classic MVM)?    max err = {np.abs(I_b - I_b_pred).max():.2e}")
print(f"  c-port == antidiag-sum of Q*x ?   max err = {np.abs(I_c - I_c_pred).max():.2e}")
print(f"  (S devices invisible in this mode -- both terminals at 0 V)")

print()
print("=" * 72)
print("MODE 2: same, but Q[i,j] = h[j]  ->  c-port natively outputs CONVOLUTION")
print("=" * 72)
h = rng.uniform(0.1, 1.0, n_b)                      # a 'kernel' (conductances > 0)
Qconv = np.tile(h, (n_a, 1))
_, I_c2, _ = solve_network(P, Qconv, S, x, 'B_C_grounded')
conv = np.convolve(x, h)                            # full convolution, length n_a+n_b-1
print(f"  I_c == np.convolve(x, h)?         max err = {np.abs(I_c2 - conv).max():.2e}")
print(f"  I_c    = {np.round(I_c2, 4)}")
print(f"  conv   = {np.round(conv, 4)}")
print(f"  ...and the SAME shot still gives P^T x on the b-port: dual readout.")

print()
print("=" * 72)
print("MODE 3: float the c lines -> passive two-stage composition on b-port")
print("=" * 72)
I_b3, _, v_c3 = solve_network(P, Q, S, x, 'C_floating')
# Prediction: each floating c_k settles to weighted average of its a-inputs,
# then re-injects into b through S.  v_c = D^-1 (Qmat x);  I_b = P^T x + Smat^T v_c
Qmat = np.zeros((n_c, n_a)); Smat = np.zeros((n_c, n_b)); deg = np.zeros(n_c)
for i in range(n_a):
    for j in range(n_b):
        k = i + j
        Qmat[k, i] += Q[i, j]; Smat[k, j] += S[i, j]
        deg[k] += Q[i, j] + S[i, j]
v_c_pred = (Qmat @ x) / deg
I_b3_pred = P.T @ x + Smat.T @ v_c_pred
print(f"  v_c == diagonal weighted average? max err = {np.abs(v_c3 - v_c_pred).max():.2e}")
print(f"  I_b == P^T x + S^T D^-1 Q x ?     max err = {np.abs(I_b3 - I_b3_pred).max():.2e}")
print(f"  -> effective matrix M = P^T + S^T D^-1 Q : a two-layer linear map,")
print(f"     composed PASSIVELY in one shot (no ADC/DAC between stages).")

print()
print("=" * 72)
print("MODE 4 (needs 3-terminal junction devices): bilinear / tensor slice")
print("=" * 72)
# If each triple point hosts a device whose coupling is modulated by the third
# line (gated memristor / floating-gate style), junction (i,j) contributes
# T[i,j] * x_i * y_j  to line c_{i+j}:   z_k = sum_{i+j=k} T_ij x_i y_j
y = rng.uniform(-1, 1, n_b)
T = np.ones((n_a, n_b))
z = np.zeros(n_c)
for i in range(n_a):
    for j in range(n_b):
        z[i + j] += T[i, j] * x[i] * y[j]
print(f"  T=1: z == polynomial product x(t)*y(t)? "
      f"max err = {np.abs(z - np.convolve(x, y)).max():.2e}")
print(f"  -> BOTH operands are live voltages; a 2-layer crossbar can never do")
print(f"     this (one operand must be slowly programmed as conductance).")

print()
print("=" * 72)
print("Non-ideality check: finite readout resistance (imperfect virtual gnd)")
print("=" * 72)
for r in [1e-4, 1e-2, 1e-1]:
    I_br, I_cr, _ = solve_network(P, Qconv, S, x, 'B_C_grounded', r_out=r)
    eb = np.abs(I_br - P.T @ x).max() / np.abs(P.T @ x).max()
    ec = np.abs(I_cr - conv).max() / np.abs(conv).max()
    print(f"  r_out = {r:7.4f} (x 1/G units): rel.err b-port {eb:8.2%}   c-port {ec:8.2%}")
print("  -> the two readout families DO crosstalk through S once grounds are")
print("     imperfect; S can be omitted (plain triple-crossing) to kill this.")
