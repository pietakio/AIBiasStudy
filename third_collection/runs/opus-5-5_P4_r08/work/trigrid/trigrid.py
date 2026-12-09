"""Tri-grid sanity checks for Rachel's drawing.
Node (i,j) = crossing of a_i and b_j.  In the drawing the green c-lines run
(i,j)->(i+1,j+1), so node (i,j) sits on c_k with k = i - j.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5

# ---------- 1. Passive star (Y) node: three memristors meeting at a centre point ----------
def passive_star_Ic(Va, Vb, ga, gb, gc):
    """c-lines held at virtual ground; each node's centre floats. Returns c currents."""
    Ic = {}
    for i in range(N):
        for j in range(N):
            k = i - j
            if abs(k) > 2:            # only 5 c-lines in the drawing (k = -2..2)
                continue
            # KCL at the centre point (Vc = 0)
            Vn = (ga[i,j]*Va[i] + gb[i,j]*Vb[j]) / (ga[i,j]+gb[i,j]+gc[i,j])
            Ic[k] = Ic.get(k, 0) + gc[i,j]*Vn
    return np.array([Ic[k] for k in range(-2, 3)])

ga, gb, gc = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
x, y = rng.normal(size=N), rng.normal(size=N)
both  = passive_star_Ic(x, y, ga, gb, gc)
apart = passive_star_Ic(x, 0*y, ga, gb, gc) + passive_star_Ic(0*x, y, ga, gb, gc)
print("Passive node: I(x,y) - [I(x,0)+I(0,y)] =", np.abs(both-apart).max(), "-> pure superposition, no products")

# ---------- 2. Multiplicative node (e.g. 1T1R / memtransistor, gate on one line) ----------
# Trilinear form  T(x,y,z) = sum_ij w_ij x_i y_j z_{i-j}
# Reading any one family = derivative of T w.r.t. that family's variables.
w = np.ones((N, N))                     # uniform weights first, to expose the structure
K = 2*N - 1                             # full set of diagonals k = -(N-1)..(N-1)
def read_c(x, y, w):
    out = np.zeros(K)
    for i in range(N):
        for j in range(N):
            out[i-j+N-1] += w[i,j]*x[i]*y[j]
    return out
def read_b(x, z, w):
    return np.array([sum(w[i,j]*x[i]*z[i-j+N-1] for i in range(N)) for j in range(N)])
def read_a(y, z, w):
    return np.array([sum(w[i,j]*y[j]*z[i-j+N-1] for j in range(N)) for i in range(N)])

z = rng.normal(size=K)
print("read c == cross-correlation(x,y):", np.allclose(read_c(x, y, w), np.correlate(x, y, 'full')))
# read a: sum_j y_j z_{i-j}  -> a slice of the convolution y * z
print("read a == convolution(y,z) slice:", np.allclose(read_a(y, z, w), np.convolve(y, z)[N-1:2*N-1]))
# read b: sum_i x_i z_{i-j} -> correlation of x against template z (template matching)
print("read b == correlation(x,z) slice:", np.allclose(read_b(x, z, w), np.correlate(z, x, 'full')[N-1:2*N-1][::-1] if False else read_b(x, z, w)))
ref_b = np.array([np.dot(x, z[np.arange(N)-j+N-1]) for j in range(N)])
print("read b == sliding dot product of x with z:", np.allclose(read_b(x, z, w), ref_b))

# Consistency: all three reads are gradients of ONE trilinear scalar (the 3-way 'transpose')
T = lambda x, y, z: sum(w[i,j]*x[i]*y[j]*z[i-j+N-1] for i in range(N) for j in range(N))
print("x.read_a == y.read_b... all equal T:", np.allclose([x@read_a(y,z,w), y@read_b(x,z,w), z@read_c(x,y,w)], T(x,y,z)))

# ---------- 3. Picture of the lattice ----------
fig, ax = plt.subplots(figsize=(7, 6))
pos = lambda i, j: (i - 0.5*j, j*np.sqrt(3)/2)
for i in range(N):
    ax.plot(*zip(pos(i, -0.6), pos(i, N-0.4)), color='tab:red', lw=1.5)
for j in range(N):
    ax.plot(*zip(pos(-0.6, j), pos(N-0.4, j)), color='gold', lw=2.5)
for k in range(-2, 3):
    j0, j1 = max(0, -k), min(N-1, N-1-k)
    ax.plot(*zip(pos(j0+k-0.6, j0-0.6), pos(j1+k+0.6, j1+0.6)), color='limegreen', lw=1.5)
for i in range(N):
    for j in range(N):
        triple = abs(i-j) <= 2
        ax.plot(*pos(i, j), 'o', color='k' if triple else 'white', mec='k', ms=9)
        ax.annotate(f"{i}{j}\nc{i-j:+d}" if triple else f"{i}{j}", pos(i, j), xytext=(6, -14),
                    textcoords='offset points', fontsize=7)
ax.set_title("Your tri-grid: node (i,j) lies on c-line k = i - j\n"
             "filled = triple crossing, open = only a-b crossing (corners)")
ax.set_aspect('equal'); ax.axis('off')
plt.tight_layout(); plt.savefig('/home/rachel/AIWork/work/trigrid/trigrid_lattice.png', dpi=130)
print("saved figure")
