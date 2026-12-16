import numpy as np
rng = np.random.default_rng(1)
N = 5
# Indexing read off Rachel's sketch: vertex R_ij sits on a-line i and b-line j.
# Moving up one b-row along a c-line shifts one a-line right -> c index k = i - j (+ offset N-1)
def c_index(i, j): return i - j + (N - 1)          # 2N-1 c-lines: 0..2N-2

# ---------- (1) Ideal three-terminal device: I = w * V_a * V_b, collected on c ----------
x = rng.normal(size=N); y = rng.normal(size=N)
w = np.ones((N, N))
Ic = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        Ic[c_index(i, j)] += w[i, j] * x[i] * y[j]
print("bilinear tri-grid c-currents:", np.round(Ic, 4))
print("np.correlate(x, y, 'full')   :", np.round(np.correlate(x, y, 'full'), 4))
print("match:", np.allclose(Ic, np.correlate(x, y, 'full')))
# flip the b-labels (j -> N-1-j) and the same hardware gives convolution
Ic2 = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        Ic2[i + j] += x[i] * y[j]
print("with k=i+j labeling, == np.convolve:", np.allclose(Ic2, np.convolve(x, y)))

# ---------- (2) Linear 2-terminal memristors, full nodal (Kirchhoff) solve ----------
# Each vertex = star junction: internal node n_ij tied to a_i, b_j, c_k by conductances.
def solve(Ga, Gb, Gc, Va, Vb, Vc):
    """All lines voltage-driven (virtual ground for read lines). Returns line currents."""
    nodes = [(i, j) for i in range(N) for j in range(N)]
    Ia = np.zeros(N); Ib = np.zeros(N); Icc = np.zeros(2*N - 1)
    for (i, j) in nodes:
        k = c_index(i, j)
        g = np.array([Ga[i, j], Gb[i, j], Gc[i, j]])
        v = np.array([Va[i], Vb[j], Vc[k]])
        vn = g @ v / g.sum()                       # KCL at the internal node
        cur = g * (v - vn)                         # current flowing from each line into the node
        Ia[i] += cur[0]; Ib[j] += cur[1]; Icc[k] += cur[2]
    return Ia, Ib, Icc

# superposition test: is the linear tri-grid able to multiply two inputs? (no)
Ga, Gb, Gc = (rng.uniform(1, 10, (N, N)) for _ in range(3))
z = np.zeros(2*N - 1)
_, _, I_x  = solve(Ga, Gb, Gc, x, np.zeros(N), z)
_, _, I_y  = solve(Ga, Gb, Gc, np.zeros(N), y, z)
_, _, I_xy = solve(Ga, Gb, Gc, x, y, z)
print("\nlinear network: I(x,y) == I(x,0)+I(0,y) ?", np.allclose(I_xy, I_x + I_y), "-> purely additive, no x*y terms")

# Toeplitz trick: program every device on b-row j to the same value h_j -> a->c map is a correlation with kernel h
h = rng.uniform(1, 5, N)
Gac = np.tile(h, (N, 1))                       # G_ac[i, j] = h_j
# use star junction with tiny Gb so the a-c path dominates?  Simpler: Delta form, direct a-c memristor only
Ic3 = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        Ic3[c_index(i, j)] += Gac[i, j] * x[i]     # c lines at virtual ground
print("row-uniform programming gives x correlated with h:",
      np.allclose(Ic3, np.correlate(x, h, 'full')))
