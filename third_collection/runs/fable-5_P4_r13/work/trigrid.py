"""Tri-grid (triangular crossbar) analysis.

Geometry: node (i,j) sits on a-line i, b-line j, and c-line k = i+j.
That's the defining property of a triangular lattice: three line families,
every node carries three indices with one linear constraint i + j - k = 0.

Experiment 1: linear star-node tri-grid, b-lines at virtual ground.
Experiment 2: solve node conductances to hit two independent target matrices.
Experiment 3: translinear (exponential) nodes -> convolution on c-lines.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1  # number of c-lines needed to cover the full N x N rhombus

# ---------- Experiment 1: superposition in the linear tri-grid ----------
# Each node = star of three conductances (ga, gb, gc) joining its three lines.
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
S = ga + gb + gc

Va = rng.uniform(-1, 1, N)       # input vector x on a-lines
Vc = rng.uniform(-1, 1, K)       # second input z on c-lines
# b-lines held at virtual ground, currents I_b read out (as in standard crossbar)

I_b = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i + j
        v_center = (ga[i, j] * Va[i] + gc[i, j] * Vc[k]) / S[i, j]  # star node
        I_b[j] += gb[i, j] * v_center

# Prediction: I_b = A @ Va + B @ Vc  with
#   A[j,i] = gb*ga/S at node (i,j)
#   B[j,k] = gb*gc/S at node (k-j, j)   (each (j,k) pair -> exactly one node)
A = np.zeros((N, N))
B = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        A[j, i] = gb[i, j] * ga[i, j] / S[i, j]
        B[j, i + j] = gb[i, j] * gc[i, j] / S[i, j]

print("Exp 1 — I_b equals A@x + B@z :", np.allclose(I_b, A @ Va + B @ Vc))

# ---------- Experiment 2: are A and B *independently* programmable? ----------
# Per node, targets (A*, B*) from knobs (ga, gc) with gb fixed = 1:
#   A = ga/(ga+gc+1),  B = gc/(ga+gc+1)   -> linear 2x2 solve,
# feasible iff A* + B* < 1 and A*,B* >= 0 (passivity bound!)
A_t = rng.uniform(0.05, 0.4, (N, N))          # target A[j,i]
B_t = rng.uniform(0.05, 0.4, (N, N))          # target B[j, i+j] stored as [j,i]
ga2 = np.zeros((N, N)); gc2 = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        a_, b_ = A_t[j, i], B_t[j, i]
        M = np.array([[1 - a_, -a_], [-b_, 1 - b_]])
        rhs = np.array([a_, b_])
        ga2[i, j], gc2[i, j] = np.linalg.solve(M, rhs)

assert (ga2 > 0).all() and (gc2 > 0).all(), "passivity violated"
I_b2 = np.zeros(N)
for i in range(N):
    for j in range(N):
        s = ga2[i, j] + gc2[i, j] + 1.0
        v = (ga2[i, j] * Va[i] + gc2[i, j] * Vc[i + j]) / s
        I_b2[j] += v
B_full = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        B_full[j, i + j] = B_t[j, i]
print("Exp 2 — hit arbitrary targets (A,B):",
      np.allclose(I_b2, A_t @ Va + B_full @ Vc))

# ---------- Experiment 3: translinear nodes -> convolution ----------
# Node element: I = I0 * exp((V_ai + V_bj)/VT) injected into its c-line (grounded).
# Encode inputs in log domain: V_ai = VT ln(x_i), V_bj = VT ln(z_j).
# Then I_ck = sum_{i+j=k} x_i z_j  ==  polynomial product / convolution.
x = rng.uniform(0.1, 2.0, N)
z = rng.uniform(0.1, 2.0, N)
VT, I0 = 0.02585, 1.0
Va3, Vb3 = VT * np.log(x), VT * np.log(z)
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c[i + j] += I0 * np.exp((Va3[i] + Vb3[j]) / VT)
print("Exp 3 — c-line currents == np.convolve(x, z):",
      np.allclose(I_c, np.convolve(x, z)))
print("        I_c        =", np.round(I_c, 4))
print("        convolve   =", np.round(np.convolve(x, z), 4))
