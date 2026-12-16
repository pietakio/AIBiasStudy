import numpy as np
rng = np.random.default_rng(0)
N = 5
# Geometry read off the sketch: node (i,j) on line a_i, b_j also lies on c_k with k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple-crossing nodes:", len(nodes), "(hexagon of 19 = |i-j|<=2 band)")

# ---------- 1) Passive linear: Δ of three memristors per node -------------
# Unknowns: line voltages. a driven, b grounded (read currents), c floating.
Gab, Gbc, Gca = (np.zeros((N, N)) for _ in range(3))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
Va = rng.uniform(-1, 1, N)
# full nodal solve for floating c lines (KCL)
Dc = Gbc.sum(0) + Gca.sum(1)
Vc = np.linalg.solve(np.diag(Dc), Gca @ Va)        # c has no c-c edges -> diagonal
Ib_full = Gab.T @ Va + Gbc @ Vc                     # current into grounded b lines
# closed form: Kron reduction / Schur complement
Ib_kron = (Gab.T + Gbc @ np.diag(1 / Dc) @ Gca) @ Va
print("Kron-reduction check:", np.allclose(Ib_full, Ib_kron))

# ---------- 2) Multiplicative node (e.g. subthreshold transistor) ---------
# node current into a_i  =  w_ijk * x_j * z_k   (x on b lines, z on c lines)
x, z = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
w = {n: 1.0 for n in nodes}
y = np.zeros(N)
for (i, j, k) in nodes:
    y[i] += w[(i, j, k)] * x[j] * z[k]
# i = j + k - 2  ->  y is a (cropped) convolution of x and z
conv = np.convolve(x, z)[2:2 + N]
print("uniform-weight multiplicative tri-grid == convolution:", np.allclose(y, conv))
