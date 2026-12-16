"""
Tri-grid (triangular 3-family crossbar) exploration, following Rachel's sketch.
Labeling from the drawing:  site R_ij = a_i ∩ b_j ;  c-line through it: k = i - j + 2
Hexagon = all (i,j) in 0..4 with 0 <= k <= 4  -> 19 sites (the shaded region).
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"sites in hexagon: {len(sites)}  (of {N*N} a-b crossings)")

rng = np.random.default_rng(1)

# ---------- Mode A: passive two-terminal memristors (delta at each site) ----------
# All lines clamped (drivers / virtual-ground TIAs) -> output current on b_j:
#   I_bj = sum_sites Gab*(Va_i - Vb_j) + Gbc*(Vc_k - Vb_j)   -> linear: y = A x + B z
Gab = {s: rng.uniform(0.1, 1) for s in sites}
Gbc = {s: rng.uniform(0.1, 1) for s in sites}
def passive_Ib(Va, Vc):
    I = np.zeros(N)
    for s in sites:
        i, j, k = s
        I[j] += Gab[s] * Va[i] + Gbc[s] * Vc[k]   # b held at 0 V
    return I
x, z, x2 = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
lin_err = np.abs(passive_Ib(x + x2, z) + passive_Ib(np.zeros(N), z)
                 - passive_Ib(x, z) - passive_Ib(x2, z)).max()
print(f"Mode A (passive) superposition error: {lin_err:.1e}  -> purely linear, no products")

# ---------- Mode B: gated (memtransistor/FeFET-like) site ----------
# c = gate, a/b = channel. Triode region: I = kappa_ij * (Vg - Vth_ij) * Vds
kappa = np.ones((N, N))     # uniform for the pure demo
Vth = np.zeros((N, N))

def out_on_b(Va, Vc):        # drive a (drain) and c (gate), sense b (virtual ground)
    I = np.zeros(N)
    for i, j, k in sites:
        I[j] += kappa[i, j] * (Vc[k] - Vth[i, j]) * Va[i]
    return I

def out_on_a(Vb, Vc):        # same chip, swap roles: drive b, sense a
    I = np.zeros(N)
    for i, j, k in sites:
        I[i] += kappa[i, j] * (Vc[k] - Vth[i, j]) * Vb[j]
    return I

x, y, z = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)

Ib = out_on_b(x, z)
# expected: I_bj = sum_i x_i z_{i+2-j}  = cross-correlation of x and z at lag (2-j)
corr = np.correlate(z, x, mode="full")        # index m <-> lag m-(N-1)
expected_b = np.array([corr[(N - 1) + (2 - j)] for j in range(N)])
print("Mode B, sense b:  matches cross-correlation(x,z) 'same' window:",
      np.allclose(Ib, expected_b))

Ia = out_on_a(y, z)
conv = np.convolve(y, z)                      # 9 coefficients
print("Mode B, sense a:  matches convolution(y,z) central 5 coeffs (2..6):",
      np.allclose(Ia, conv[2:7]))

# Programmable Vth adds an ordinary weighted MVM on top:
Vth = rng.uniform(-0.3, 0.3, size=(N, N))
Ib2 = out_on_b(x, z)
W = np.zeros((N, N))
for i, j, k in sites:
    W[j, i] = Vth[i, j]
print("With programmed Vth:  I_b = corr(x,z) - W x :",
      np.allclose(Ib2, expected_b - W @ x))

# ---------- picture ----------
def pos(i, j):  # b horizontal; a-lines go down-right; c-lines go up-right
    return np.array([i + 0.5 * j, j * np.sqrt(3) / 2])
fig, ax = plt.subplots(figsize=(7, 6))
for j in range(N):   # b lines (yellow)
    p, q = pos(0, j), pos(N - 1, j)
    ax.plot([p[0], q[0]], [p[1], q[1]], color="gold", lw=6, alpha=.5, zorder=0)
for i in range(N):   # a lines (red)
    p, q = pos(i, 0), pos(i, N - 1)
    ax.plot([p[0], q[0]], [p[1], q[1]], color="salmon", lw=6, alpha=.5, zorder=0)
for k in range(N):   # c lines (green), only through hexagon sites
    pts = np.array([pos(i, j) for i, j, kk in sites if kk == k])
    ax.plot(pts[:, 0], pts[:, 1], color="limegreen", lw=6, alpha=.5, zorder=0)
for i in range(N):
    for j in range(N):
        p = pos(i, j)
        inside = 0 <= i - j + 2 < N
        ax.scatter(*p, s=260 if inside else 90, c="purple" if inside else "lightgray",
                   edgecolor="k", zorder=3)
        if inside:
            ax.text(p[0], p[1], f"{i}{j}\nc{i-j+2}", ha="center", va="center",
                    fontsize=6.5, color="w", zorder=4)
ax.set_title("Tri-grid: site (i,j) couples a_i, b_j, c_(i-j+2)\n"
             "19 three-line sites (purple) + 6 two-line crossings (gray)")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
print("saved trigrid_lattice.png")
