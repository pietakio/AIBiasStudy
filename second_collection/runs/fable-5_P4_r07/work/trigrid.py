"""
Tri-grid analog computing — verification of Rachel's triangular memristor grid.

Geometry: three line families A (i=0..n-1), B (j=0..n-1), C (k=0..2n-2),
with a node wherever a_i, b_j, c_k are concurrent, i.e. k = i + j.

Tier 1: passive delta of memristors (G_ab, G_bc, G_ca) at each node.
        Full nodal analysis with Thevenin drivers (source resistance r_s)
        and transimpedance sense lines (input resistance r_tia).
        Check: I_c ≈ G_ca x + G_cb y   (simultaneous two-matrix MVM)

Tier 2: three-terminal (transistor) nodes: gate on A, channel B->C.
        Check: I_c = conv(x, y)  (true bilinear convolution of live signals)
"""
import numpy as np

rng = np.random.default_rng(42)
n = 5                      # matches Rachel's 5x5 sketch
nc = 2 * n - 1             # C-family needs 2n-1 lines to cover the rhombus

# ---------- Tier 1: passive tri-grid, full non-ideal nodal analysis ----------
# random conductances in a realistic memristor range (1 uS .. 100 uS)
def rand_g():
    return 10 ** rng.uniform(-6, -4, size=(n, n))

G_ab, G_bc, G_ca = rand_g(), rand_g(), rand_g()

x = rng.uniform(-0.2, 0.2, n)   # drive on A lines (volts)
y = rng.uniform(-0.2, 0.2, n)   # drive on B lines (volts)

r_s   = 10.0     # driver source resistance (ohm)
r_tia = 10.0     # TIA input resistance (ohm)  -- non-ideal virtual ground

# Unknown node voltages: [A lines (n), B lines (n), C lines (nc)]
N = n + n + nc
A_idx = lambda i: i
B_idx = lambda j: n + j
C_idx = lambda k: 2 * n + k

L = np.zeros((N, N))   # conductance matrix
b = np.zeros(N)        # current injections

def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g
    L[p, q] -= g; L[q, p] -= g

# device stamps: delta at every node (i, j, k=i+j)
for i in range(n):
    for j in range(n):
        k = i + j
        stamp(A_idx(i), B_idx(j), G_ab[i, j])
        stamp(B_idx(j), C_idx(k), G_bc[i, j])
        stamp(C_idx(k), A_idx(i), G_ca[i, j])

# drivers: Thevenin x_i via r_s on A, y_j via r_s on B
for i in range(n):
    L[A_idx(i), A_idx(i)] += 1 / r_s
    b[A_idx(i)] += x[i] / r_s
for j in range(n):
    L[B_idx(j), B_idx(j)] += 1 / r_s
    b[B_idx(j)] += y[j] / r_s
# sense: C lines to ground via r_tia
for k in range(nc):
    L[C_idx(k), C_idx(k)] += 1 / r_tia

v = np.linalg.solve(L, b)
I_c = v[2 * n:] / r_tia        # measured TIA currents

# ideal prediction: I_k = sum_{i+j=k} ( G_ca[i,j]*x[i] + G_bc[i,j]*y[j] )
I_ideal = np.zeros(nc)
for i in range(n):
    for j in range(n):
        I_ideal[i + j] += G_ca[i, j] * x[i] + G_bc[i, j] * y[j]

err = np.linalg.norm(I_c - I_ideal) / np.linalg.norm(I_ideal)
print("=== Tier 1: passive tri-grid, I_c = M2 x + M3 y in one step ===")
print("ideal   (nA):", np.round(I_ideal * 1e9, 2))
print("network (nA):", np.round(I_c * 1e9, 2))
print(f"relative error with r_s={r_s} ohm, r_tia={r_tia} ohm: {err:.2e}")

# does the stored-matrix separation survive worse virtual grounds?
print("\nerror vs TIA input resistance (cross-contamination check):")
for rt in [1, 10, 100, 1000]:
    L2 = L.copy()
    for k in range(nc):
        L2[C_idx(k), C_idx(k)] += 1 / rt - 1 / r_tia
    v2 = np.linalg.solve(L2, b)
    I2 = v2[2 * n:] / rt
    print(f"  r_tia = {rt:5d} ohm -> rel. error {np.linalg.norm(I2 - I_ideal) / np.linalg.norm(I_ideal):.2e}")

# and: same drive, read B lines too (two outputs at once, with C also sensed)
L3 = np.zeros((N, N)); b3 = np.zeros(N)
L[:] = L  # (keep original for clarity; rebuild cleanly)
L3b = np.zeros((N, N))
for i in range(n):
    for j in range(n):
        k = i + j
        for (p, q, g) in [(A_idx(i), B_idx(j), G_ab[i, j]),
                          (B_idx(j), C_idx(k), G_bc[i, j]),
                          (C_idx(k), A_idx(i), G_ca[i, j])]:
            L3b[p, p] += g; L3b[q, q] += g; L3b[p, q] -= g; L3b[q, p] -= g
for i in range(n):
    L3b[A_idx(i), A_idx(i)] += 1 / r_s
    b3[A_idx(i)] += x[i] / r_s
for j in range(n):
    L3b[B_idx(j), B_idx(j)] += 1 / r_tia   # B now sensed, not driven
for k in range(nc):
    L3b[C_idx(k), C_idx(k)] += 1 / r_tia
v3 = np.linalg.solve(L3b, b3)
I_b = v3[n:2 * n] / r_tia
I_c3 = v3[2 * n:] / r_tia
Ib_ideal = G_ab.T @ x
Ic_ideal = np.zeros(nc)
for i in range(n):
    for j in range(n):
        Ic_ideal[i + j] += G_ca[i, j] * x[i]
print("\n=== Tier 1b: one input on A, TWO simultaneous outputs ===")
print(f"I_b = G_ab^T x : rel. error {np.linalg.norm(I_b - Ib_ideal)/np.linalg.norm(Ib_ideal):.2e}")
print(f"I_c = G_ca  x  : rel. error {np.linalg.norm(I_c3 - Ic_ideal)/np.linalg.norm(Ic_ideal):.2e}")

# ---------- Tier 2: three-terminal nodes -> live convolution ----------
print("\n=== Tier 2: transistor nodes (gate on A): I_c = x conv y ===")
gm = 1e-4  # transconductance scale, linearized model: i_bc = gm * x_i * y_j
xs = rng.uniform(-1, 1, n)
ys = rng.uniform(-1, 1, n)
I_conv = np.zeros(nc)
for i in range(n):
    for j in range(n):
        I_conv[i + j] += gm * xs[i] * ys[j]
ref = gm * np.convolve(xs, ys)
print("tri-grid output :", np.round(I_conv * 1e6, 3), "uA")
print("np.convolve ref :", np.round(ref * 1e6, 3), "uA")
print("max |diff|      :", np.max(np.abs(I_conv - ref)))

# party trick: integer multiplication as convolution + carries
a_digits = [1, 2, 3, 4]        # 1234, MSB first
b_digits = [5, 6]              # 56
raw = np.convolve(a_digits, b_digits)       # what the tri-grid outputs
val = 0
for d in raw:                                # carry propagation (digital, cheap)
    val = val * 10 + int(d)
print(f"\n1234 x 56 via tri-grid convolution: raw lanes {raw.tolist()} -> {val} (check: {1234*56})")
