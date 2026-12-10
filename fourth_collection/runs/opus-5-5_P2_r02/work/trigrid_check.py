"""Index structure of the tri-grid in the sketch, plus numerical checks.
Convention read from the drawing: a-lines (red), b-lines (horizontal, yellow),
c-lines (green). Junction R_ab carries c-line c = a - b + 2 when 0<=c<=4."""
import numpy as np, matplotlib.pyplot as plt
N, k = 5, 2
triple = [(a, b, a - b + k) for a in range(N) for b in range(N) if 0 <= a - b + k < N]
print("triple junctions:", len(triple), "of", N*N, "a-b crossings")
print("a-b crossings with no c-line:", [(a, b) for a in range(N) for b in range(N) if not 0 <= a-b+k < N])

rng = np.random.default_rng(0)
W = rng.uniform(0.1, 1, (N, N)); x = rng.uniform(0, 1, N); z = rng.uniform(0, 1, N)

# Ideal multiplicative junction: I(a->b) = W_ab * x_a * z_c  (e.g. subthreshold FG/memtransistor)
y_sum = np.zeros(N)
for a, b, c in triple: y_sum[b] += W[a, b] * x[a] * z[c]
# Closed form: y = (W o T(z))^T x, T(z)_ab = z_{a-b+k} (Toeplitz, zero outside band)
T = np.array([[z[a-b+k] if 0 <= a-b+k < N else 0 for b in range(N)] for a in range(N)])
print("y == (W∘T(z))^T x :", np.allclose(y_sum, (W*T).T @ x))
# Uniform weights -> windowed cross-correlation of x and z
y_corr = np.zeros(N)
for a, b, c in triple: y_corr[b] += x[a] * z[c]
full = np.correlate(z, x, mode="full")          # lags -(N-1)..(N-1)
print("W=1 gives correlation lags:", np.allclose(y_corr, full[N-1-k+np.arange(N)][::-1]) or
      np.allclose(y_corr, [sum(x[a]*z[a-b+k] for a in range(N) if 0<=a-b+k<N) for b in range(N)]))
# Rhombus extension: 2N-1 c-lines -> full linear convolution (c' = b - a + N-1 reversed)
yc = np.zeros(2*N-1)
for a in range(N):
    for b in range(N): yc[a+b] += x[a]*z[b]
print("full convolution with 2N-1 lines:", np.allclose(yc, np.convolve(x, z)))

# Passive (linear) Delta junctions: terminal behaviour is a symmetric Laplacian -> reciprocal, linear
L = np.zeros((3*N, 3*N))
def add(i, j, g): L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for a, b, c in triple:
    for (i, j) in [(a, N+b), (N+b, 2*N+c), (2*N+c, a)]: add(i, j, rng.uniform(0.1, 1))
print("passive network Laplacian symmetric:", np.allclose(L, L.T), "| rank", np.linalg.matrix_rank(L))

# Figure: triangular layout vs sheared square layout (same topology)
fig, ax = plt.subplots(1, 2, figsize=(10, 4.6))
for p, (title, f) in enumerate([("Triangular layout (sketch)", lambda a,b:(a-0.5*b, b*np.sqrt(3)/2)),
                                 ("Equivalent: square crossbar + diagonals", lambda a,b:(a, b))]):
    for a in range(N): ax[p].plot(*zip(f(a,0), f(a,N-1)), 'r', lw=1)
    for b in range(N): ax[p].plot(*zip(f(0,b), f(N-1,b)), color='goldenrod', lw=1)
    for c in range(N):
        pts = [f(a,b) for a,b,cc in triple if cc==c]; ax[p].plot(*zip(*pts), 'g', lw=1)
    for a in range(N):
        for b in range(N):
            t = 0 <= a-b+k < N
            ax[p].plot(*f(a,b), 'ko' if t else 'kx', ms=6 if t else 5)
    ax[p].set_title(title); ax[p].set_aspect('equal'); ax[p].axis('off')
fig.text(0.5, 0.02, "o: triple junction (a,b,c=a-b+2), 19 total;  x: a-b only, 6 total", ha='center')
plt.savefig("trigrid_topology.png", dpi=150, bbox_inches='tight')
