"""
Tri-grid (triangular 3-family crossbar) analog computing — verification sims.

Geometry: three wire families a_i, b_j, c_k. Lines concur at a node iff
k = i + j   (linear conv, M = 2N-1 c-lines)   or
k = (i + j) mod N   (circular conv, N c-lines, torus routing).

Modes tested:
  1. Linear passive mode: drive a and c, read b at virtual ground.
     Prediction: I_b = G_ab^T Va  +  (circular correlation of stored kernel with Vc)
     => one-shot  "MVM + convolution"  superposition.
  2. Bilinear mode (3-terminal multiplicative devices), read c-lines:
     I_c[k] = sum_{i+j=k} g_ij * x_i * z_j
     With g = 1 this is EXACT polynomial multiplication / convolution of two
     LIVE input vectors (impossible on a 2-layer crossbar without reprogramming).
  3. HRR / vector-symbolic binding demo: circular convolution as the binding
     operator, with analog device noise, cleanup memory retrieval.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ----------------------------------------------------------------------
# MODE 1: passive linear tri-grid, KCL at virtual-ground b-lines
# ----------------------------------------------------------------------
print("=" * 70)
print("MODE 1: linear  —  I_b = A^T Va  +  (h * Vc)   in one shot")
print("=" * 70)
N = 5
G_ab = rng.uniform(0.1, 1.0, (N, N))      # arbitrary programmed matrix (mS)
h    = rng.uniform(0.1, 1.0, N)           # conv kernel, stored along a-index
G_cb = np.tile(h[:, None], (1, N))        # G_cb[i,j] = h[i]  (constant along b)
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, N)

# Physical KCL sum: every element sits between an ideal source and virtual gnd,
# so current into TIA on b_j is the sum over the N nodes lying on line b_j.
I_b = np.zeros(N)
for j in range(N):
    for i in range(N):
        k = (i + j) % N                   # circular (torus) routing
        I_b[j] += G_ab[i, j] * Va[i] + G_cb[i, j] * Vc[k]

mvm = G_ab.T @ Va
corr = np.fft.ifft(np.conj(np.fft.fft(h)) * np.fft.fft(Vc)).real  # circ. correlation
pred = mvm + corr
print("I_b (circuit KCL):      ", np.round(I_b, 6))
print("A^T Va + (h star Vc):   ", np.round(pred, 6))
print("max |error|:            ", np.max(np.abs(I_b - pred)))

# ----------------------------------------------------------------------
# MODE 2: bilinear — two LIVE inputs, read the c-lines
# ----------------------------------------------------------------------
print()
print("=" * 70)
print("MODE 2: bilinear — I_c[k] = sum_{i+j=k} x_i z_j  (poly multiplication)")
print("=" * 70)
x = rng.uniform(-1, 1, N)
z = rng.uniform(-1, 1, N)
M = 2 * N - 1                             # full diagonal count -> linear conv
I_c = np.zeros(M)
for i in range(N):
    for j in range(N):
        I_c[i + j] += x[i] * z[j]         # 3-terminal multiplicative node
ref = np.convolve(x, z)
print("I_c (tri-grid):  ", np.round(I_c, 6))
print("np.convolve:     ", np.round(ref, 6))
print("max |error|:     ", np.max(np.abs(I_c - ref)))
print("-> polynomial product of two live analog vectors, single shot,")
print("   N^2 =", N * N, "multiplies in parallel, zero stored weights.")

# ----------------------------------------------------------------------
# MODE 3: HRR binding (vector-symbolic architecture) with analog noise
# ----------------------------------------------------------------------
print()
print("=" * 70)
print("MODE 3: holographic binding on a noisy analog tri-grid (D = 512)")
print("=" * 70)
D = 512
def rand_vec():
    return rng.normal(0, 1 / np.sqrt(D), D)

def circ_conv_hw(a, b, noise=0.0):
    """Circular conv as the torus tri-grid computes it: D^2 analog multiplies,
    each with multiplicative device error 'noise' (fractional, 1 sigma)."""
    out = np.zeros(D)
    prod = np.outer(a, b)
    if noise > 0:
        prod = prod * (1 + rng.normal(0, noise, prod.shape))
    for i in range(D):
        out += np.roll(prod[i], i)        # row i lands on c-lines k = i+j mod D
    return out

def circ_corr(a, b):
    return np.fft.ifft(np.conj(np.fft.fft(a)) * np.fft.fft(b)).real

def cos(u, v):
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))

# codebook of 1000 random symbols
book = np.array([rand_vec() for _ in range(1000)])
roleA, roleB = rand_vec(), rand_vec()
fillA, fillB = book[123], book[777]

NOISE = 0.05   # 5% per-device multiplicative error — pessimistic analog
trace = circ_conv_hw(roleA, fillA, NOISE) + circ_conv_hw(roleB, fillB, NOISE)

for name, role, true_idx in [("A", roleA, 123), ("B", roleB, 777)]:
    probe = circ_corr(role, trace)        # unbind (also a tri-grid pass)
    sims = book @ probe
    got = int(np.argmax(sims))
    print(f"unbind role {name}: raw cosine to true filler = "
          f"{cos(probe, book[true_idx]):.3f}, cleanup retrieves item {got} "
          f"({'CORRECT' if got == true_idx else 'WRONG'}), "
          f"runner-up margin = {np.sort(sims)[-1]/np.sort(sims)[-2]:.1f}x")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig = plt.figure(figsize=(13, 10))

# (a) tri-grid geometry, colored like Rachel's highlighters
ax = fig.add_subplot(2, 2, 1)
n = 5
s3 = np.sqrt(3) / 2
for i in range(n):   # a-lines (pink): constant i
    p0 = np.array([i, 0]); p1 = np.array([i + (n - 1) / 2, (n - 1) * s3])
    ax.plot(*zip(p0, p1), color="#ff6b8a", lw=3, alpha=0.75)
for j in range(n):   # b-lines (gold): constant j
    p0 = np.array([j / 2, j * s3]); p1 = np.array([(n - 1) + j / 2, j * s3])
    ax.plot(*zip(p0, p1), color="#e6b800", lw=3, alpha=0.8)
for k in range(2 * n - 1):  # c-lines (green): constant i+j
    i0, i1 = max(0, k - (n - 1)), min(n - 1, k)
    p0 = np.array([i0 + (k - i0) / 2, (k - i0) * s3])
    p1 = np.array([i1 + (k - i1) / 2, (k - i1) * s3])
    ax.plot(*zip(p0, p1), color="#53c653", lw=3, alpha=0.8)
for i in range(n):
    for j in range(n):
        ax.plot(i + j / 2, j * s3, "ko", ms=7)
ax.set_title("tri-grid: a$_i$ (pink), b$_j$ (gold), c$_k$ (green)\n"
             "node exists  $\\Leftrightarrow$  $i+j=k$  (= convolution tensor)")
ax.set_aspect("equal"); ax.axis("off")

# (b) mode 1 decomposition
ax = fig.add_subplot(2, 2, 2)
w = 0.27; idx = np.arange(N)
ax.bar(idx - w, mvm, w, label="$A^\\top V_a$ (matrix part)", color="#ff6b8a")
ax.bar(idx, corr, w, label="$h \\star V_c$ (conv part)", color="#53c653")
ax.bar(idx + w, I_b, w, label="$I_b$ measured (KCL)", color="#444444")
ax.plot(idx + w, pred, "w_", ms=14, mew=2, label="$A^\\top V_a + h\\star V_c$")
ax.set_title("Mode 1: one shot = MVM + convolution superposed")
ax.set_xlabel("b-line $j$"); ax.legend(fontsize=8)

# (c) mode 2 polynomial multiplication
ax = fig.add_subplot(2, 2, 3)
ax.stem(np.arange(M) - 0.08, I_c, linefmt="#53c653", markerfmt="o",
        basefmt=" ", label="$I_c$ tri-grid (live $x$, live $z$)")
ax.stem(np.arange(M) + 0.08, ref, linefmt="#999999", markerfmt="x",
        basefmt=" ", label="np.convolve(x, z)")
ax.set_title("Mode 2: $I_c[k]=\\sum_{i+j=k} x_i z_j$ — polynomial product\n"
             "of two LIVE vectors (no programmed weights)")
ax.set_xlabel("c-line $k$"); ax.legend(fontsize=8)

# (d) HRR retrieval
ax = fig.add_subplot(2, 2, 4)
probeA = circ_corr(roleA, trace)
simsA = book @ probeA / (np.linalg.norm(book, axis=1) * np.linalg.norm(probeA))
ax.plot(simsA, ".", color="#aaaaaa", ms=3)
ax.plot(123, simsA[123], "o", color="#53c653", ms=10,
        label=f"true filler (cos = {simsA[123]:.2f})")
ax.axhline(0, color="k", lw=0.5)
ax.set_title("Mode 3: holographic unbind, 5% device noise\n"
             "cosine vs. 1000-item codebook")
ax.set_xlabel("codebook item"); ax.set_ylabel("cosine"); ax.legend(fontsize=8)

fig.suptitle("Rachel's tri-grid: a planar circuit whose geometry IS the "
             "convolution tensor $T_{ijk}=\\delta_{i+j,k}$", fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig("/home/rachel/AIWork/work/tri_grid_results.png", dpi=130)
print("\nfigure saved: tri_grid_results.png")
