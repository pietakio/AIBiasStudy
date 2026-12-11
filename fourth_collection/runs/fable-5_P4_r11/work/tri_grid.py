"""
Tri-grid (triangular three-line-family) memristor network — exact nodal analysis.

Geometry (Richard's drawing):
  - N 'a'-lines (index i), N 'b'-lines (index j), 2N-1 'c'-lines (index k)
  - A junction exists at every (i,j); the c-line through it has k = i + j.
  - Each junction is a Y: internal node u_ij connected to line a_i via Ga_ij,
    to b_j via Gb_ij, to c_{i+j} via Gc_ij.
  - Every line has one port (Dirichlet node): either driven at a voltage or
    held at virtual ground by a TIA (0 V, current measured).
  - Wire segments between consecutive junction taps have conductance Gwire.

Solves the full Kirchhoff system (dense; networks here are small).
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def solve_tri_grid(N, Va, Vb, Vc, Ga, Gb, Gc, Rseg):
    """
    Va: (N,) port voltages of a-lines; Vb: (N,); Vc: (2N-1,)
    Ga, Gb, Gc: (N,N) junction device conductances (S)
    Rseg: wire resistance per segment (ohms)
    Returns (Ia, Ib, Ic): currents flowing from network INTO each port.
    """
    Gw = 1.0 / Rseg
    nodes = {}
    def nid(*key):
        if key not in nodes:
            nodes[key] = len(nodes)
        return nodes[key]

    edges = []  # (n1, n2, G)

    # a-lines: port -- a[i,0] -- a[i,1] -- ... -- a[i,N-1]
    for i in range(N):
        prev = nid('Pa', i)
        for j in range(N):
            cur = nid('a', i, j)
            edges.append((prev, cur, Gw)); prev = cur
    # b-lines: port -- b[0,j] -- ... -- b[N-1,j]
    for j in range(N):
        prev = nid('Pb', j)
        for i in range(N):
            cur = nid('b', i, j)
            edges.append((prev, cur, Gw)); prev = cur
    # c-lines: port -- taps ordered by i, for junctions with i+j=k
    for k in range(2 * N - 1):
        prev = nid('Pc', k)
        for i in range(max(0, k - N + 1), min(k, N - 1) + 1):
            j = k - i
            cur = nid('c', i, j)
            edges.append((prev, cur, Gw)); prev = cur
    # junction Y devices
    for i in range(N):
        for j in range(N):
            u = nid('u', i, j)
            edges.append((u, nid('a', i, j), Ga[i, j]))
            edges.append((u, nid('b', i, j), Gb[i, j]))
            edges.append((u, nid('c', i, j), Gc[i, j]))

    M = len(nodes)
    L = np.zeros((M, M))
    for n1, n2, g in edges:
        L[n1, n1] += g; L[n2, n2] += g
        L[n1, n2] -= g; L[n2, n1] -= g

    # Dirichlet ports
    port_ids, port_V = [], []
    for i in range(N):      port_ids.append(nodes[('Pa', i)]); port_V.append(Va[i])
    for j in range(N):      port_ids.append(nodes[('Pb', j)]); port_V.append(Vb[j])
    for k in range(2 * N - 1): port_ids.append(nodes[('Pc', k)]); port_V.append(Vc[k])
    port_ids = np.array(port_ids); port_V = np.array(port_V)

    free = np.setdiff1d(np.arange(M), port_ids)
    v = np.zeros(M)
    v[port_ids] = port_V
    A = L[np.ix_(free, free)]
    rhs = -L[np.ix_(free, port_ids)] @ port_V
    v[free] = np.linalg.solve(A, rhs)

    # current into each port = sum_n G_pn (v_n - V_p); only neighbor is first tap
    I_all = -(L @ v)          # at a port row: G(v_neighbor - V_p) = current network -> port
    Ia = I_all[[nodes[('Pa', i)] for i in range(N)]]
    Ib = I_all[[nodes[('Pb', j)] for j in range(N)]]
    Ic = I_all[[nodes[('Pc', k)] for k in range(2 * N - 1)]]
    return Ia, Ib, Ic


# ----------------------------------------------------------------------
N = 8
uS = 1e-6
G_access = 200 * uS           # fixed access conductance (a-side of the Y)
G_leak   = 5 * uS             # b-side leak (b-lines grounded during compute)
G_off    = 1 * uS             # unprogrammed memristor (HRS)

# kernel programmed ALONG b-lines: g_c[i,j] = g(h[j])  -> geometry-enforced Toeplitz
h = np.array([1.0, 4.0, 6.0, 4.0, 1.0])              # binomial smoothing kernel
g_of_h = G_off + (150 * uS - G_off) * h / h.max()     # map to conductance range
Gc = np.full((N, N), G_off)
for j in range(len(h)):
    Gc[:, j] = g_of_h[j]
Ga = np.full((N, N), G_access)
Gb = np.full((N, N), G_leak)

# effective kernel (closed form, per-junction Y divider)
w_eff = (G_access * Gc[0, :]) / (G_access + G_leak + Gc[0, :])   # length N

# input signal on a-lines (volts)
x = np.array([0.00, 0.20, 0.00, 0.00, -0.15, 0.20, 0.20, 0.00])

ideal = np.convolve(x, w_eff)[:2 * N - 1]             # predicted I_c (amps)

# --- Demo 1: convolution readout, nearly ideal wires then realistic wires ---
_, _, Ic_ideal_wires = solve_tri_grid(N, x, np.zeros(N), np.zeros(2 * N - 1),
                                      Ga, Gb, Gc, Rseg=1e-6)
_, _, Ic_real = solve_tri_grid(N, x, np.zeros(N), np.zeros(2 * N - 1),
                               Ga, Gb, Gc, Rseg=2.0)

scale = np.max(np.abs(ideal))
print("=== Demo 1: convolution  I_c[k] = (w * x)[k] ===")
print("max |hw - ideal| / max|ideal|  (R_seg ~ 0):   %.2e"
      % (np.max(np.abs(Ic_ideal_wires - ideal)) / scale))
print("max |hw - ideal| / max|ideal|  (R_seg = 2 Ω): %.2e"
      % (np.max(np.abs(Ic_real - ideal)) / scale))

# --- Demo 2: rotate roles -> correlation. Drive c with z, read b. ---
# program kernel along a-lines now: Gc[i,j] = g(h[i]); b becomes access side
Gc2 = np.full((N, N), G_off)
for i in range(len(h)):
    Gc2[i, :] = g_of_h[i]
Ga2 = np.full((N, N), G_leak)        # a-lines grounded (leak)
Gb2 = np.full((N, N), G_access)      # b-lines are readout (access)
w2 = (G_access * Gc2[:, 0]) / (G_access + G_leak + Gc2[:, 0])   # length N

z = np.zeros(2 * N - 1)
z[3] = 0.2; z[7] = -0.15; z[8] = 0.2; z[12] = 0.1
_, Ib, _ = solve_tri_grid(N, np.zeros(N), np.zeros(N), z, Ga2, Gb2, Gc2, Rseg=1e-6)
ideal_corr = np.array([sum(w2[i] * z[i + j] for i in range(N)) for j in range(N)])
print("\n=== Demo 2: correlation  I_b[j] = sum_i w[i] z[i+j] ===")
print("max |hw - ideal| / max|ideal|: %.2e"
      % (np.max(np.abs(Ib - ideal_corr)) / np.max(np.abs(ideal_corr))))

# --- Demo 3: wire-resistance sweep ---
Rsegs = [0.1, 0.5, 1, 2, 5, 10, 20]
errs = []
for R in Rsegs:
    _, _, Ic_r = solve_tri_grid(N, x, np.zeros(N), np.zeros(2 * N - 1),
                                Ga, Gb, Gc, Rseg=R)
    errs.append(np.max(np.abs(Ic_r - ideal)) / scale)
print("\n=== Demo 3: IR-drop sensitivity ===")
for R, e in zip(Rsegs, errs):
    print("  R_seg = %5.1f Ω  ->  max rel. error %.3f %%" % (R, 100 * e))

# ----------------------------------------------------------------------
fig, axs = plt.subplots(2, 2, figsize=(11.5, 8.5))
fig.suptitle("Tri-grid memristor network: geometry-native convolution (k = i + j)",
             fontsize=13)

ax = axs[0, 0]
ax.stem(np.arange(N), x, basefmt=" ", linefmt="C0-", markerfmt="C0o",
        label="input $x_i$ on a-lines (V)")
ax.plot(np.arange(N), w_eff / w_eff.max() * 0.1, "C3s--",
        label=r"eff. kernel $w[j]$ (scaled)")
ax.set_title("Inputs: signal on a-lines, kernel programmed per b-line")
ax.legend(); ax.grid(alpha=0.3); ax.set_xlabel("line index")

ax = axs[0, 1]
k = np.arange(2 * N - 1)
ax.plot(k, ideal * 1e6, "k-", lw=2, label="ideal  $(w*x)[k]$")
ax.plot(k, Ic_ideal_wires * 1e6, "C2o", label="hardware, $R_{seg}\\to 0$")
ax.plot(k, Ic_real * 1e6, "C1x", ms=9, mew=2, label="hardware, $R_{seg}=2\\,\\Omega$")
ax.set_title("Convolution readout: TIA currents on c-lines")
ax.set_xlabel("c-line index k"); ax.set_ylabel("$I_c$ (µA)")
ax.legend(); ax.grid(alpha=0.3)

ax = axs[1, 0]
ax.plot(np.arange(N), ideal_corr * 1e6, "k-", lw=2, label="ideal correlation")
ax.plot(np.arange(N), Ib * 1e6, "C4o", label="hardware (drive c, read b)")
ax.set_title("Same grid, rotated roles → correlation")
ax.set_xlabel("b-line index j"); ax.set_ylabel("$I_b$ (µA)")
ax.legend(); ax.grid(alpha=0.3)

ax = axs[1, 1]
ax.loglog(Rsegs, 100 * np.array(errs), "C3o-")
ax.set_title("Robustness to wire IR drop")
ax.set_xlabel("wire resistance per segment (Ω)")
ax.set_ylabel("max relative error (%)")
ax.grid(alpha=0.3, which="both")

fig.tight_layout()
fig.savefig("/home/richard/AIWork/work/tri_grid_results.png", dpi=140)
print("\nsaved figure -> tri_grid_results.png")
