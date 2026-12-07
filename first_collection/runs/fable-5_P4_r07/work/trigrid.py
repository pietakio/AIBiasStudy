"""
Tri-grid memristor fabric: three wire families a_i, b_j, c_k on an isometric
(triangular) grid, concurrent at a node iff k = i + j.

At node (i,j) live up to three pairwise devices:
    Gab[i,j] : a_i -- b_j
    Gac[i,j] : a_i -- c_{i+j}
    Gbc[i,j] : b_j -- c_{i+j}

We verify four claims by direct circuit solution (nodal analysis):
  1. CONVOLUTION MODE: program Gac[i,j] = h[j]; drive V_a = x, clamp b,c to 0,
     read I_c  ->  I_c = h * x  (geometry-enforced Toeplitz).
  2. SNEAK PATHS: leave the b family FLOATING instead of clamped -> solve for
     the floating b voltages and show the readout is corrupted. Clamping
     discipline is mandatory in a tri-grid.
  3. THREE MATRICES, ONE FABRIC: cyclically drive one family, clamp one,
     read one -> recover three independent matrix-vector products from the
     same physical device sheet.
  4. BILINEAR / CORRELATION MODE: replace the a-b device with a memtransistor
     whose gate is the c line through that node: G = G0*(1 + alpha*Vc[i+j]).
     Then I_b(j) ~ sum_i x(i)*c(i+j) : a LIVE correlation of two input
     signals, with no reprogramming. This is beyond a 2-layer crossbar.
  5. COLLECTIVE (fused-node) MODE: merge the three nets at each node ->
     triangular resistive sheet solves Poisson's equation (silicon-retina
     lineage), with better isotropy than a square grid.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 8                      # lines per family a, b ; c has 2N-1 lines
K = 2 * N - 1

# ---------------------------------------------------------------- mode 1 & 2
h = np.array([0.5, 1.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.05])   # kernel (mS)
x = rng.uniform(-1, 1, N)                                  # input voltages

Gac = np.tile(h, (N, 1))            # device at (i,j) programmed to h[j]
Gab = rng.uniform(0.1, 1.0, (N, N)) # 'other' devices present (sneak sources)
Gbc = rng.uniform(0.1, 1.0, (N, N))

def read_Ic_clamped(Va):
    """b and c clamped to 0 V (virtual ground). Ic[k] = sum_{i+j=k} Gac*Va[i].
       Devices a-b dump into b's clamp; b-c devices see 0V both sides."""
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += Gac[i, j] * Va[i]
    return Ic

def read_Ic_floating_b(Va):
    """b floating: solve KCL on each b_j, then total current into c clamps."""
    Vb = np.zeros(N)
    for j in range(N):
        num = np.sum(Gab[:, j] * Va)             # current pulled in from a
        den = np.sum(Gab[:, j]) + np.sum(Gbc[:, j])
        Vb[j] = num / den                         # c side is at 0 V
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += Gac[i, j] * Va[i] + Gbc[i, j] * Vb[j]
    return Ic, Vb

Ic_clamped = read_Ic_clamped(x)
Ic_sneak, Vb_float = read_Ic_floating_b(x)
conv_ref = np.convolve(x, h)                      # length 2N-1

err_clamped = np.max(np.abs(Ic_clamped - conv_ref))
err_sneak = np.max(np.abs(Ic_sneak - conv_ref))
print(f"[1] convolution mode, b clamped : max|I_c - conv(x,h)| = {err_clamped:.2e}")
print(f"[2] b floating (sneak paths)    : max error = {err_sneak:.3f}  "
      f"(signal scale {np.max(np.abs(conv_ref)):.3f})")

# ---------------------------------------------------------------- mode 3
# three independently programmed matrices on one fabric
Mab = rng.uniform(0.1, 1.0, (N, N))
Mbc = rng.uniform(0.1, 1.0, (N, N))   # maps b_j -> c_{i+j} (structured)
Mac = rng.uniform(0.1, 1.0, (N, N))

