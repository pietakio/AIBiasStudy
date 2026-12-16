import numpy as np
rng = np.random.default_rng(0)
N = 5                      # lines per family (a0..a4, b0..b4, c0..c4)
K0 = 2                     # offset read from the sketch: c-index = i - j + 2
# vertices of the drawing: (a_i, b_j) with a valid c line through them
V = [(i, j, i - j + K0) for i in range(N) for j in range(N) if 0 <= i - j + K0 < N]
print("triple-point vertices:", len(V))            # 19 (hexagon), out of 25 a-b crossings
for k in range(N):
    print(f"  c{k}:", [f"R{i}{j}" for (i, j, kk) in V if kk == k])

# ---------- (1) passive model: three 2-terminal memristors per vertex (delta) ----------
# Nodes: a0..a4 (0-4), b0..b4 (5-9), c0..c4 (10-14). Lines ideal (equipotential).
def node(fam, idx): return {"a": 0, "b": 5, "c": 10}[fam] + idx
Gab, Gbc, Gca = (rng.uniform(1, 10, len(V)) for _ in range(3))   # µS, arbitrary
Y = np.zeros((15, 15))
def stamp(p, q, g):
    Y[p, p] += g; Y[q, q] += g; Y[p, q] -= g; Y[q, p] -= g
for n, (i, j, k) in enumerate(V):
    stamp(node("a", i), node("b", j), Gab[n])
    stamp(node("b", j), node("c", k), Gbc[n])
    stamp(node("c", k), node("a", i), Gca[n])
print("\nnodal admittance matrix symmetric (reciprocal):", np.allclose(Y, Y.T))

# Drive a and b with voltages, hold c at virtual ground, read c currents
va, vb = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
v = np.concatenate([va, vb, np.zeros(N)])
Ic_net = -(Y @ v)[10:15]                     # current flowing INTO virtual-ground c lines
A = np.zeros((N, N)); B = np.zeros((N, N))   # A[i,k] = a-c conductance, B[j,k] = b-c conductance
for n, (i, j, k) in enumerate(V):
    A[i, k] += Gca[n]; B[j, k] += Gbc[n]
print("I_c == A^T va + B^T vb  :", np.allclose(Ic_net, A.T @ va + B.T @ vb))
print("sparsity pattern of A (a-c matrix), a sheared copy of the a-b grid:\n", (A > 0).astype(int))

# Y (star, shared internal node) <-> delta equivalence
ga, gb, gc = 2.0, 3.0, 5.0; s = ga + gb + gc
print("star->delta: G_ab, G_bc, G_ca =", ga*gb/s, gb*gc/s, gc*ga/s, "(bijective for positive g)")

# ---------- (2) active model: three-terminal device per vertex ----------
# a = drain (input x), b = gate (input y), c = source at virtual ground.
# Triode MOSFET / gated memristor: I = k*(Vg - Vt)*Vds  -> bilinear in (x, y)
kgain, Vt = 1.0, 0.0
x = rng.uniform(0, 0.1, N)           # small Vds keeps the device in the triode region
y = rng.uniform(0.5, 1.5, N)         # gate overdrive
Ic = np.zeros(N)
for (i, j, k) in V:
    Ic[k] += kgain * (y[j] - Vt) * x[i]
full = np.correlate(x, y, mode="full")    # lags -(N-1)..(N-1); lag = i - j
lags = np.arange(-(N - 1), N)
print("\nactive tri-grid output  :", np.round(Ic, 5))
print("numpy correlate, lags -2..2:", np.round(full[(lags >= -2) & (lags <= 2)], 5))

# Full linear correlation needs 2N-1 c lines over the full rhombus (all 25 crossings)
Ic_full = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic_full[i - j + N - 1] += y[j] * x[i]
print("full rhombus (9 c lines) == full correlation:", np.allclose(Ic_full, full))
# Wrapped c lines (c = (i-j) mod N) -> circular correlation, a Latin-square incidence
Ic_circ = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ic_circ[(i - j) % N] += y[j] * x[i]
circ = np.array([sum(x[(m + j) % N] * y[j] for j in range(N)) for m in range(N)])
print("wrapped c lines == circular correlation:", np.allclose(Ic_circ, circ))
