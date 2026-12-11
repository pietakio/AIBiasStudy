"""
Tri-grid crossbar: numerical checks for N = 5 wires per family.

Geometry taken from the sketch: node (i, j) is the crossing of a_i and b_j;
the c-wire through that crossing has index k = i - j + (N-1)/2.

Check A  linear two-terminal devices (three pairwise conductances per node),
         ideal wires, floating b-layer: compare a brute-force nodal solve
         against the closed form  W_eff = G_ac + G_ab D_b^-1 G_bc.
Check B  three-terminal multiplicative vertex (channel conductance
         proportional to the voltage on the third wire): compare the
         read-out currents against numpy convolution / correlation.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N)
         if 0 <= i - j + off < N]
print(f"a-b crossings: {N*N},  triple points (a,b,c all meet): {len(nodes)}")

# ---------- Check A: linear network, floating middle layer ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# brute force: build the Laplacian edge by edge on the 3N wire-nodes
A, B, C = (lambda i: i), (lambda j: N + j), (lambda k: 2 * N + k)
L = np.zeros((3 * N, 3 * N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in nodes:
    stamp(A(i), B(j), Gab[i, j]); stamp(B(j), C(k), Gbc[j, k]); stamp(A(i), C(k), Gac[i, k])

Va = rng.uniform(-1, 1, N)
ia, ib, ic = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)
# a driven, c at virtual ground, b floating (zero injected current)
Vb = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_brute = -(L @ V)[ic]            # current flowing INTO the c virtual grounds

Db = np.diag(Gab.sum(0) + Gbc.sum(1))
W_eff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
Ic_closed = W_eff.T @ Va
print("A: max |I_c(brute) - I_c(closed form)| =", np.abs(Ic_brute - Ic_closed).max())

P = np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])   # V_b = P [V_a; V_c]
print("A: floating-layer map row sums (should be 1):", np.round(P.sum(1), 12))
print("A: reciprocity, |L - L^T| =", np.abs(L - L.T).max())
print("A: nonzeros per pairwise matrix:", (Gab > 0).sum(), "of", N * N,
      " bandwidth |i-j| <=", max(abs(i - j) for i, j, _ in nodes))

# ---------- Check B: three-terminal multiplicative vertex ----------
a, b, c = rng.uniform(-1, 1, (3, N))
beta = np.ones((N, N))             # uniform vertex weights

# drive b (channel) and c (gate), read a at virtual ground
Ia = np.zeros(N)
for i, j, k in nodes:
    Ia[i] += beta[i, j] * b[j] * c[k]
print("B: read a  vs np.convolve(b, c, 'same'):",
      np.abs(Ia - np.convolve(b, c, mode="same")).max())

# drive a (channel) and c (gate), read b at virtual ground
Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += beta[i, j] * a[i] * c[k]
print("B: read b  vs np.correlate(a, c, 'same'):",
      np.abs(Ib - np.correlate(a, c, mode="same")).max())

# toroidal wrap-around: k = (i - j) mod N  ->  Latin square, circular convolution
torus = [(i, j, (i - j) % N) for i in range(N) for j in range(N)]
Ia_t = np.zeros(N)
for i, j, k in torus:
    Ia_t[i] += b[j] * c[k]
circ = np.real(np.fft.ifft(np.fft.fft(b) * np.fft.fft(c)))
print("B: torus read a vs FFT circular convolution:", np.abs(Ia_t - circ).max())
pairs_ok = all(len({(x[p], x[q]) for x in torus}) == N * N for p, q in [(0, 1), (1, 2), (0, 2)])
print("B: torus node set is a Latin square (every pair of wires meets exactly once):", pairs_ok)