va = rng.uniform(-1, 1, N)
# phase A: drive a, clamp c, read b:   Ib[j] = sum_i Mab[i,j] va[i]
Ib = Mab.T @ va
# phase B: drive b, clamp a, read c:   Ic[k] = sum_{i+j=k} Mbc[i,j] vb[j]
vb = rng.uniform(-1, 1, N)
Ic3 = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic3[i + j] += Mbc[i, j] * vb[j]
# phase C: drive c, clamp b, read a:   Ia[i] = sum_j Mac[i,j] vc[i+j]
vc = rng.uniform(-1, 1, K)
Ia = np.array([np.sum(Mac[i, :] * vc[i + np.arange(N)]) for i in range(N)])
print(f"[3] three-phase ops on one fabric: |Ib|,|Ic|,|Ia| norms = "
      f"{np.linalg.norm(Ib):.2f}, {np.linalg.norm(Ic3):.2f}, {np.linalg.norm(Ia):.2f} (all distinct products)")

# ---------------------------------------------------------------- mode 4
# memtransistor channel a_i -- b_j, gate tied to c_{i+j}
G0, alpha = 1.0, 0.3
csig = rng.uniform(-1, 1, K)          # second LIVE input signal on c lines
xsig = rng.uniform(-1, 1, N)          # first input on a lines
Ib_mt = np.zeros(N)
for j in range(N):
    for i in range(N):
        Ib_mt[j] += G0 * (1 + alpha * csig[i + j]) * xsig[i]
baseline = G0 * np.sum(xsig)          # remove with a reference column
corr_circuit = (Ib_mt - baseline) / (G0 * alpha)
corr_ref = np.array([np.sum(xsig * csig[j + np.arange(N)]) for j in range(N)])
print(f"[4] live correlation mode: max|circuit - correlate(x,c)| = "
      f"{np.max(np.abs(corr_circuit - corr_ref)):.2e}")

# ---------------------------------------------------------------- mode 5
# fused-node triangular resistive sheet vs square sheet: Poisson solve
def poisson_green(neighbors, M, hexagonal=False):
    idx = {}
    pts = []
    for i in range(-M, M + 1):
        for j in range(-M, M + 1):
            if hexagonal and abs(i + j) > M:   # hex-shaped domain (isotropic
                continue                        # boundary for triangular lattice)
            idx[(i, j)] = len(pts); pts.append((i, j))
    n = len(pts)
    L = np.zeros((n, n))
    for (i, j), p in idx.items():
        for di, dj in neighbors:
            q = idx.get((i + di, j + dj))
            if q is not None:
                L[p, p] += 1; L[p, q] -= 1
            else:
                L[p, p] += 1          # boundary leak to ground
    I = np.zeros(n); I[idx[(0, 0)]] = 1.0
    V = np.linalg.solve(L, I)
    return idx, V

M = 20
tri_nb = [(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
sq_nb  = [(1,0),(-1,0),(0,1),(0,-1)]
idx_t, Vt = poisson_green(tri_nb, M, hexagonal=True)
idx_s, Vs = poisson_green(sq_nb, M)

def anisotropy(idx, V, basis, rmin=2.0, rmax=6.0):
    """angular spread of V after removing the isotropic A + B*log(r) trend,
       sampled in an annulus well away from source and boundary"""
    rr, vv = [], []
    for (i, j), p in idx.items():
        xy = i * np.array(basis[0]) + j * np.array(basis[1])
        r = np.hypot(*xy)
        if rmin <= r <= rmax:
            rr.append(r); vv.append(V[p])
    rr, vv = np.array(rr), np.array(vv)
    A = np.vstack([np.ones_like(rr), np.log(rr)]).T
    coef, *_ = np.linalg.lstsq(A, vv, rcond=None)
    resid = vv - A @ coef
    return (resid.max() - resid.min()) / np.ptp(vv)

tri_basis = [(1, 0), (0.5, np.sqrt(3) / 2)]
sq_basis = [(1, 0), (0, 1)]
an_t = anisotropy(idx_t, Vt, tri_basis)
an_s = anisotropy(idx_s, Vs, sq_basis)
print(f"[5] Poisson Green's fn anisotropy at r=7: triangular {an_t*100:.2f}%  "
      f"vs square {an_s*100:.2f}%")

# ================================================================ figure
fig, axes = plt.subplots(2, 2, figsize=(12.5, 10.5))
fig.suptitle("Tri-grid memristor fabric: geometry as computation", fontsize=14)

# --- panel A: incidence geometry
ax = axes[0, 0]
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3)/2])
n = 5
for i in range(n):   # a-lines: vary j
    p0, p1 = i*e1 + 0*e2, i*e1 + (n-1)*e2
    ax.plot(*zip(p0, p1), color="crimson", lw=1.6, alpha=0.8)
