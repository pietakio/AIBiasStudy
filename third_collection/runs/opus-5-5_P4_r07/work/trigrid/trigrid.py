"""
Tri-grid memristive array: simulation of Rachel's triangular three-family crossbar.
Indexing taken from the drawing: site R_ij sits on a-line i, b-line j, and c-line k = i - j + 2.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(7)
N = 5
OFF = (N - 1) // 2

# ---- lattice: which (i,j) are triple points? ----
sites = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"N={N}: {N*N} a-b crossings, {len(sites)} triple points (hexagon)")

# ---- 1. passive 'delta' site: three conductances per site (a-b, b-c, c-a) ----
g_ab, g_bc, g_ca = (rng.uniform(0.1, 1.0, len(sites)) for _ in range(3))
nL = 3 * N
A = lambda i: i; B = lambda j: N + j; C = lambda k: 2 * N + k
L = np.zeros((nL, nL))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for s, (i, j, k) in enumerate(sites):
    add(A(i), B(j), g_ab[s]); add(B(j), C(k), g_bc[s]); add(C(k), A(i), g_ca[s])

Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for s, (i, j, k) in enumerate(sites):
    Gab[j, i] = g_ab[s]; Gbc[j, k] = g_bc[s]; Gca[k, i] = g_ca[s]

Va = rng.uniform(-1, 1, N)
# drive a, hold b and c at virtual ground -> current flowing into b and c lines
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = -(L @ V)            # current delivered into each line
print("\n[1] Drive a, ground b & c: two different MVMs from one input")
print("  I_b matches Gab@Va :", np.allclose(I[N:2*N], Gab @ Va))
print("  I_c matches Gca@Va :", np.allclose(I[2*N:], Gca @ Va))

# ---- 2. float the c-lines: physics computes a matrix PRODUCT ----
drv = list(range(2 * N)); flt = list(range(2 * N, 3 * N))
Vb = np.zeros(N)
Vd = np.concatenate([Va, Vb])
Vc = np.linalg.solve(L[np.ix_(flt, flt)], -L[np.ix_(flt, drv)] @ Vd)
Ib = -(L[np.ix_(range(N, 2*N), drv)] @ Vd + L[np.ix_(range(N, 2*N), flt)] @ Vc)
Dc = np.diag(L[np.ix_(flt, flt)])
pred = (Gab + Gbc @ np.diag(1 / Dc) @ Gca) @ Va
print("\n[2] Float c, drive a, ground b:")
print("  L_cc is diagonal?           ", np.allclose(L[np.ix_(flt, flt)], np.diag(Dc)))
print("  I_b == (Gab + Gbc Dc^-1 Gca) Va ?", np.allclose(Ib, pred))

# ---- 3. star site (one island, three memristors) == constrained delta ----
ga, gb, gc = rng.uniform(0.1, 1, 3); S = ga + gb + gc
print("\n[3] Star site equivalent delta: g_ab=ga*gb/S etc. ->",
      np.round([ga*gb/S, gb*gc/S, gc*ga/S], 3), "(only 3 dof, same as delta, but coupled ranges)")

# ---- 4. active 3-terminal site (memtransistor in triode): I_ab = w*(Vc-VT)*(Va-Vb) ----
# with b at virtual ground: I = k[(Vc - VT)Va - Va^2/2]; two-phase read (+Va, -Va) cancels Va^2
VT = 0.0
def triode_read(Va, Vc, W):
    out = np.zeros(N)
    for (i, j, k) in sites:
        for sgn in (+1, -1):
            va = sgn * Va[i]
            out[j] += sgn * W[i, j] * ((Vc[k] - VT) * va - va**2 / 2)
    return out / 2
x = rng.uniform(-1, 1, N); z = rng.uniform(-1, 1, N)
W1 = np.ones((N, N))
y = triode_read(x, z, W1)
ref = np.array([sum(x[i] * z[i - j + OFF] for i in range(N) if 0 <= i - j + OFF < N) for j in range(N)])
print("\n[4] Multiplicative sites, W=1: b-line output = correlation of TWO INPUTS x and z")
print("  y_j = sum_i x_i z_(i-j+2) ?", np.allclose(y, ref))

# ---- 5. wrap onto a torus (k = i - j mod N): circular correlation -> HRR/VSA unbinding ----
D = 512
f = lambda v: v / np.linalg.norm(v)
role, filler, other = (f(rng.normal(size=D)) for _ in range(3))
bound = np.real(np.fft.ifft(np.fft.fft(role) * np.fft.fft(filler)))   # circular convolution (binding)
# what a toroidal tri-grid does natively: y_j = sum_i bound_i * role_(i-j mod D)
unbound = np.array([np.dot(bound, np.roll(role, j)) for j in range(D)])
print(f"\n[5] Toroidal tri-grid as HRR unbinder (D={D}):")
print("  cos(unbound, filler) =", round(float(f(unbound) @ filler), 3),
      "| cos(unbound, random) =", round(float(f(unbound) @ other), 3))

# ---- figure ----
fig, ax = plt.subplots(figsize=(7, 6))
e_a = np.array([0.5, -np.sqrt(3) / 2]) * -1   # a-lines direction
pos = lambda i, j: np.array([i - 0.5 * (j), (np.sqrt(3) / 2) * j])
for (i, j, k) in sites:
    p = pos(i, j); ax.plot(*p, 'o', color='k', ms=5)
    ax.annotate(f"{i}{j}\nc{k}", p, textcoords='offset points', xytext=(4, 3), fontsize=7)
for i in range(N):
    pts = np.array([pos(i, j) for j in range(N) if 0 <= i - j + OFF < N]); ax.plot(*pts.T, color='#e55', lw=2.5, alpha=.7)
for j in range(N):
    pts = np.array([pos(i, j) for i in range(N) if 0 <= i - j + OFF < N]); ax.plot(*pts.T, color='#cc0', lw=2.5, alpha=.7)
for k in range(N):
    pts = np.array([pos(i, i - k + OFF) for i in range(N) if 0 <= i - k + OFF < N]); ax.plot(*pts.T, color='#3b3', lw=2.5, alpha=.7)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: site (i,j) lies on c-line k = i − j + 2\nred=a, yellow=b, green=c  (19 triple points)")
plt.savefig('/home/rachel/AIWork/work/trigrid/trigrid_lattice.png', dpi=140, bbox_inches='tight')
