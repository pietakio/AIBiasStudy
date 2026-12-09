"""
Tri-grid (triangular) memristor array — nodal analysis demo.

Geometry: three wire families a, b, c. Junction (i,j) is a Y-star:
an internal node connected by three memristors to line a_i, line b_j,
and line c_{i+j} (the triple-concurrency constraint i + j - k = 0 that
the triangular geometry enforces).

Demo 1: program the a- and c-side conductances per b-row as kernel h_j.
        Drive voltages on a, hold c at virtual ground, let b float.
        Prediction: I_c = convolution of V_a with h (length 2N-1).

Demo 2: use the b-side memristor as a passive GATE. Sweep g_B on one
        b-line and watch that kernel tap get squeezed (Y->Delta:
        g_ac_eff = gA*gC/(gA+gB+gC)).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5          # lines per family a, b
K = 2 * N - 1  # c-lines needed to thread every diagonal ("full" conv)

def solve_tri_grid(Va, h, gB):
    """Va: (N,) volts on a-lines. h: (N,) kernel in siemens, one per b-row.
    gB: (N,) gate conductance per b-line. c-lines at virtual ground.
    b-lines float. Returns I_c (K,)."""
    nU = N + N * N                      # unknowns: b-line voltages + internal nodes
    G = np.zeros((nU, nU))
    rhs = np.zeros(nU)
    xb = lambda j: j
    xx = lambda i, j: N + i * N + j
    for i in range(N):
        for j in range(N):
            gA = gC = 2.0 * h[j]        # program a/c legs so eff. a->c tap ~ h_j
            gB_ = gB[j]
            r = xx(i, j)
            G[r, r] += gA + gB_ + gC
            rhs[r]  += gA * Va[i]       # a_i is a fixed source
            G[r, xb(j)] -= gB_          # b_j is an unknown (floating line)
            G[xb(j), xb(j)] += gB_      # KCL on floating b-line
            G[xb(j), r] -= gB_
            # c_{i+j} at 0 V: contributes only to the diagonal term (already added)
    sol = np.linalg.solve(G, rhs)
    x = sol[N:].reshape(N, N)
    I_c = np.zeros(K)
    for i in range(N):
        for j in range(N):
            I_c[i + j] += 2.0 * h[j] * x[i, j]   # current into c_{i+j}
    return I_c

# ---- Demo 1: convolution straight out of the geometry ----
rng = np.random.default_rng(7)
Va = rng.uniform(-1, 1, N)                       # signal, volts
h = np.array([0.2, 0.5, 1.0, 0.5, 0.2]) * 1e-3   # kernel, siemens
gB_off = np.full(N, 1e-7)                        # gates "open" (tiny leak)

I_sim = solve_tri_grid(Va, h, gB_off)
I_ideal = np.convolve(Va, h)                     # the math it should match

print("V_a            :", np.round(Va, 3))
print("I_c  simulated :", np.round(I_sim * 1e3, 4), "mA")
print("conv(V_a, h)   :", np.round(I_ideal * 1e3, 4), "mA")
print("max rel. error : {:.2e}".format(
    np.max(np.abs(I_sim - I_ideal)) / np.max(np.abs(I_ideal))))

# ---- Demo 2: third family as a passive gate on kernel taps ----
gBs = np.logspace(-6, -1.3, 40)                  # sweep gate memristor on b-line 2
delta = np.zeros(N); delta[2] = 1.0              # unit impulse -> output = eff. kernel
center_tap = []
for g in gBs:
    gB = gB_off.copy(); gB[2] = g
    I = solve_tri_grid(delta, h, gB)
    center_tap.append(I[4])                      # tap j=2 lands at k = 2+2
center_tap = np.array(center_tap)
analytic = (2*h[2])**2 / (4*h[2] + gBs)          # Y->Delta prediction

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
kk = np.arange(K)
ax[0].stem(kk - 0.08, I_ideal * 1e3, linefmt='C0-', markerfmt='C0o',
           basefmt=' ', label='ideal conv(V_a, h)')
ax[0].stem(kk + 0.08, I_sim * 1e3, linefmt='C3--', markerfmt='C3x',
           basefmt=' ', label='tri-grid circuit')
ax[0].set_xlabel('c-line index k'); ax[0].set_ylabel('I_c (mA)')
ax[0].set_title('Geometry computes convolution\n(i + j = k junction constraint)')
ax[0].legend(); ax[0].axhline(0, color='gray', lw=0.5)

ax[1].semilogx(gBs * 1e3, center_tap / center_tap[0], 'C3.-', label='simulated')
ax[1].semilogx(gBs * 1e3, analytic / analytic[0], 'k--', lw=1,
               label=r'Y$\to\Delta$:  $g_{ac}=\frac{g_Ag_C}{g_A+g_B+g_C}$')
ax[1].set_xlabel('gate memristor $g_B$ on line $b_2$ (mS)')
ax[1].set_ylabel('effective kernel tap $h_2$ (normalized)')
ax[1].set_title('Third family passively gates the kernel')
ax[1].legend()
fig.tight_layout()
fig.savefig('tri_grid_demo.png', dpi=140)
print("saved tri_grid_demo.png")
