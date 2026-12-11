"""Tri-grid (three wire families on a triangular lattice) -- sanity checks.
Indexing follows Richard's drawing: node R_ij sits on a_i and b_j; the c-line
through it is k = i - j + h, with h = (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

def nodes(N):
    h = (N - 1) // 2
    return [(i, j, i - j + h) for i in range(N) for j in range(N) if 0 <= i - j + h < N]

# ---------- 1. geometry ----------
N = 5
nd = nodes(N)
print(f"N={N}: a-b crossings = {N*N}, triple points = {len(nd)}, "
      f"corners with no c-line = {N*N-len(nd)}")
print(f"free indices per triple point: 2 (k is fixed by i-j); "
      f"a full 3-tensor would need {N**3} sites")

# ---------- 2. linear two-terminal devices (a delta at each triple point) ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nd:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

def laplacian(Gab, Gbc, Gac):
    n = Gab.shape[0]
    L = np.zeros((3*n, 3*n))
    A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
    L[A, B] = -Gab; L[B, A] = -Gab.T
    L[B, C] = -Gbc; L[C, B] = -Gbc.T
    L[A, C] = -Gac; L[C, A] = -Gac.T
    L -= np.diag(L.sum(1))
    return L, A, B, C

L, A, B, C = laplacian(Gab, Gbc, Gac)

def solve(Va, floating, L=L):
    """Drive a-lines at Va, ground every non-floating b/c line, let floating lines settle."""
    n3 = L.shape[0]
    V = np.zeros(n3); V[A] = Va
    f = np.zeros(n3, bool); f[floating] = True
    V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, ~f)] @ V[~f])
    return V, L @ V          # node voltages, currents injected at each line

Va = rng.normal(size=N)

# (a) everything grounded: two ordinary MVMs at once
V, I = solve(Va, [])
print("\n(a) b,c grounded: I_b = Gab^T Va ?", np.allclose(-I[B], Gab.T @ Va),
      "| I_c = Gac^T Va ?", np.allclose(-I[C], Gac.T @ Va))

# (b) float b: skip connection + normalised two-layer product, in one settling step
V, I = solve(Va, np.arange(N, 2*N))
D = np.diag(Gab.sum(0) + Gbc.sum(1))
M = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("(b) b floating: I_c = (Gac^T + Gbc^T D^-1 Gab^T) Va ?", np.allclose(-I[C], M @ Va))

# (c) float b AND c: a genuine (non-diagonal) inverse appears
V, I = solve(Va, np.arange(N, 3*N))
Lff = L[N:, N:]
print("(c) b,c floating: [Vb;Vc] = -Lff^-1 Lfa Va ?", np.allclose(V[N:], -np.linalg.solve(Lff, L[N:, :N] @ Va)),
      "| cond(Lff) = %.1f" % np.linalg.cond(Lff))

# (d) but it is all still linear in the signals
Va2 = rng.normal(size=N)
lin = all(np.allclose(solve(Va + Va2, fl)[1], solve(Va, fl)[1] + solve(Va2, fl)[1])
          for fl in ([], np.arange(N, 2*N), np.arange(N, 3*N)))
print("(d) superposition holds in all three modes (i.e. still a matrix):", lin)

# ---------- 3. multiplicative three-terminal node: I_c[k] += w_ij * a_i * b_j ----------
def trigrid_bilinear(a, b, W=None):
    n = len(a); h = (n - 1) // 2; c = np.zeros(n)
    for i, j, k in nodes(n):
        c[k] += (1.0 if W is None else W[i, j]) * a[i] * b[j]
    return c

a = rng.normal(size=N); b = rng.normal(size=N); h = (N - 1) // 2
c = trigrid_bilinear(a, b)
ref = np.correlate(a, b, "full")[h:h + N]          # lags -h..+h
print("\nmultiplicative nodes: c == cross-correlation(a,b) at lags -h..h ?", np.allclose(c, ref))
c2 = trigrid_bilinear(a + Va2, b)
print("bilinear, not linear-in-everything: c(2a,2b) == 4 c(a,b) ?",
      np.allclose(trigrid_bilinear(2*a, 2*b), 4*c))

# with stored weights: the c-lines resolve the bilinear form a^T W b by diagonal
W = rng.uniform(0, 1, (N, N))
mask = np.array([[0 <= i - j + h < N for j in range(N)] for i in range(N)])
print("sum_k c_k == a^T (W.mask) b ?", np.isclose(trigrid_bilinear(a, b, W).sum(), a @ (W * mask) @ b))

# ---------- 4. demos at a larger size ----------
Nbig = 65; hb = (Nbig - 1) // 2
x = np.arange(Nbig)
sig = (np.abs(x - 22) < 6).astype(float) + 0.6 * (np.abs(x - 44) < 3)
kern = np.zeros(Nbig); kern[hb-3:hb+4] = np.exp(-0.5 * (np.arange(-3, 4) / 1.5) ** 2); kern /= kern.sum()
conv_tri = trigrid_bilinear(sig, kern)              # kernel applied as *voltages* on b
conv_ref = np.correlate(sig, kern, "same")
print("\nN=65 programmable-kernel filtering matches numpy:", np.allclose(conv_tri, conv_ref))

true_shift = 9
s = rng.normal(size=Nbig)
left = s + 0.5 * rng.normal(size=Nbig)
right = np.roll(s, -true_shift) + 0.5 * rng.normal(size=Nbig)
disp = trigrid_bilinear(left, right)
print("shift detection: true lag =", true_shift, "| argmax of c-lines -> lag", np.argmax(disp) - hb)

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
e1, e2 = np.array([1, 0]), np.array([-0.5, np.sqrt(3)/2])
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
for i in range(N):
    for j in range(N):
        p = i*e1 + j*e2; k = i - j + h
        inside = 0 <= k < N
        ax[0].scatter(*p, s=420, color=cols[k] if inside else "white", edgecolor="k", zorder=3)
        ax[0].text(*p, f"{i}{j}", ha="center", va="center", fontsize=8,
                   color="white" if inside else "k", zorder=4)
for k in range(N):
    pts = np.array([i*e1 + j*e2 for i, j, kk in nd if kk == k])
    ax[0].plot(pts[:, 0], pts[:, 1], color=cols[k], lw=5, alpha=0.5, zorder=1, label=f"c{k}: i-j={k-h:+d}")
ax[0].set_title("Your lattice: node R_ij lies on c-line k = i-j+2\n(white = a-b crossings with no c-line)")
ax[0].legend(fontsize=8, loc="upper right"); ax[0].set_aspect("equal"); ax[0].axis("off")

ax[1].plot(x, sig, "k-", lw=1, label="signal on a-lines")
ax[1].plot(x, kern / kern.max() * 0.5, "g-", lw=1, label="kernel on b-lines (scaled)")
ax[1].plot(x, conv_tri, "r-", lw=2.5, label="currents on c-lines")
ax[1].plot(x, conv_ref, "w--", lw=1, label="numpy reference")
ax[1].set_facecolor("#ddd"); ax[1].legend(fontsize=8)
ax[1].set_title("Multiplicative nodes: filtering with a kernel\nsupplied as voltages (no weight copies)")
ax[1].set_xlabel("line index")

ax[2].bar(np.arange(Nbig) - hb, disp, color="tab:purple")
ax[2].axvline(true_shift, color="k", ls="--", lw=1, label=f"true shift = {true_shift}")
ax[2].set_title("Shift / disparity detection:\nnoisy copy on b, read which c-line lights up")
ax[2].set_xlabel("lag  (c-line index - h)"); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