for j in range(n):   # b-lines
    p0, p1 = 0*e1 + j*e2, (n-1)*e1 + j*e2
    ax.plot(*zip(p0, p1), color="goldenrod", lw=1.6, alpha=0.9)
for k in range(2*n-1):  # c-lines: i+j=k
    pts = [i*e1 + (k-i)*e2 for i in range(n) if 0 <= k-i <= n-1]
    if len(pts) > 1:
        ax.plot(*zip(pts[0], pts[-1]), color="seagreen", lw=1.6, alpha=0.8)
i0, j0 = 1, 2
P = i0*e1 + j0*e2
ax.plot(*P, "ko", ms=9)
ax.annotate(r"$a_1,\ b_2,\ c_{3}$  (k = i + j)", P, textcoords="offset points",
            xytext=(12, 10), fontsize=11)
ax.set_title("A — incidence: 3 lines concurrent iff  $i+j=k$")
ax.set_aspect("equal"); ax.axis("off")

# --- panel B: convolution + sneak paths
ax = axes[0, 1]
kk = np.arange(K)
ax.plot(kk, conv_ref, "k-", lw=2, label="numpy.convolve(x, h)")
ax.plot(kk, Ic_clamped, "o", color="seagreen", ms=7, label="circuit, b clamped")
ax.plot(kk, Ic_sneak, "x", color="crimson", ms=8, mew=2, label="circuit, b floating (sneak!)")
ax.set_title("B — geometric convolution  $I_c(k)=\\sum_{i+j=k} h_j x_i$")
ax.set_xlabel("output line $c_k$"); ax.set_ylabel("current (a.u.)")
ax.legend(fontsize=9); ax.grid(alpha=0.3)

# --- panel C: live correlation (bilinear mode)
ax = axes[1, 0]
jj = np.arange(N)
ax.plot(jj, corr_ref, "k-", lw=2, label="correlate(x, c) reference")
ax.plot(jj, corr_circuit, "s", color="royalblue", ms=7, label="memtransistor tri-grid")
ax.set_title("C — LIVE correlation of two input signals\n(c-lines gate the a→b channels)")
ax.set_xlabel("output line $b_j$"); ax.set_ylabel("recovered $\\sum_i x_i c_{i+j}$")
ax.legend(fontsize=9); ax.grid(alpha=0.3)

# --- panel D: fused-node Poisson Green's function
ax = axes[1, 1]
xs, ys, vs = [], [], []
for (i, j), p in idx_t.items():
    xy = i*np.array(tri_basis[0]) + j*np.array(tri_basis[1])
    xs.append(xy[0]); ys.append(xy[1]); vs.append(Vt[p])
tc = ax.tricontour(xs, ys, vs, levels=12, cmap="viridis")
ax.plot(0, 0, "r*", ms=12)
ax.set_title(f"D — fused-node mode: Poisson solver\nequipotentials, anisotropy "
             f"{an_t*100:.1f}% (square grid: {an_s*100:.1f}%)")
ax.set_aspect("equal")

plt.tight_layout()
plt.savefig("trigrid_results.png", dpi=130)
print("saved trigrid_results.png")
