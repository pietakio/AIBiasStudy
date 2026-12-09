import numpy as np
rng = np.random.default_rng(0)
N = 5
# Vertex indexing read off Rachel's sketch: R_ij = a_i ∩ b_j, c-line k = i - j + 2
def verts(shape="hexagon"):
    V = []
    for i in range(N):
        for j in range(N):
            k = i - j + 2
            if shape == "hexagon" and 0 <= k < N: V.append((i, j, k))
            if shape == "full": V.append((i, j, i - j + N - 1))   # needs 2N-1 c-lines
    return V
H = verts()
print("hexagon vertices:", len(H), "(3N^2 pairs would be", N*N, "per crossbar)")

# ---------- 1) Passive cells: Y (star) of 3 memristors per vertex ----------
g = {v: rng.uniform(0.1, 1, 3) for v in H}
def passive_Ic(x, y, z=np.zeros(N)):
    """a driven with x, b with y, c held by TIAs at z; return current into each c line"""
    I = np.zeros(N)
    for (i, j, k) in H:
        ga, gb, gc = g[(i, j, k)]
        Vm = (ga*x[i] + gb*y[j] + gc*z[k]) / (ga+gb+gc)     # floating center node
        I[k] += gc*(Vm - z[k])
    return I
x, y = rng.normal(size=N), rng.normal(size=N)
lin_err = np.abs(passive_Ic(x+2*x, y) - (passive_Ic(x, y) + passive_Ic(2*x, 0*y))).max()
xy_err = np.abs(passive_Ic(x, y) - passive_Ic(x, 0*y) - passive_Ic(0*x, y)).max()
print(f"passive: superposition error {lin_err:.1e}, cross-term (x*y) {xy_err:.1e}  -> purely linear: I_c = W1 x + W2 y")

# ---------- 2) Gated cells: c-line gates the a->b conductance ----------
# subthreshold FET / memtransistor: I = w_v * x_i * u_k, u_k = exp(Vg/nUT) (log-domain gate input)
def gated_Ib(x, u, w, V):
    I = np.zeros(N if V is H else N)
    for (i, j, k) in V:
        I[j] += w[(i, j, k)] * x[i] * u[k]
    return I
u = rng.uniform(0.2, 1, N)
ones = {v: 1.0 for v in H}
Ib = gated_Ib(x, u, ones, H)
ref = np.array([sum(x[i]*u[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
print("gated, uniform weights, hexagon -> I_b[j] = sum_i x_i u_(i-j+2):", np.allclose(Ib, ref))
print("  = cross-correlation lags -2..+2:", np.allclose(Ib, np.correlate(u, x, 'full')[N-1-2:N+2][::-1]) or np.allclose(Ib, np.correlate(x, u, 'full')[N-3:N+2]))

# full parallelogram / square-with-diagonals: read the c-family (2N-1 lines) with b as gate -> full convolution
def full_conv(x, y):
    I = np.zeros(2*N-1)
    for (i, j, k) in verts("full"):
        I[k] += x[i] * y[N-1-j]   # wire b-lines in reversed order
    return I
print("full array, gate=b (reversed), read c:", np.allclose(full_conv(x, u), np.convolve(x, u)), "-> polynomial product / convolution")
