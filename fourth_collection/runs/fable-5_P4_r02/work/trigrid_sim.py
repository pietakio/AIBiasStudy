"""
Tri-grid (triangular three-family crossbar) simulation.

Geometry: A-lines i=0..N-1, B-lines j=0..N-1, C-lines k=i+j (k=0..2N-2).
Node (i,j) is a triple point joining a_i, b_j, c_{i+j}.

Test 1: linear star nodes, full Kirchhoff/MNA solve vs analytic formula.
Test 2: floating B-lines -> lateral coupling (retina-like smoothing).
Test 3: gated (multiplicative) nodes -> bilinear convolution, incl. integer
        multiplication and circular convolution (VSA binding).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# ---------------------------------------------------------------- Test 1
# Star node: conductances ga,gb,gc from lines a_i,b_j,c_k to a floating center.
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
x = rng.uniform(-1, 1, N)          # drive A-lines
y = rng.uniform(-1, 1, N)          # drive B-lines
NC = 2 * N - 1                     # number of C-lines

# --- Full MNA network solve ---
# Unknowns: center voltage v_ij at every node (A,B ideal sources; C virtual gnd)
# KCL at center: ga(v - x_i) + gb(v - y_j) + gc(v - 0) = 0
# (solved as an explicit linear system to mimic a real network solve)
nn = N * N
G = np.zeros((nn, nn))
rhs = np.zeros(nn)
idx = lambda i, j: i * N + j
for i in range(N):
    for j in range(N):
        n = idx(i, j)
        G[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
        rhs[n] = ga[i, j] * x[i] + gb[i, j] * y[j]
v = np.linalg.solve(G, rhs)

I_mna = np.zeros(NC)
for i in range(N):
    for j in range(N):
        I_mna[i + j] += gc[i, j] * v[idx(i, j)]       # current into c-line TIA

# --- Analytic claim: I_k = sum_{i+j=k} alpha_ij x_i + beta_ij y_j ---
I_formula = np.zeros(NC)
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        I_formula[i + j] += gc[i, j] * (ga[i, j] * x[i] + gb[i, j] * y[j]) / s

print("TEST 1: linear star-node tri-grid, driven B")
print("  I (network solve):", np.round(I_mna, 5))
print("  I (formula)      :", np.round(I_formula, 5))
print("  max |diff| =", np.max(np.abs(I_mna - I_formula)))

# ---------------------------------------------------------------- Test 2
# B-lines FLOATING: B-line voltage u_j is unknown, net current into it = 0.
# Unknowns: v_ij (centers) and u_j (B-lines). Shows lateral coupling along B.
nu = nn + N
G2 = np.zeros((nu, nu)); rhs2 = np.zeros(nu)
for i in range(N):
    for j in range(N):
        n = idx(i, j)
        G2[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
        G2[n, nn + j] = -gb[i, j]
        rhs2[n] = ga[i, j] * x[i]
for j in range(N):                       # KCL on floating B-line j
    for i in range(N):
        G2[nn + j, idx(i, j)] += -gb[i, j]
        G2[nn + j, nn + j]    += gb[i, j]
sol = np.linalg.solve(G2, rhs2)

# Effective linear map x -> I is now non-local along B (retina-like diffusion).
M_eff = np.zeros((NC, N))
for col in range(N):
    e = np.zeros(N); e[col] = 1.0
    r2 = np.zeros(nu)
    for i in range(N):
        for j in range(N):
            r2[idx(i, j)] = ga[i, j] * e[i]
    s2 = np.linalg.solve(G2, r2)
    for i in range(N):
        for j in range(N):
            M_eff[i + j, col] += gc[i, j] * s2[idx(i, j)]
print("\nTEST 2: floating B-lines -> effective matrix (note full coupling,")
print("        B-family acts as lateral 'diffusion' layer, silicon-retina style)")
print(np.round(M_eff, 3))

# ---------------------------------------------------------------- Test 3
# Gated node: current into c_{i+j} = g_ij * x_i * y_j  (triode-like FET node)
def trigrid_bilinear(x, y, g=None, circular=False):
    Nx, Ny = len(x), len(y)
    if g is None:
        g = np.ones((Nx, Ny))
    nk = Nx if circular else Nx + Ny - 1
    z = np.zeros(nk)
    for i in range(Nx):
        for j in range(Ny):
            k = (i + j) % nk if circular else i + j
            z[k] += g[i, j] * x[i] * y[j]
    return z

xa = rng.uniform(-1, 1, 6); yb = rng.uniform(-1, 1, 6)
z_grid = trigrid_bilinear(xa, yb)
z_ref  = np.convolve(xa, yb)
print("\nTEST 3a: gated tri-grid vs np.convolve, max|diff| =",
      np.max(np.abs(z_grid - z_ref)))

# Integer multiplication: digits (little-endian) convolved, then carries
def digits(n):  return [int(d) for d in str(n)][::-1]
a, b = 1234, 5678
raw = trigrid_bilinear(np.array(digits(a), float), np.array(digits(b), float))
carry, out = 0, []
for d in list(raw.astype(int)) :
    t = d + carry; out.append(t % 10); carry = t // 10
while carry: out.append(carry % 10); carry //= 10
prod = int("".join(map(str, out[::-1])))
print(f"TEST 3b: {a} x {b} on the grid = {prod}  (check: {a*b}, "
      f"{'OK' if prod == a*b else 'FAIL'})")

# Circular convolution = VSA binding; compare against FFT
xc = rng.uniform(-1, 1, 8); yc = rng.uniform(-1, 1, 8)
z_circ = trigrid_bilinear(xc, yc, circular=True)
z_fft  = np.real(np.fft.ifft(np.fft.fft(xc) * np.fft.fft(yc)))
print("TEST 3c: circular (wrapped C-lines) vs FFT binding, max|diff| =",
      np.max(np.abs(z_circ - z_fft)))
