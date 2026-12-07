import numpy as np, matplotlib.pyplot as plt
N = 5
# Rachel's sketch: a_i, b_j, c_k meet iff k = i - j + 2  (checked against labels R00..R44, Vc0..Vc4)
hexj = [(i, j, i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
print("triple junctions in the hexagon:", len(hexj), "(vs 25 in a 5x5 crossbar)")

rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)

# ---- 1) passive: Y-junction of 3 memristors at each vertex, c-lines at virtual ground
g = {v: rng.uniform(0.5, 2, 3) for v in hexj}
def passive(x, y):
    Ic = np.zeros(N)
    for (i, j, k) in hexj:
        ga, gb, gc = g[(i, j, k)]
        Vcenter = (ga*x[i] + gb*y[j]) / (ga+gb+gc)
        Ic[k] += gc * Vcenter
    return Ic
print("passive superposition holds:",
      np.allclose(passive(x, y), passive(x, 0*y) + passive(0*x, y)),
      "-> output = A x + B y, no x*y terms")

# ---- 2) multiplicative 3-terminal device (memtransistor in triode: I ~ w * V_gate * V_ds)
def bilinear(x, y, w=None, k_of=lambda i, j: i-j+2, K=N, J=hexj):
    out = np.zeros(K)
    for (i, j, *_ ) in J:
        out[k_of(i, j)] += (1 if w is None else w[(i, j)]) * x[i] * y[j]
    return out
full = np.correlate(x, y, mode="full")           # lags -4..4
print("hexagon (5 c-lines) == central 5 lags of correlation:", np.allclose(bilinear(x, y), full[2:7]))
rhomb = [(i, j) for i in range(N) for j in range(N)]
print("full rhombus w/ 9 c-lines == full correlation:",
      np.allclose(bilinear(x, y, k_of=lambda i, j: i-j+4, K=2*N-1, J=rhomb), full))
# read out on a-lines instead, inputs on b and c -> convolution
z = rng.normal(size=N)
a_out = np.zeros(N)
for (i, j, k) in hexj: a_out[i] += y[j]*z[k]
print("a-line readout == convolution (b * c), aligned slice:",
      np.allclose(a_out, np.convolve(y, z)[2:7]))
# polynomial multiplication example
p, q = np.array([1, 2, 3, 0, 0.]), np.array([1, 1, 0, 0, 0.])
print("(1+2t+3t^2)(1+t) coeffs via rhombus:", bilinear(p, q[::-1], k_of=lambda i, j: i-j+4, K=9, J=rhomb)[:5])

# ---- figure
fig, ax = plt.subplots(figsize=(7, 6))
P = lambda i, j: np.array([i + 0.5*j, j*np.sqrt(3)/2]) * np.array([1, 1])
P = lambda i, j: np.array([i - 0.5*j, -j*np.sqrt(3)/2*-1])
for i, j in rhomb:
    inside = 0 <= i-j+2 < N
    p0 = P(i, j)
    ax.plot(*p0, 'o', ms=14 if inside else 9, color='#8e44ad' if inside else '#ccc', zorder=3)
    if inside: ax.text(*(p0+[0, 0.22]), f"{i}{j}|c{i-j+2}", ha='center', fontsize=7)
for i in range(N): ax.plot(*np.array([P(i, 0), P(i, N-1)]).T, color='#e74c3c', lw=2, alpha=.6)
for j in range(N): ax.plot(*np.array([P(0, j), P(N-1, j)]).T, color='#f1c40f', lw=3, alpha=.6)
for k in range(-2, 7):
    pts = [P(i, i-k+2) for i in range(N) if 0 <= i-k+2 < N]
    if len(pts) > 1: ax.plot(*np.array(pts).T, color='#2ecc71', lw=2, alpha=.7 if 0 <= k < N else .25,
                             ls='-' if 0 <= k < N else '--')
ax.set_title("Rachel's tri-grid: purple = 19 triple junctions (k = i - j + 2)\n"
             "grey = a-b crossings that need extra c-lines (dashed) to complete the rhombus")
ax.set_aspect('equal'); ax.axis('off'); plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
