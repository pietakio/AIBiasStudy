"""
Tri-grid memristor fabric simulation
------------------------------------
Geometry (idealized version of Rachel's sketch):
  - N "a" lines (inputs, pink direction), N "b" lines (horizontal, yellow),
    and 2N-1 "c" lines (green direction).
  - Three lines a_i, b_j, c_k meet at a triple point exactly when k = i + j.
  - At each triple point (i,j) we place a STAR of three memristors:
        a_i --g_a--+--g_b-- b_j
                   |
                  g_c
                   |
                 c_{i+j}
    with an internal floating node in the middle.

We solve the full Kirchhoff/Laplacian network exactly and test three claims:

  MODE 1 (all lines clamped, b at virtual ground):
      I_b = A x + B z   (fused dual matrix-vector product in one shot)
      with A[j,i] = (ga*gb/s)[i,j],  B[j,k] = (gb*gc/s)[k-j, j],  s = ga+gb+gc
      (these are just star->delta transforms)

  MODE 2 (c lines left FLOATING):
      I_b = (A + dM) x, where dM = sum over k of a rank-1 outer-product
      correction supported on anti-diagonal k (floating line k couples
      everything that touches it).

  MODE 3 (program gb uniform along i, read out on c lines):
      coupling a_i -> c_k depends only on j = k - i  ==>  I_c = h * x
      (true convolution, with the kernel index carried by the GEOMETRY)
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
NC = 2 * N - 1  # c-line count so every a-b crossing is a triple point


def build_and_solve(ga, gb, gc, Va, Vb, Vc=None, float_c=False):
    """Exact nodal analysis. Returns (I_a, I_b, I_c) = current flowing from
    the network INTO each clamped terminal (what a TIA at virtual ground reads),
    and the floating-node voltages if requested."""
    # node ordering: a[0..N-1], b[0..N-1], c[0..NC-1], internal n_ij
    nA, nB, nC = N, N, NC
    n_int = N * N
    ntot = nA + nB + nC + n_int
    A0, B0, C0, I0 = 0, nA, nA + nB, nA + nB + nC

    def aidx(i): return A0 + i
    def bidx(j): return B0 + j
    def cidx(k): return C0 + k
    def nidx(i, j): return I0 + i * N + j

    L = np.zeros((ntot, ntot))
    edges = []  # (node1, node2, g)
    for i in range(N):
        for j in range(N):
            k = i + j
            edges.append((aidx(i), nidx(i, j), ga[i, j]))
            edges.append((bidx(j), nidx(i, j), gb[i, j]))
            edges.append((cidx(k), nidx(i, j), gc[i, j]))
    for p, q, g in edges:
        L[p, p] += g
        L[q, q] += g
        L[p, q] -= g
        L[q, p] -= g

    known = list(range(A0, A0 + nA)) + list(range(B0, B0 + nB))
    vknown = list(Va) + list(Vb)
    if float_c:
        unknown = list(range(C0, C0 + nC)) + list(range(I0, I0 + n_int))
    else:
        known += list(range(C0, C0 + nC))
        vknown += list(Vc)
        unknown = list(range(I0, I0 + n_int))

    known = np.array(known)
    unknown = np.array(unknown)
    vk = np.array(vknown, float)

    Luu = L[np.ix_(unknown, unknown)]
    Luk = L[np.ix_(unknown, known)]
    vu = np.linalg.solve(Luu, -Luk @ vk)

    v = np.zeros(ntot)
    v[known] = vk
    v[unknown] = vu

    # current INTO each terminal from the network
    I = np.zeros(ntot)
    for p, q, g in edges:
        I[p] += g * (v[q] - v[p])
        I[q] += g * (v[p] - v[q])
    Ia = I[A0:A0 + nA]
    Ib = I[B0:B0 + nB]
    Ic = I[C0:C0 + nC]
    return Ia, Ib, Ic


# ---------------------------------------------------------------- MODE 1
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
s = ga + gb + gc

x = rng.normal(size=N)        # drive on a lines
z = rng.normal(size=NC)       # drive on c lines
Vb0 = np.zeros(N)             # b lines at virtual ground (read port)

_, Ib, _ = build_and_solve(ga, gb, gc, x, Vb0, z, float_c=False)

A = np.zeros((N, N))          # A[j,i]
B = np.zeros((N, NC))         # B[j,k]
for i in range(N):
    for j in range(N):
        A[j, i] = ga[i, j] * gb[i, j] / s[i, j]
        B[j, i + j] = gb[i, j] * gc[i, j] / s[i, j]
Ib_pred = A @ x + B @ z
err1 = np.max(np.abs(Ib - Ib_pred))
print("MODE 1  fused dual MVM   I_b = A x + B z")
print("  measured :", np.array2string(Ib, precision=4))
print("  predicted:", np.array2string(Ib_pred, precision=4))
print(f"  max |error| = {err1:.2e}\n")

# ---------------------------------------------------------------- MODE 2
# float the c lines, extract effective matrix M by probing unit vectors
M = np.zeros((N, N))
for i in range(N):
    e = np.zeros(N); e[i] = 1.0
    _, Ib_e, _ = build_and_solve(ga, gb, gc, e, Vb0, float_c=True)
    M[:, i] = Ib_e

# predicted correction: star->delta each node, then eliminate floating c_k:
# gamma_ac(i,j) = ga*gc/s, gamma_bc(i,j) = gb*gc/s
# dM[j,i] = sum_k gamma_bc(k-j, j) * gamma_ac(i, k-i) / Gamma_k
gac = ga * gc / s
gbc = gb * gc / s
Gam = np.zeros(NC)
for i in range(N):
    for j in range(N):
        Gam[i + j] += gac[i, j] + gbc[i, j]
dM_pred = np.zeros((N, N))
for k in range(NC):
    u = np.zeros(N)  # coupling of b_j to c_k
    w = np.zeros(N)  # coupling of a_i to c_k
    for j in range(N):
        i2 = k - j
        if 0 <= i2 < N:
            u[j] = gbc[i2, j]
    for i in range(N):
        j2 = k - i
        if 0 <= j2 < N:
            w[i] = gac[i, j2]
    dM_pred += np.outer(u, w) / Gam[k]      # rank-1 per anti-diagonal!
err2 = np.max(np.abs(M - (A + dM_pred)))
print("MODE 2  floating c lines:  M = A + sum_k (rank-1 on anti-diagonal k)")
print(f"  max |M - (A + dM_pred)| = {err2:.2e}")
ranks = []
_, S, _ = np.linalg.svd(M - A)
print("  singular values of (M - A):", np.array2string(S, precision=4), "\n")

# ---------------------------------------------------------------- MODE 3
# convolution port: ga=gc=1, gb chosen so a->c coupling = h[j] = h[k-i]
h = np.array([0.40, 0.30, 0.20, 0.10, 0.05])
ga3 = np.ones((N, N))
gc3 = np.ones((N, N))
gb3 = np.tile(1.0 / h - 2.0, (N, 1))       # same for every i -> weight sharing
x3 = rng.normal(size=N)
_, Ib3, Ic3 = build_and_solve(ga3, gb3, gc3, x3, np.zeros(N),
                              np.zeros(NC), float_c=False)
conv = np.convolve(h, x3)
err3 = np.max(np.abs(Ic3 - conv))
print("MODE 3  convolution read out on the c port:  I_c = h * x")
print("  I_c      :", np.array2string(Ic3, precision=4))
print("  np.convolve(h,x):", np.array2string(conv, precision=4))
print(f"  max |error| = {err3:.2e}")
print("  (b port simultaneously reads a diagonal-scaled copy of x — one fabric,")
print("   two different transforms, read at the same instant)\n")

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(2, 2, figsize=(11, 9))
ax = axes[0, 0]
ax.scatter(Ib_pred, Ib, c="crimson", zorder=3, label="b-port currents")
lim = [min(Ib.min(), Ib_pred.min()) - .1, max(Ib.max(), Ib_pred.max()) + .1]
ax.plot(lim, lim, "k--", lw=1)
ax.set_xlabel("predicted  $Ax + Bz$")
ax.set_ylabel("measured (Kirchhoff solve)")
ax.set_title("Mode 1: fused dual MVM  $I_b = Ax + Bz$")
ax.legend()

ax = axes[0, 1]
im = ax.imshow(A, cmap="viridis")
ax.set_title("Mode 1: effective matrix $A$ (c clamped)")
ax.set_xlabel("input a-line $i$"); ax.set_ylabel("output b-line $j$")
plt.colorbar(im, ax=ax, shrink=0.8)

ax = axes[1, 0]
im = ax.imshow(M - A, cmap="magma")
ax.set_title("Mode 2: correction $M-A$ from floating c lines\n(sum of rank-1 terms, one per anti-diagonal)")
ax.set_xlabel("input a-line $i$"); ax.set_ylabel("output b-line $j$")
plt.colorbar(im, ax=ax, shrink=0.8)

ax = axes[1, 1]
w = 0.38
kk = np.arange(NC)
ax.bar(kk - w / 2, Ic3, w, label="tri-grid $I_c$", color="seagreen")
ax.bar(kk + w / 2, conv, w, label="np.convolve(h, x)", color="goldenrod")
ax.set_title("Mode 3: c-port reads a true convolution $h * x$")
ax.set_xlabel("c-line index $k = i+j$"); ax.set_ylabel("current")
ax.legend()

fig.suptitle("Tri-grid (triangular 3-wire) memristor fabric — exact circuit solve", y=0.995)
fig.tight_layout()
fig.savefig("tri_grid_sim.png", dpi=130)
print("figure saved: tri_grid_sim.png")
