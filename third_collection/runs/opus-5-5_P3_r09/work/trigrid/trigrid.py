"""Tri-grid (triangular-lattice crossbar) toy model.
Index convention from Rachel's sketch: vertex R_ab sits on c-line c = a - b + 2.
Equivalently a = b + c - 2  -> summing along an a-line sums over b + c = const  (convolution!)
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5

# ---------- 1. geometry: hexagon (her drawing) vs rhombus ----------
hexv = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
print("hexagon triple-points:", len(hexv), " (rows per b-line:",
      [sum(1 for v in hexv if v[1] == b) for b in range(N)], ")")

# ---------- 2. passive linear Y-device at every vertex ----------
# all wires held at fixed potentials (drivers or virtual-ground TIAs) -> vertices decouple
g = rng.uniform(0.2, 1.0, size=(len(hexv), 3))          # arm conductances (a,b,c)
def currents_linear(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (a, b, c), (ga, gb, gc) in zip(hexv, g):
        Vm = (ga*Va[a] + gb*Vb[b] + gc*Vc[c]) / (ga+gb+gc)   # centre node
        Ia[a] += ga*(Vm - Va[a]); Ib[b] += gb*(Vm - Vb[b]); Ic[c] += gc*(Vm - Vc[c])
    return Ia, Ib, Ic
x, y, z = rng.normal(size=(3, N))
I1 = currents_linear(x, 0*y, 0*z)[2]; I2 = currents_linear(0*x, y, 0*z)[2]
I12 = currents_linear(x, y, 0*z)[2]
print("linear device: superposition error on c-readout =", np.abs(I12 - (I1+I2)).max(),
      " -> only sums of MVMs, never products x_a*y_b")
Ia, Ib, Ic = currents_linear(x, y, z)
print("KCL: total current into all wires =", Ia.sum()+Ib.sum()+Ic.sum())

# ---------- 3. multiplicative 3-terminal device (memtransistor / FeFET) ----------
# gate=b-line, drain=c-line, source=a-line held at virtual ground.
# rhombus layout: every (b,c) pair exists -> N^2 devices, 2N-1 a-lines
rh = [(b + c, b, c) for b in range(N) for c in range(N)]      # a index = b + c (offset dropped)
def readout_a(xb, zc, k, model="ideal", Vth=0.0):
    out = np.zeros(2*N - 1)
    for (a, b, c) in rh:
        Vgs, Vds = xb[b] - Vth, zc[c]
        I = k[b, c]*Vgs*Vds if model == "ideal" else k[b, c]*(Vgs*Vds - 0.5*Vds**2)
        out[a] += I
    return out
xs = rng.uniform(0.2, 1.0, N)       # gate overdrive (positive)
zs = rng.uniform(-0.1, 0.1, N)      # small drain voltages (triode region)
ones = np.ones((N, N))
y_ideal = readout_a(xs, zs, ones)
print("uniform k, ideal device: max |tri-grid - np.convolve| =",
      np.abs(y_ideal - np.convolve(xs, zs)).max())
y_tri = readout_a(xs, zs, ones, "triode")
y_diff = 0.5*(y_tri - readout_a(xs, -zs, ones, "triode"))      # differential: +Vds / -Vds
print("triode model rel. error:", np.abs(y_tri - y_ideal).max()/np.abs(y_ideal).max(),
      "| with differential drive:", np.abs(y_diff - y_ideal).max())
K = rng.uniform(0.3, 1.0, (N, N))   # programmed weights -> trilinear form y_a = sum_{b+c=a} K_bc x_b z_c
yK = readout_a(xs, zs, K)
ref = np.array([sum(K[b, a-b]*xs[b]*zs[a-b] for b in range(N) if 0 <= a-b < N) for a in range(2*N-1)])
print("programmed weights: max err vs trilinear formula =", np.abs(yK - ref).max())

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
s3 = np.sqrt(3)/2
def pos(b, c): return (b*0.5 + c*1.0 - 0.0, b*s3)   # lattice coords
for axis, verts, title in [(ax[0], [(v[1], v[2]) for v in hexv], "Hexagon (your sketch): 19 triple points,\n3 weights-bands, every family has 5 lines"),
                           (ax[1], [(b, c) for (_, b, c) in rh], "Rhombus variant: all 25 (b,c) pairs,\n9 a-lines collect b+c = const")]:
    P = np.array([pos(b, c - (2 if axis is ax[0] else 0) + (b if axis is ax[0] else 0)) for b, c in verts])
    axis.scatter(*P.T, s=90, c="k", zorder=3)
    axis.set_title(title, fontsize=10); axis.set_aspect("equal"); axis.axis("off")
# recompute hexagon positions properly using (a,b): x = a - b/2 ... simple affine
ax[0].cla()
for (a, b, c) in hexv:
    X, Y = a - 0.5*b, b*s3
    ax[0].scatter(X, Y, s=90, c="k", zorder=3)
    ax[0].annotate(f"{a}{b}\nc{c}", (X, Y), xytext=(6, 4), textcoords="offset points", fontsize=7)
for b in range(N): ax[0].plot([-2.5, 4], [b*s3]*2, color="gold", lw=3, alpha=.5)
for a in range(N): ax[0].plot([a - 0.5*(-0.5), a - 0.5*4.5], [-0.5*s3, 4.5*s3], color="salmon", lw=3, alpha=.5)
for c in range(N):
    a0 = c - 2 - 0.5; ax[0].plot([a0 - 0.5*(-0.5) + 0.5, a0 + 5.5 - 0.5*5 ], [-0.5*s3, 4.5*s3], color="lightgreen", lw=0)
ax[0].set_title("Hexagon (your sketch): 19 triple points\nlabel 'ab', c = a - b + 2", fontsize=10)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[2].stem(np.arange(2*N-1), np.convolve(xs, zs), linefmt="C0-", markerfmt="C0o", basefmt=" ", label="np.convolve(x, z)")
ax[2].plot(np.arange(2*N-1), y_tri, "rs", mfc="none", ms=11, label="tri-grid, triode model")
ax[2].plot(np.arange(2*N-1), y_diff, "gx", ms=10, label="tri-grid, differential drive")
ax[2].set_xlabel("a-line index"); ax[2].set_ylabel("current (arb.)"); ax[2].legend(fontsize=8)
ax[2].set_title("Two *live* signals in, their convolution out", fontsize=10)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
