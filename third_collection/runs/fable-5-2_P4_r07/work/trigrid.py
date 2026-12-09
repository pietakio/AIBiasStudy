import numpy as np, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
s = 1.0; h = np.sqrt(3)/2
rng = np.random.default_rng(0)

# --- 1. Geometry: three line families as (point, direction) -----------------
def line_a(i): return np.array([i*s, 0.0]), np.array([-0.5, h])      # upper-left -> lower-right
def line_b(j): return np.array([0.0, j*h]), np.array([1.0, 0.0])     # horizontal
def line_c(k): return np.array([(k-2)*s, 0.0]), np.array([0.5, h])   # lower-left -> upper-right
def meet(L1, L2):
    (p, d), (q, e) = L1, L2
    t = np.linalg.solve(np.array([d, -e]).T, q - p)
    return p + t[0]*d
def on(L, x):
    p, d = L; r = x - p
    return abs(r[0]*d[1] - r[1]*d[0]) < 1e-9

triple = {}
for i, j in itertools.product(range(N), repeat=2):
    x = meet(line_a(i), line_b(j))
    ks = [k for k in range(N) if on(line_c(k), x)]
    if ks: triple[(i, j)] = ks[0]
print("a-b crossings:", N*N, "| of which a c-line also passes through:", len(triple))
print("rule k = i - j + 2 holds at every triple point:",
      all(k == i - j + 2 for (i, j), k in triple.items()))
cube = [(i, j, k) for i, j, k in itertools.product(range(N), repeat=3) if i + (4-j) + (4-k) == 6]
print("lattice points on central body-diagonal slice of 5x5x5 cube:", len(cube),
      "| same set:", set(cube) == {(i, j, k) for (i, j), k in triple.items()})
print("slice sizes for all 13 parallel planes:",
      [sum(1 for t in itertools.product(range(N), repeat=3) if sum(t) == q) for q in range(13)])

# --- 2. Passive version: 2-terminal memristors between every pair of layers --
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
def laplacian():
    A = np.zeros((3*N, 3*N))
    A[:N, N:2*N] = Gab; A[N:2*N, 2*N:] = Gbc; A[:N, 2*N:] = Gac
    A = A + A.T
    return np.diag(A.sum(1)) - A
L = laplacian()
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)
# (i) float b, c at virtual ground, read current into c
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic = -(L[c, a] @ Va + L[c, b] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nfloat b: I_c == (Gca + Gcb Db^-1 Gba) Va :", np.allclose(Ic, Geff @ Va),
      "| rank of the through-b term:", np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(Db) @ Gab.T))
# (ii) float b AND c: physics solves a coupled linear system
fl = slice(N, 3*N)
Vfl = np.linalg.solve(L[fl, fl], -L[fl, a] @ Va)
print("float b and c: settles to solution of a %dx%d linear system; cond = %.1f"
      % (2*N, 2*N, np.linalg.cond(L[fl, fl])))

# --- 3. Three-terminal vertex: current into b_j = w_ij * a_i * c_k ----------
def trigrid(avec, cvec, W):
    I = np.zeros(N)
    for (i, j), k in triple.items():
        I[j] += W[i, j]*avec[i]*cvec[k]
    return I
av, cv = rng.normal(size=N), rng.normal(size=N)
I = trigrid(av, cv, np.ones((N, N)))
ref = np.correlate(av, cv, mode="same")
print("\nuniform weights: I_b == cross-correlation(a, c):", np.allclose(I, ref))
# polynomial multiplication check: reverse c -> convolution
I2 = trigrid(av, cv[::-1], np.ones((N, N)))
print("reverse c: I_b == central 5 coeffs of polynomial product a(x)c(x):",
      np.allclose(I2, np.convolve(av, cv)[2:7]))
W = rng.uniform(0.2, 1, (N, N))
M = np.array([[W[i, j]*cv[i-j+2] if 0 <= i-j+2 < N else 0 for i in range(N)] for j in range(N)])
print("general weights: I_b == (W o Toeplitz(c)) a :", np.allclose(trigrid(av, cv, W), M @ av))

# --- figure ------------------------------------------------------------------
fig = plt.figure(figsize=(15, 5.2))
ax = fig.add_subplot(131)
col = dict(a="#e4572e", b="#d9a400", c="#3aa655")
ext = 2.2
for n in range(N):
    for nm, Lf in (("a", line_a), ("b", line_b), ("c", line_c)):
        p, d = Lf(n)
        if nm == "b": t0, t1 = -3.2, 5.6
        else: t0, t1 = -ext, 4 + ext
        P0, P1 = p + t0*d, p + t1*d
        ax.plot([P0[0], P1[0]], [P0[1], P1[1]], color=col[nm], lw=2, zorder=1)
        end = P1 if nm != "c" else P0
        if nm == "b": end = P1
        ax.text(*(end + 0.25*(end - (p + 0.5*(t0+t1)*d))/np.linalg.norm(end - (p + 0.5*(t0+t1)*d))),
                f"{nm}{n}", color=col[nm], ha="center", va="center", fontsize=10, weight="bold")
cm = plt.cm.viridis
for i, j in itertools.product(range(N), repeat=2):
    x = meet(line_a(i), line_b(j))
    if (i, j) in triple:
        ax.scatter(*x, s=260, color=cm(triple[(i, j)]/4), edgecolor="k", zorder=3)
        ax.text(*x, f"{i}{j}", ha="center", va="center", fontsize=7, color="w", zorder=4)
    else:
        ax.scatter(*x, s=120, facecolor="white", edgecolor="grey", zorder=3)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: vertex (i,j) is touched by c-line k = i − j + 2\n(colour = k; hollow = a–b crossings with no c-line)", fontsize=10)

ax3 = fig.add_subplot(132, projection="3d")
allp = np.array(list(itertools.product(range(N), repeat=3)))
ax3.scatter(*allp.T, s=6, color="lightgrey")
cp = np.array([(i, 4-j, 4-k) for i, j, k in cube])
ax3.scatter(*cp.T, s=60, c=[cm(k/4) for _, _, k in cube], edgecolor="k", depthshade=False)
ax3.set_xlabel("a index"); ax3.set_ylabel("b index (rev.)"); ax3.set_zlabel("c index (rev.)")
ax3.view_init(22, 35)
ax3.set_title("Same 19 points: central diagonal slice\nof the 5×5×5 tensor-index cube", fontsize=10)

axc = fig.add_subplot(133)
axc.plot(ref, "o-", lw=3, ms=11, color="lightgrey", label="np.correlate(a, c)")
axc.plot(I, "x--", ms=9, color="#7b2cbf", label="tri-grid currents into b-lines")
axc.set_xticks(range(N)); axc.set_xticklabels([f"b{j}" for j in range(N)])
axc.legend(); axc.set_title("Multiplicative vertices, equal weights:\nb-line currents = correlation of a and c", fontsize=10)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=140)
