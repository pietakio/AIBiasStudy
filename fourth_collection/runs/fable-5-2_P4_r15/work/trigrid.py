"""Tri-grid (three wire families a,b,c on a triangular lattice) -- numerical checks.
Indexing taken from Richard's drawing: node R_ij = a_i ∩ b_j, and it lies on c_k with k = i - j + (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
off = (N - 1) // 2
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"N={N}: a-b crossings={N*N}, triple points (hexagon)={len(nodes)}")

# ---------- A. passive LINEAR Y-nodes: what does layer c read? ----------
g = {n: rng.uniform(0.2, 1.0, 3) for n in nodes}          # (g_a, g_b, g_c) per node
def Ic_linear(Va, Vb):
    I = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        phi = (ga * Va[i] + gb * Vb[j]) / (ga + gb + gc)   # c held at virtual ground
        I[k] += gc * phi
    return I
Ma = np.zeros((N, N)); Mb = np.zeros((N, N))
for (i, j, k) in nodes:
    ga, gb, gc = g[(i, j, k)]; S = ga + gb + gc
    Ma[k, i] += gc * ga / S; Mb[k, j] += gc * gb / S
Va, Vb = rng.normal(size=N), rng.normal(size=N)
print("A. linear nodes: max |I_c - (Ma Va + Mb Vb)| =", np.abs(Ic_linear(Va, Vb) - (Ma @ Va + Mb @ Vb)).max())
print("   cross term I(Va,Vb)-I(Va,0)-I(0,Vb) =", np.abs(Ic_linear(Va, Vb) - Ic_linear(Va, 0*Vb) - Ic_linear(0*Va, Vb)).max())

# ---------- B. ideal multiplying node (gated device): I_c,k = sum_{i-j=k} w_ij a_i b_j ----------
def tri_c(a, b, w=None, Nc=None, wrap=False):
    n = len(a); Nc = Nc or (n if wrap else 2 * n - 1); out = np.zeros(Nc)
    for i in range(n):
        for j in range(n):
            k = (i - j) % n if wrap else i - j + n - 1
            out[k] += (1 if w is None else w[i, j]) * a[i] * b[j]
    return out
p, q = rng.integers(-3, 4, N).astype(float), rng.integers(-3, 4, N).astype(float)
# full set of 2N-1 c-lines: correlation == polynomial product with one input reversed
print("B. p =", p, " q =", q)
print("   tri-grid c-lines     :", tri_c(p, q[::-1]))
print("   np.polymul(p, q)     :", np.polymul(p, q))

# wrapped (toroidal) version, Z_n Cayley table: holographic bind / unbind on ONE array
n = 257
def read_a(b, c):   # drive b,c ; read a_i = sum_j b_j c_{i-j}
    return np.array([sum(b[j] * c[(i - j) % n] for j in range(n)) for i in range(n)])
x, y, z = (rng.normal(0, 1 / np.sqrt(n), n) for _ in range(3))
trace = read_a(x, y)                      # bind: circular convolution
print("   bind == FFT circular conv:", np.allclose(trace, np.fft.ifft(np.fft.fft(x) * np.fft.fft(y)).real))
y_hat = tri_c(trace, x, wrap=True)        # unbind: drive a,b ; read c
cos = lambda u, v: u @ v / np.linalg.norm(u) / np.linalg.norm(v)
print(f"   unbind: cos(y_hat,y)={cos(y_hat,y):.3f}   cos(y_hat,unrelated z)={cos(y_hat,z):.3f}")

# ---------- C. realistic-ish: two-terminal ASYMMETRIC nonlinear branches, two-tone drive ----------
alpha = {n_: rng.uniform(1.0, 3.0, 3) for n_ in nodes}    # curvature of each branch I = g (e^{αu}-1)/α
def branch(gx, ax, u):  return gx * np.expm1(ax * u) / ax
def dbranch(gx, ax, u): return gx * np.exp(ax * u)
def node_Ic(n_, va, vb):
    """current delivered to the grounded c wire by one node, for (arrays of) va, vb"""
    G, A = g[n_], alpha[n_]
    phi = np.zeros_like(va + vb)
    for _ in range(60):
        F = branch(G[0], A[0], va - phi) + branch(G[1], A[1], vb - phi) + branch(G[2], A[2], -phi)
        dF = -(dbranch(G[0], A[0], va - phi) + dbranch(G[1], A[1], vb - phi) + dbranch(G[2], A[2], -phi))
        phi = phi - F / dF
    return -branch(G[2], A[2], -phi)
M, f1, f2 = 512, 13, 31
t = np.arange(M) / M
amp = 0.04
a_in, b_in = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ic_t = np.zeros((N, M))
for n_ in nodes:
    i, j, k = n_
    Ic_t[k] += node_Ic(n_, amp * a_in[i] * np.cos(2*np.pi*f1*t), amp * b_in[j] * np.cos(2*np.pi*f2*t))
spec = np.fft.rfft(Ic_t, axis=1) / (M / 2)
meas = spec[:, f1 + f2].real
# prediction: mixed second derivative kappa_ij of each node's static response -> weighted correlation
h = 1e-3
pred = np.zeros(N); kap = {}
for n_ in nodes:
    i, j, k = n_
    f = lambda u, v: float(node_Ic(n_, np.array(u), np.array(v)))
    kap[n_] = (f(h, h) - f(h, -h) - f(-h, h) + f(-h, -h)) / (4 * h * h)
    pred[k] += 0.5 * kap[n_] * amp**2 * a_in[i] * b_in[j]
print("C. sum-frequency current on each c-line (lock-in at f1+f2):")
print("   measured :", np.array2string(meas, precision=6))
print("   predicted:", np.array2string(pred, precision=6), "  (= 1/2 Σ_{i-j=k} κ_ij a_i b_j)")
print("   rel err  :", np.abs(meas - pred).max() / np.abs(pred).max())
print("   linear feed-through at f1 is", np.abs(spec[:, f1]).max() / np.abs(meas).max(), "x larger (rejected by frequency)")

# ---------- D. three-phase drive: one Y-node of positive conductances = one complex weight ----------
w3 = np.exp(2j * np.pi / 3)
ga, gb, gc = 0.9, 0.3, 0.5
phi = (ga + gb * w3 + gc * w3**2) / (ga + gb + gc)
print(f"D. 3-phase star point phasor = {phi:.4f}; shifting all g by +1 (rescaled) -> {((ga+1)+(gb+1)*w3+(gc+1)*w3**2)/(ga+gb+gc):.4f}")

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
e = {"a": np.array([0.5, -np.sqrt(3)/2]), "c": np.array([0.5, np.sqrt(3)/2])}
pos = lambda i, j: np.array([i - 0.5 * j, np.sqrt(3) / 2 * j])   # a_i ∩ b_j as in the drawing
for i in range(N):
    P = np.array([pos(i, -1.2), pos(i, N + 0.2)]); ax[0].plot(*P.T, color="#e8506a", lw=2); ax[0].text(*pos(i, N + 0.45), f"a{i}", color="#e8506a", ha="center")
for j in range(N):
    P = np.array([pos(-0.5, j), pos(N + 0.6, j)]); ax[0].plot(*P.T, color="#d4b100", lw=2); ax[0].text(*pos(N + 0.9, j), f"b{j}", color="#a08600", va="center")
for k in range(N):
    d = k - off; pts = [pos(i, i - d) for i in (-1.3, N + 0.3)]
    P = np.array(pts); ax[0].plot(*P.T, color="#3aa655", lw=2); ax[0].text(*pos(-1.6, -1.6 - d), f"c{k}", color="#3aa655", ha="center")
for i in range(N):
    for j in range(N):
        tri = 0 <= i - j + off < N
        ax[0].plot(*pos(i, j), "o", ms=11, color="k" if tri else "w", mec="k")
        ax[0].text(*(pos(i, j) + [0.13, 0.12]), f"{i}{j}", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: node (i,j) sits on c$_k$, k = i − j + 2\n● 19 triple points   ○ 6 corner a–b crossings (need wrap/extra c-lines)")
fr = np.arange(spec.shape[1])
ax[1].semilogy(fr[:80], np.abs(spec[2, :80]) + 1e-18, color="#3aa655")
for f_, lab in [(f1, "f₁"), (f2, "f₂"), (f2 - f1, "f₂−f₁"), (f1 + f2, "f₁+f₂"), (2*f1, "2f₁"), (2*f2, "2f₂")]:
    ax[1].annotate(lab, (f_, np.abs(spec[2, f_])), textcoords="offset points", xytext=(0, 6), ha="center")
ax[1].set_ylim(1e-9, 1); ax[1].set_xlabel("frequency bin"); ax[1].set_ylabel("|I| on wire c₂")
ax[1].set_title("Two-tone drive (a at f₁, b at f₂), passive asymmetric nodes:\nthe product appears on layer c at f₁±f₂")
ax[2].plot(pred * 1e6, meas * 1e6, "o", ms=10, color="#7b4fd6"); lim = np.abs(pred).max() * 1.2e6
ax[2].plot([-lim, lim], [-lim, lim], "k--", lw=1)
for k in range(N): ax[2].annotate(f"c{k}", (pred[k]*1e6, meas[k]*1e6), textcoords="offset points", xytext=(8, -4))
ax[2].set_xlabel("predicted  ½ Σ$_{i-j=k}$ κ$_{ij}$ a$_i$ b$_j$   (×10⁻⁶)"); ax[2].set_ylabel("simulated lock-in current at f₁+f₂   (×10⁻⁶)")
ax[2].set_title("Each c-line reads a weighted correlation of a and b")
plt.tight_layout(); plt.savefig("trigrid_checks.png", dpi=130)
print("saved trigrid_checks.png")
