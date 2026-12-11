"""
Tri-grid (triangular memristor grid) simulation
================================================
Three wire families: a-lines (inputs), b-lines, c-lines.
Nodes are TRIPLE crossings: node (i,j) sits on a-line i, b-line j,
and c-line k = (i+j) mod N  (the antidiagonal constraint).

Demo 1: Y-connected (star) conductances at each node.
        Drive Va = x, hold all b- and c-lines at virtual ground (TIAs).
        -> Read TWO outputs simultaneously:
           I_b = A x          (a general programmed matrix)
           I_c = C x          (a CIRCULANT-structured transform = circular convolution)

Demo 2: Three-terminal "gated" devices (transistor-like: Vc modulates G_ab).
        Drive Va = x AND Vc = z as *live signals*.
        -> I_b = circular cross-correlation of x and z, with NO programming step.
           (A classic 2-layer crossbar cannot multiply two live vectors!)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # five lines per family, like Richard's drawing (R00..R44 -> 25 nodes)

# ---------------------------------------------------------------------------
# Demo 1: passive Y-node tri-grid, full Kirchhoff solve
# ---------------------------------------------------------------------------
# Each node (i,j) has a floating center node u_ij with three conductances:
#   ga_ij to a-line i,  gb_ij to b-line j,  gc_ij to c-line k=(i+j)%N
ga = rng.uniform(0.1, 1.0, (N, N))   # programmed device conductances (mS, say)
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

x = rng.uniform(-1, 1, N)            # input voltage vector on a-lines

# Kirchhoff at each floating center: ga(Va_i - u) + gb(0 - u) + gc(0 - u) = 0
# (b- and c-lines are TIA virtual grounds). Centers are independent -> solve directly.
u = ga * x[:, None] / (ga + gb + gc)

# Currents flowing into each b-line and each c-line (into the TIAs):
I_b = np.array([np.sum(gb[:, j] * u[:, j]) for j in range(N)])
I_c = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = (i + j) % N
        I_c[k] += gc[i, j] * u[i, j]

# What did the physics compute?  Effective matrices:
A = (ga * gb / (ga + gb + gc))       # A[i,j]: weight from a_i to b_j
C = np.zeros((N, N))                 # C[k,i]: weight from a_i to c_k
W_ac = ga * gc / (ga + gb + gc)
for i in range(N):
    for j in range(N):
        C[(i + j) % N, i] += W_ac[i, j]

print("=== Demo 1: dual simultaneous readout (one input, two transforms) ===")
print("I_b (physics)   :", np.round(I_b, 6))
print("A^T x (algebra) :", np.round(A.T @ x, 6))
print("match:", np.allclose(I_b, A.T @ x))
print()
print("I_c (physics)   :", np.round(I_c, 6))
print("C x  (algebra)  :", np.round(C @ x, 6))
print("match:", np.allclose(I_c, C @ x))

# Now the STRUCTURAL point: program the a-c conductances uniformly along
# antidiagonals -> C becomes a circulant -> I_c is a circular convolution h*x.
print("\n--- programming trick: make W_ac depend only on j  ->  circulant ---")
h = rng.uniform(0.1, 1.0, N)         # desired convolution kernel
# want ga*gc/(ga+gb+gc) = h[j] at node (i,j); fix ga,gb, solve for gc:
ga2 = np.ones((N, N)); gb2 = np.ones((N, N))
gc2 = h[None, :] * (ga2 + gb2) / (ga2 - h[None, :])   # algebra from W_ac = h_j
u2 = ga2 * x[:, None] / (ga2 + gb2 + gc2)
I_c2 = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_c2[(i + j) % N] += gc2[i, j] * u2[i, j]
conv = np.array([sum(h[(k - i) % N] * x[i] for i in range(N)) for k in range(N)])
print("I_c (physics)       :", np.round(I_c2, 6))
print("circ. conv h*x (FFT):", np.round(np.real(np.fft.ifft(np.fft.fft(h) * np.fft.fft(x))), 6))
print("match:", np.allclose(I_c2, conv))

# ---------------------------------------------------------------------------
# Demo 2: gated three-terminal devices -> multiply two LIVE signals
# ---------------------------------------------------------------------------
print("\n=== Demo 2: live signal x signal correlation (impossible in 2-layer) ===")
z = rng.uniform(0.0, 1.0, N)         # second LIVE input, applied on c-lines
g0 = 1.0                             # transconductance scale
# device at (i,j): conductance a->b modulated by its c-line voltage z[(i+j)%N]
I_b2 = np.zeros(N)
for j in range(N):
    for i in range(N):
        I_b2[j] += g0 * z[(i + j) % N] * x[i]     # physics: gated current sum
xcorr = np.array([sum(x[i] * z[(i + j) % N] for i in range(N)) for j in range(N)])
print("I_b (physics)              :", np.round(I_b2, 6))
print("circular xcorr(x,z) direct :", np.round(xcorr, 6))
print("match:", np.allclose(I_b2, xcorr))

# ---------------------------------------------------------------------------
# Bonus: one grid = three matrices (delta/pairwise devices), cyclic dataflow
# ---------------------------------------------------------------------------
print("\n=== Bonus: cyclic a->b->c->a iteration (power method on the grid) ===")
# pairwise (delta) conductances: Gab stored a<->b, Gbc stored b<->c, Gca c<->a
Gab = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gca = rng.uniform(0.1, 1.0, (N, N))
M = Gca @ Gbc @ Gab                  # one full loop around the triangle
v = rng.uniform(0, 1, N)
for _ in range(60):                  # 60 trips around the a->b->c->a loop
    v = M @ v
    v /= np.linalg.norm(v)
eigval, eigvec = np.linalg.eig(M)
lead = eigvec[:, np.argmax(np.abs(eigval))].real
lead /= np.linalg.norm(lead)
print("grid-loop eigenvector :", np.round(v, 5))
print("numpy top eigenvector :", np.round(np.sign(lead[0]) * np.sign(v[0]) * lead, 5))
