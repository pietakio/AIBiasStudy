import numpy as np
rng = np.random.default_rng(0)
N = 6
# Triangular lattice in lattice coords: line families a (index i), b (index j), c (index k).
# A genuine triple intersection forces k = i + j  -> every node sits on exactly one c-line.
x = rng.uniform(0, 0.2, N)   # voltages on a-lines (input 1)
y = rng.uniform(0, 1.0, N)   # voltages on b-lines (input 2, acting as "gates")
W = np.ones((N, N))          # programmable node weights (memtransistor conductance scale)

# --- Ideal multiplying node: I = w * x_i * y_j, collected on c-line k=i+j
I = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        I[i+j] += W[i, j] * x[i] * y[j]
print("ideal tri-grid == np.convolve ? ", np.allclose(I, np.convolve(x, y)))
print("c-line fan-in (nodes per output line):", [min(k, 2*N-2-k)+1 for k in range(2*N-1)])

# --- Realistic node: MOSFET-like memtransistor in triode
# I = k*[(Vg - Vt)*Vds - Vds^2/2]  -> has a linear (-Vt*Vds) and quadratic error term
k, Vt = 1.0, 0.3
def node(vds, vg): return k*((vg + Vt - Vt)*vds - vds**2/2)  # gate biased by +Vt offset
I_single = np.zeros(2*N-1); I_diff = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        I_single[i+j] += node(x[i], y[j])
        # differential trick: (x, y) - (x, 0) cancels the Vds^2 term and any y-independent part
        I_diff[i+j]   += node(x[i], y[j]) - node(x[i], 0.0)
ref = k*np.convolve(x, y)
print("single-ended rel. error: %.3f" % (np.linalg.norm(I_single-ref)/np.linalg.norm(ref)))
print("differential rel. error: %.2e" % (np.linalg.norm(I_diff-ref)/np.linalg.norm(ref)))

# --- Passive version (plain 2-terminal memristors, c-lines floating): Kron reduction
# effective a<->b coupling = G_ab + G_ac D_c^{-1} G_cb  : a Schur complement, i.e. a stored
# matrix *product* appears in the physics, but it's still linear in the input voltages.
