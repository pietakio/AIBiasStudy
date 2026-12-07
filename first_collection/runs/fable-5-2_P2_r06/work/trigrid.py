"""Tri-grid (three wire families on a triangular lattice) -- structural checks.

Wire families: a_i (red), b_j (yellow, horizontal), c_k (green), i,j,k = 0..N-1.
Vertex label R_ij = crossing of a_i and b_j, as in the sketch.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
n = (N - 1) // 2

# ---------- 1. incidence geometry -------------------------------------------
# axial hex coordinates (q, r): b = r + n, c = q + n, a = q + r + n
verts = [(q + r + n, r + n, q + n)
         for q in range(-n, n + 1) for r in range(-n, n + 1) if abs(q + r) <= n]
print(f"N = {N} wires per family, triple points = {len(verts)}")
assert all(k == i - j + n for i, j, k in verts)
print("incidence rule at every triple point:  k = i - j + n   (n = %d)" % n)
print("vertices per wire (a):", [sum(1 for v in verts if v[0] == i) for i in range(N)])

# ---------- 2. two-terminal devices: delta at every vertex -------------------
# three independent memristors per vertex: a-b, b-c, a-c
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)


def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A


L = laplacian(Gab, Gbc, Gac)
ia, ib, ic = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)

# (i) everything clamped: drive a, b and c at virtual ground -> two MVMs at once
Va = rng.normal(size=N)
V = np.zeros(3 * N); V[ia] = Va
I = L @ V
print("\n[clamped] I_b == -Gab^T Va :", np.allclose(I[ib], -Gab.T @ Va),
      "| I_c == -Gac^T Va :", np.allclose(I[ic], -Gac.T @ Va))

# (ii) b floating (KCL: I_b = 0), a driven, c at virtual ground
Lbb = L[np.ix_(ib, ib)]
Vb = np.linalg.solve(Lbb, -L[np.ix_(ib, ia)] @ Va)
V[ib] = Vb
Ic = (L @ V)[ic]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("[b floating] I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic, -Geff @ Va))
P = np.linalg.inv(Db) @ Gab.T
print("             V_b = P Va, P row sums (<=1, sub-stochastic):", np.round(P.sum(1), 3))

# (iii) sneak paths: read a0-b0 with all other lines floating, all devices = g
def read_conductance(L, p, q):
    Lp = np.linalg.pinv(L)
    return 1.0 / (Lp[p, p] + Lp[q, q] - 2 * Lp[p, q])

J = np.ones((N, N)); Z = np.zeros((N, N))
print("\n[sneak] apparent conductance of one device (true value 1.0), others floating:")
print("   bipartite  K_5,5   :", round(read_conductance(laplacian(J, Z, Z), 0, N), 3))
print("   tripartite K_5,5,5 :", round(read_conductance(laplacian(J, J, J), 0, N), 3))
hexmask = (Gab > 0).astype(float)
print("   hex tri-grid delta (a2-b2, centre):",
      round(read_conductance(laplacian(hexmask, (Gbc > 0) * 1.0, (Gac > 0) * 1.0), 2, N + 2), 3))
print("   hex, a-b devices only (a2-b2)     :",
      round(read_conductance(laplacian(hexmask, Z, Z), 2, N + 2), 3))

# ---------- 3. gated (three-terminal) vertex: c line modulates a-b channel ----
# ideal linear model: I(a_i <- b_j) = w_ij * c_k * (Vb_j - Va_i), k = i - j + n
w = np.ones((N, N))
b = rng.normal(size=N); c = rng.uniform(0.2, 1.0, size=N)
G_of_c = np.zeros((N, N))
for i, j, k in verts:
    G_of_c[i, j] = w[i, j] * c[k]
print("\n[gated] a-b conductance matrix set by the 5 gate voltages (Toeplitz, banded):")
print(np.round(G_of_c, 2))
Ia = G_of_c @ b                      # a lines at virtual ground, b driven
print("read on a:  I_a == conv(b, c) ('same') :", np.allclose(Ia, np.convolve(b, c)[n:n + N]))
a = rng.normal(size=N)
Ib = G_of_c.T @ a                    # b at virtual ground, a driven
print("read on b:  I_b == xcorr(a, c) ('same'):",
      np.allclose(Ib, np.correlate(a, c, mode="same")))
# inverse problem with a feedback loop (Sun/Ielmini-type): force I_a, solve for b
b_rec = np.linalg.solve(G_of_c, Ia)
print("feedback mode: deconvolution recovers b:", np.allclose(b_rec, b),
      "| cond(G) = %.1f" % np.linalg.cond(G_of_c))

# non-ideal: square-law FET in triode, I = beta[(Vg - VT) Vds - Vds^2/2]
def fet_read(bvec, cvec, vscale, VT=0.0, beta=1.0):
    out = np.zeros(N)
    for i, j, k in verts:
        vds = vscale * bvec[j]
        out[i] += beta * ((cvec[k] - VT) * vds - 0.5 * vds * abs(vds))
    return out / vscale

print("\n[gated, square-law FET] relative error of convolution vs. signal amplitude:")
ideal = np.convolve(b, c)[n:n + N]
for vs in (0.01, 0.05, 0.2):
    err = np.linalg.norm(fet_read(b, c, vs) - ideal) / np.linalg.norm(ideal)
    print(f"   |Vds| scale {vs:4.2f} x gate overdrive scale: error = {100 * err:5.2f} %")

# ---------- 4. figure ---------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
cmap = plt.get_cmap("viridis")
for i, j, k in verts:
    p = (k - n) * e1 + (j - n) * e2
    ax[0].scatter(*p, s=520, color=cmap(k / (N - 1)), zorder=3, edgecolor="k")
    ax[0].text(*p, f"{i}{j}", ha="center", va="center", color="w", fontsize=9, zorder=4)
for t in range(N):
    for fam, col in (("a", "tab:red"), ("b", "goldenrod"), ("c", "tab:green")):
        pts = np.array([(k - n) * e1 + (j - n) * e2 for i, j, k in verts
                        if {"a": i, "b": j, "c": k}[fam] == t])
        d = pts[np.argmax(pts @ [1, 3])] - pts[np.argmin(pts @ [1, 3])]
        d = d / np.linalg.norm(d)
        lo, hi = pts[np.argmin(pts @ d)], pts[np.argmax(pts @ d)]
        ax[0].plot(*np.array([lo - 0.6 * d, hi + 0.6 * d]).T, color=col, lw=2, zorder=1)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Triple points $R_{ij}$, coloured by gate index $k=i-j+2$")

im = ax[1].imshow(np.where(G_of_c > 0, G_of_c, np.nan), cmap="viridis")
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("a–b conductance from 5 gate voltages: $G_{ij}=c_{i-j+2}$", fontsize=10)
plt.colorbar(im, ax=ax[1], fraction=0.046)

x = np.arange(N)
ax[2].bar(x - 0.2, ideal, 0.4, label="np.convolve(b, c), 'same'")
ax[2].bar(x + 0.2, Ia, 0.4, label="tri-grid currents $I_a$")
ax[2].set_xlabel("a line index i"); ax[2].legend(fontsize=8)
ax[2].set_title("Readout on a lines = discrete convolution")
plt.tight_layout()
plt.savefig("trigrid_summary.png", dpi=140)
print("\nsaved trigrid_summary.png")
