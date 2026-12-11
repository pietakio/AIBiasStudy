"""Tri-grid memristor array: rebuild Richard's 5+5+5 hexagon and test what it computes."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; OFF = 2          # c-index rule read off the sketch: k = i - j + 2

# ---------- 1. geometry / incidence ----------
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + OFF < N]
print("triple points:", len(nodes), "| a-b crossings with no c wire:", ab_only)
for fam, ax in zip("abc", range(3)):
    print(f"  nodes per {fam}-wire:", [sum(1 for n in nodes if n[ax] == w) for w in range(N)])

# ---------- 2. passive mode: three 2-terminal memristors per triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
print("independent conductances:", int((Gab > 0).sum() + (Gbc > 0).sum() + (Gac > 0).sum()), "vs 25 in a 5x5 crossbar")

# full nodal analysis: 15 wires = 15 circuit nodes, order a0..4, b0..4, c0..4
W = np.zeros((3 * N, 3 * N))
W[:N, N:2*N] = Gab; W[N:2*N, 2*N:] = Gbc; W[:N, 2*N:] = Gac
W = W + W.T
L = np.diag(W.sum(1)) - W                       # graph Laplacian
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

Va = rng.uniform(-1, 1, N)
# (i) classic: drive a AND b, read c at virtual ground
Vb = rng.uniform(-1, 1, N)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[C]
print("drive a,b / read c  == Gac^T Va + Gbc^T Vb :", np.allclose(Ic, Gac.T @ Va + Gbc.T @ Vb))

# (ii) drive a, FLOAT b, read c at virtual ground
Vb_float = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb_float, np.zeros(N)])
Ic = -(L @ V)[C]
D = np.diag(Gab.sum(0) + Gbc.sum(1))
P = np.linalg.inv(D) @ Gab.T                    # row-normalised "hidden layer"
print("float b: Ic == (Gac^T + Gbc^T D^-1 Gab^T) Va :", np.allclose(Ic, (Gac.T + Gbc.T @ P) @ Va))
print("   floating b voltages are weighted averages; row sums of P =", np.round(P.sum(1), 3))
# still linear in V (superposition):
f = lambda v: -(L @ np.concatenate([v, np.linalg.solve(L[B, B], -L[B, A] @ v), np.zeros(N)]))[C]
x, y = rng.normal(size=N), rng.normal(size=N)
print("   superposition holds (so: no new function class in V):", np.allclose(f(x + 2*y), f(x) + 2*f(y)))

# ---------- 3. gated mode: one 3-terminal device per triple point ----------
# I(a_i -> c_k) = w_ij * Vb_j * Va_i   (transistor-like in triode: gate=b, drain=a, source=c)
def gated(Va, Vb, w, read="c"):
    out = np.zeros(N)
    for i, j, k in nodes:
        if read == "c": out[k] += w[i, j] * Va[i] * Vb[j]
        if read == "a": out[i] += w[i, j] * Va[k] * Vb[j]   # here 'Va' arg carries the c-signal
    return out
ones = np.ones((N, N))
a, b = rng.normal(size=N), rng.normal(size=N)
full_corr = np.correlate(a, b, mode="full")     # lags -(N-1)..(N-1)
print("gated, read c == cross-correlation(a,b), lags -2..2 :", np.allclose(gated(a, b, ones, "c"), full_corr[N-1-OFF:N-1-OFF+N]))
c = rng.normal(size=N)
full_conv = np.convolve(b, c)                   # index j+k = 0..8
print("gated, read a == convolution(b,c), middle 5 of 9 terms:", np.allclose(gated(c, b, ones, "a"), full_conv[OFF:OFF+N]))
# bilinear, not linear:
print("   output scales as product (2a,3b -> 6x):", np.allclose(gated(2*a, 3*b, ones), 6*gated(a, b, ones)))

# ---------- 4. the 'kernel on a wire' picture: each b-wire is a shift operator ----------
for j in range(N):
    S = np.zeros((N, N), int)
    for i, jj, k in nodes:
        if jj == j: S[k, i] = 1
    print(f"b{j} connects a->c as:", "".join("".join(map(str, r)) + " " for r in S))
