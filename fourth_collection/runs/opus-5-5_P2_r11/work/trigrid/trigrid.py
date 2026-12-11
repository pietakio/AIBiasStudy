"""Tri-grid (triangular three-family crossbar) analysis.
Index convention: with line normals n_a+n_b+n_c=0, every triple junction obeys i+j+k = S."""
import numpy as np, itertools, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)

# ---------- 1. Geometry: hexagon of side n, N = 2n-1 lines per family ----------
n = 3; N = 2*n - 1; S = 3*(n-1)
triples = [(i, j, S-i-j) for i in range(N) for j in range(N) if 0 <= S-i-j < N]
doubles = [(i, j) for i in range(N) for j in range(N) if not 0 <= S-i-j < N]
print(f"N={N} lines/family: {len(triples)} triple junctions, {len(doubles)} a-b crossings with no c line: {doubles}")

# geometric check: unit normals at 120 deg, line family m at offset index*pitch
ang = np.deg2rad([90, 210, 330]); nrm = np.c_[np.cos(ang), np.sin(ang)]
assert np.allclose(nrm.sum(0), 0)
def point(i, j):  # intersection of a_i and b_j (pitch 1, offsets chosen so S matches)
    off = -(N-1)/2
    return np.linalg.solve(nrm[:2], [i+off, j+off])
for i, j, k in triples:
    p = point(i, j); assert np.isclose(p @ nrm[2], k - (N-1)/2)
print("Geometry check passed: a_i ∩ b_j lies on c_k with k = S - i - j")

# ---------- 2. Passive (linear) mode: delta of 3 conductances per junction ----------
g = {t: rng.uniform(1e-6, 1e-4, 3) for t in triples}   # (g_ab, g_bc, g_ca)
def Ic_passive(Va, Vb):  # c lines held at virtual ground by TIAs
    I = np.zeros(N)
    for (i, j, k), (gab, gbc, gca) in g.items():
        I[k] += gca*Va[i] + gbc*Vb[j]
    return I
x, y = rng.normal(size=N), rng.normal(size=N)
lin_err = np.abs(Ic_passive(x, y) - Ic_passive(x, 0*y) - Ic_passive(0*x, y)).max()
print(f"Passive mode superposition residual: {lin_err:.1e}  -> purely linear (I_c = G_ca V_a + G_cb V_b)")

# ---------- 3. Gated (bilinear) mode: b line = gate, a->c channel ----------
def Ic_gated(Va, Vb, W, model="ideal", k_=1.0, Vt=0.0):
    I = np.zeros(N)
    for (i, j, kk) in triples:
        if model == "ideal":
            I[kk] += W[i, j]*Va[i]*Vb[j]
        else:   # triode MOSFET, source on c line (virtual ground): I = kW[(Vg-Vt)Vds - Vds^2/2]
            I[kk] += k_*W[i, j]*((Vb[j]-Vt)*Va[i] - 0.5*Va[i]**2)
    return I
W1 = np.ones((N, N))
full = np.convolve(x, y)                     # index i+j, length 2N-1
ref = np.array([full[S-k] for k in range(N)])  # c_k collects i+j = S-k
print("Uniform-weight gated hexagon vs numpy convolution (central taps):",
      np.allclose(Ic_gated(x, y, W1), ref))

# triode non-idealities and differential cancellation: I(+Va)-I(-Va) removes Va^2 term
xs, ys = 0.05*x, 0.5 + 0.2*y                 # small Vds, gate biased above Vt
Vt = 0.3
raw = Ic_gated(xs, ys, W1, "triode", Vt=Vt)
diff = 0.5*(Ic_gated(xs, ys, W1, "triode", Vt=Vt) - Ic_gated(-xs, ys, W1, "triode", Vt=Vt))
ideal = Ic_gated(xs, ys - Vt, W1)
print(f"Triode rel. error single-ended: {np.abs(raw-ideal).max()/np.abs(ideal).max():.2e}, "
      f"differential: {np.abs(diff-ideal).max()/np.abs(ideal).max():.1e}")

# ---------- 4. Rhombus patch: N a-lines, N b-lines, 2N-1 c-lines -> full convolution ----------
I_full = np.zeros(2*N-1)
for i, j in itertools.product(range(N), range(N)):
    I_full[i+j] += x[i]*y[j]
print("Rhombus (N x N x (2N-1)) gives full linear convolution:", np.allclose(I_full, full))

# ---------- 5. Figure ----------
fig, ax = plt.subplots(figsize=(7, 6.5))
cols = ["tab:red", "goldenrod", "tab:green"]
for m in range(3):
    d = np.array([-nrm[m, 1], nrm[m, 0]])
    for idx in range(N):
        p0 = nrm[m]*(idx-(N-1)/2)
        seg = np.array([p0-4*d, p0+4*d]); ax.plot(*seg.T, c=cols[m], lw=1.2, alpha=.7)
for i, j, k in triples:
    p = point(i, j); ax.plot(*p, "ko", ms=5); ax.text(p[0]+.06, p[1]+.08, f"{i}{j}{k}", fontsize=7)
for i, j in doubles:
    p = point(i, j); ax.plot(*p, "s", mfc="none", mec="k", ms=6)
ax.set_title("Tri-grid, N=5: dots = triple junctions (label ijk, i+j+k=6)\n"
             "open squares = a-b crossings with no c line")
ax.set_aspect("equal"); ax.set_xlim(-4.5, 4.5); ax.set_ylim(-4.5, 4.5); ax.axis("off")
fig.savefig("trigrid_lattice.png", dpi=150, bbox_inches="tight")
