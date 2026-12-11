"""
Tri-grid (tripartite) resistive network analysis.

Three wire families: a-lines (driven, voltages x), b-lines, c-lines.
Conductance matrices: Gab[i,j] between a_i and b_j
                      Gbc[j,k] between b_j and c_k
                      Gac[i,k] between a_i and c_k

Experiment 1: drive a-lines, hold c-lines at virtual ground (sense currents),
              let b-lines FLOAT. Claim: the measured c-currents are

    I_c = (Gbc^T D^{-1} Gab^T + Gac^T) x,   D = diag(row-degrees of b)

i.e. a *matrix product* (normalized) plus a skip connection, computed in one
passive step. Verify against a full Kirchhoff/Laplacian solve of the whole
network (the "SPICE-level" ground truth).

Experiment 2: triple-point geometry with gated (three-terminal) devices.
In a triangular lattice, lines a_i, b_j, c_k are concurrent with k = (j - i) mod n.
If the c-line gates the a->b conductance, G_ij = G0 * g(z_{(j-i) mod n}),
then I_b = G0 * (x circularly convolved with g(z)). Verify vs FFT convolution.
"""
import numpy as np
rng = np.random.default_rng(42)

# ---------- Experiment 1: passive tri-grid, floating middle layer ----------
n, m, p = 6, 5, 7          # numbers of a, b, c lines (deliberately unequal)
Gab = rng.uniform(0.1, 1.0, (n, m))   # siemens
Gbc = rng.uniform(0.1, 1.0, (m, p))
Gac = rng.uniform(0.1, 1.0, (n, p))
x   = rng.uniform(-1, 1, n)           # input voltages on a-lines

# --- Ground truth: full Laplacian solve of the tripartite network ---
N = n + m + p
L = np.zeros((N, N))
def add_edge(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i in range(n):
    for j in range(m): add_edge(i, n + j, Gab[i, j])
for j in range(m):
    for k in range(p): add_edge(n + j, n + m + k, Gbc[j, k])
for i in range(n):
    for k in range(p): add_edge(i, n + m + k, Gac[i, k])

V = np.zeros(N)
V[:n] = x                 # a-lines driven
# c-lines clamped to 0 (virtual ground); b-lines floating -> KCL at b nodes:
b_idx = np.arange(n, n + m)
c_idx = np.arange(n + m, N)
Lbb = L[np.ix_(b_idx, b_idx)]
rhs = -L[np.ix_(b_idx, np.r_[0:n])] @ x   # c-voltages are 0, contribute nothing
Vb = np.linalg.solve(Lbb, rhs)
V[b_idx] = Vb
# Current pulled out of each c terminal by its clamp = (L V) at c nodes, negated
I_c_truth = -(L @ V)[c_idx]

# --- Closed-form claim ---
d = Gab.sum(axis=0) + Gbc.sum(axis=1)     # total conductance hanging on each b line
Dinv = np.diag(1.0 / d)
M_eff = Gbc.T @ Dinv @ Gab.T + Gac.T      # effective matrix of the whole network
I_c_formula = M_eff @ x

print("=== Experiment 1: floating-middle-layer tri-grid ===")
print("max |truth - formula| =", np.max(np.abs(I_c_truth - I_c_formula)))
print("I_c (ground truth):", np.round(I_c_truth, 6))
print("I_c (closed form) :", np.round(I_c_formula, 6))

# Also: the floating b-line voltages are a conductance-weighted average
# (divisive normalization) of the inputs:
Vb_formula = Dinv @ Gab.T @ x
print("floating V_b match:", np.max(np.abs(Vb - Vb_formula)))
print("V_b =", np.round(Vb, 4), " (each is a normalized weighted mean of x)")

# ---------- Experiment 2: gated triple-points -> live convolution ----------
print("\n=== Experiment 2: gated triple points = convolution engine ===")
nn = 8
x2 = rng.uniform(-1, 1, nn)       # signal on a-lines
z  = rng.uniform(0.0, 1.0, nn)    # 'kernel' voltages on c-lines (gates)
G0 = 1.0

# Triangular-lattice concurrency: a_i, b_j, c_k meet where k = (j - i) mod nn.
# Device at that junction: conductance a->b is gated by the local c-line.
I_b = np.zeros(nn)
for j in range(nn):
    for i in range(nn):
        k = (j - i) % nn
        I_b[j] += G0 * z[k] * x2[i]     # linear transconductance gating

conv_fft = np.real(np.fft.ifft(np.fft.fft(x2) * np.fft.fft(z)))
print("max |I_b - circular_conv(x,z)| =", np.max(np.abs(I_b - conv_fft)))
print("I_b        :", np.round(I_b, 6))
print("x (*) z    :", np.round(conv_fft, 6))
