import numpy as np, itertools
N = 5; OFF = 2
# vertex (i,j) on a_i and b_j; c-index read from the drawing's geometry: k = i - j + OFF
verts = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("triple-crossing vertices:", len(verts), "of", N*N, "a-b crossings")

rng = np.random.default_rng(1)
# --- Test 1: linear cells (Y or delta) -> just an ordinary matrix-vector product
ga, gb, gc = rng.uniform(1, 2, (3, len(verts)))
Va, Vc = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N)          # b lines held at virtual ground (TIA)
M = np.zeros((N, 2*N))    # equivalent ordinary crossbar
for n, (i, j, k) in enumerate(verts):
    S = ga[n] + gb[n] + gc[n]
    Vnode = (ga[n]*Va[i] + gc[n]*Vc[k]) / S       # floating Y-node voltage
    Ib[j] += gb[n] * Vnode
    M[j, i] += ga[n]*gb[n]/S; M[j, N+k] += gc[n]*gb[n]/S   # star-delta equivalents
print("Y-cell array == plain crossbar matvec:", np.allclose(Ib, M @ np.r_[Va, Vc]))

# --- Test 2: multiplying cells (I = w * x * y); one family collects the current
x, y = rng.normal(size=N), rng.normal(size=N)
Ia = np.zeros(N); Ic = np.zeros(N)
for (i, j, k) in verts:
    Ia[i] += y[j] * x[k]       # inputs on b,c -> output on a
    Ic[k] += x[i] * y[j]       # inputs on a,b -> output on c
print("a-output == convolution(b,c), middle 5:", np.allclose(Ia, np.convolve(y, x)[OFF:OFF+N]))
print("c-output == cross-correlation(a,b), middle 5:", np.allclose(Ic, np.correlate(x, y, 'full')[N-1-OFF:N-1-OFF+N]))

# --- Test 3: realistic-ish multiplier: MOSFET in triode, I = beta*((Vg-Vt)*Vds - Vds^2/2)
beta, Vt = 1e-4, 0.4
def triode(Vg, Vds): return beta*((Vg - Vt)*Vds - Vds**2/2)
xs = 0.05*x; ys = 0.3*y        # small drain signal, gate swing around bias
Iout = np.zeros(N)
for (i, j, k) in verts:        # differential pair of cells cancels Vt and Vds^2 terms
    Iout[i] += triode(1.0 + ys[j], xs[k]) - triode(1.0 - ys[j], xs[k])
ideal = 2*beta*np.convolve(ys, xs)[OFF:OFF+N]
print("triode differential cells reproduce convolution:", np.allclose(Iout, ideal))
