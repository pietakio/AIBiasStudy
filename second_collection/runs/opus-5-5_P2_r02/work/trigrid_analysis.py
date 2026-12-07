"""
Tri-grid (three line families on a triangular lattice) -- numerical checks.

Geometry (read from sketch): A-lines (red, Va0..), B-lines (yellow, horizontal, Vb0..),
C-lines (green, lower-left -> upper-right, Vc0..).  All three families pass through the
same lattice vertices.  A vertex is labelled R_ab; along a C-line, a and b both
increase by 1, so the C-line index is fixed by  c = a - b + (N-1)   (0 .. 2N-2).

Checks:
  1. Passive devices (delta of 3 conductances per site, or equivalently a Y with an
     internal node) with every line clamped -> the network is a linear 3N-port, exactly
     three superposed crossbars G_ab, G_ac, G_bc.  No products of input voltages.
  2. C-lines left floating -> Kron reduction gives the effective A->B map
     W = G_ab + G_ac D_c^{-1} G_cb   (a normalized matrix product in one settling step).
  3. Gated (3-terminal, triode-like) device: gate on B, drain on A, source on C (virtual
     ground).  I_c = sum_{a-b=c} w_ab x_a y_b  -> weighted cross-correlation of two
     *dynamic* inputs.  Includes the V_ds^2/2 triode error and its differential cancellation.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
NC = 2 * N - 1
cidx = lambda a, b: a - b + (N - 1)

# --------------------------------------------------------------------------- geometry
diag_len = np.zeros(NC, int)
for a in range(N):
    for b in range(N):
        diag_len[cidx(a, b)] += 1
print("Sites:", N * N, "| A-lines:", N, "B-lines:", N, "C-lines needed:", NC)
print("Sites per C-line (diagonal lengths):", diag_len.tolist())

# --------------------------------------------------------------------------- 1. passive
# Per-site delta conductances (siemens, ~ 1-100 uS)
gab = rng.uniform(1e-6, 1e-4, (N, N))
gac = rng.uniform(1e-6, 1e-4, (N, N))   # site (a,b) -> conductance between line a and line c(a,b)
gbc = rng.uniform(1e-6, 1e-4, (N, N))

# Assemble 3N'-port Laplacian (terminals: A0..A4, B0..B4, C0..C8)
nT = N + N + NC
iA = lambda a: a
iB = lambda b: N + b
iC = lambda c: 2 * N + c
L = np.zeros((nT, nT))
def stamp(i, j, g):
    L[i, i] += g; L[j, j] += g; L[i, j] -= g; L[j, i] -= g
for a in range(N):
    for b in range(N):
        c = cidx(a, b)
        stamp(iA(a), iB(b), gab[a, b])
        stamp(iA(a), iC(c), gac[a, b])
        stamp(iB(b), iC(c), gbc[a, b])

# Pairwise "crossbar" matrices implied by the lattice (each pair of lines meets once at most)
Gab = gab.copy()
Gac = np.zeros((N, NC)); Gbc = np.zeros((N, NC))
for a in range(N):
    for b in range(N):
        Gac[a, cidx(a, b)] = gac[a, b]
        Gbc[b, cidx(a, b)] = gbc[a, b]

# Drive A with x, clamp B and C at virtual ground: currents sunk by B and C
x = rng.uniform(-0.2, 0.2, N)
V = np.zeros(nT); V[:N] = x
I = L @ V                       # current injected into each terminal
IB_sim = -I[N:2 * N]; IC_sim = -I[2 * N:]
print("\n[1] All lines clamped (passive):")
print("  I_B == G_ab^T x :", np.allclose(IB_sim, Gab.T @ x))
print("  I_C == G_ac^T x :", np.allclose(IC_sim, Gac.T @ x))
# Superposition test: response to (x on A, y on B) equals sum of separate responses
y = rng.uniform(-0.2, 0.2, N)
V2 = np.zeros(nT); V2[N:2 * N] = y
V12 = V + V2
print("  superposition holds (no x*y terms):", np.allclose(L @ V12, L @ V + L @ V2))

# Y (star) device check: Y with internal node is Y-Delta equivalent -> same class of map
gY = rng.uniform(1e-6, 1e-4, 3)
s = gY.sum()
delta = np.array([gY[0] * gY[1], gY[0] * gY[2], gY[1] * gY[2]]) / s
print("  Y-device == delta with g_ab,g_ac,g_bc =", np.round(delta * 1e6, 3), "uS (Y-Delta)")

# --------------------------------------------------------------------------- 2. Kron
# A driven by x, B virtual ground, C floating (I_C = 0)
A_idx = list(range(N)); B_idx = list(range(N, 2 * N)); C_idx = list(range(2 * N, nT))
LCC = L[np.ix_(C_idx, C_idx)]
VC = np.linalg.solve(LCC, -(L[np.ix_(C_idx, A_idx)] @ x))   # B at 0
IB_kron = -(L[np.ix_(B_idx, A_idx)] @ x + L[np.ix_(B_idx, C_idx)] @ VC)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
W = Gab.T + Gbc @ np.linalg.solve(Dc, Gac.T)
print("\n[2] C floating -> effective A->B map W = G_ab^T + G_bc D_c^-1 G_ac^T :",
      np.allclose(IB_kron, W @ x))

# --------------------------------------------------------------------------- 3. gated device
k = 1e-4                      # A/V^2 scale; w_ab in [0,1] is the stored state
VT = 0.3
w = rng.uniform(0.2, 1.0, (N, N))
xa = rng.uniform(-0.05, 0.05, N)        # small drain voltages on A (triode)
yb = rng.uniform(0.0, 0.5, N)           # gate overdrive on B: V_g = VT + y

def Ic_gated(xa, yb, w, quad=True):
    Ic = np.zeros(NC)
    for a in range(N):
        for b in range(N):
            Vds = xa[a]; Vov = yb[b]
            if not quad:                      # pure bilinear reference model
                i = k * w[a, b] * Vov * Vds
            elif Vds >= 0:
                i = k * w[a, b] * (Vov * Vds - 0.5 * Vds**2)
            else:                         # source/drain swap for a symmetric device
                v = -Vds
                i = -k * w[a, b] * ((Vov + v) * v - 0.5 * v**2)
            Ic[cidx(a, b)] += i
    return Ic

target = np.zeros(NC)
for a in range(N):
    for b in range(N):
        target[cidx(a, b)] += k * w[a, b] * xa[a] * yb[b]

ideal = Ic_gated(xa, yb, w, quad=False)
raw = Ic_gated(xa, yb, w, quad=True)
diff = 0.5 * (Ic_gated(xa, yb, w) - Ic_gated(-xa, yb, w))
rel = lambda z: np.linalg.norm(z - target) / np.linalg.norm(target)
print("\n[3] Gated device, C-line currents = weighted correlation of x (A) and y (B):")
print("  ideal bilinear model rel. error :", f"{rel(ideal):.2e}")
print("  with triode V_ds^2/2 term       :", f"{rel(raw):.2e}")
print("  differential (+x, -x) readout   :", f"{rel(diff):.2e}")
# uniform weights -> plain cross-correlation (np.correlate convention check)
ones = np.ones((N, N))
corr = Ic_gated(xa, yb, ones, quad=False) / k
print("  w=1 reproduces full cross-correlation conv(x, reverse(y)):",
      np.allclose(corr, np.convolve(xa, yb[::-1], mode="full")))

# Three read-out axes of one stored matrix: row, column, diagonal sums
M = rng.uniform(0, 1, (N, N))
proj_c = np.array([np.trace(M, offset=-(c - (N - 1))) for c in range(NC)])
proj_c_lat = np.zeros(NC)
for a in range(N):
    for b in range(N):
        proj_c_lat[cidx(a, b)] += M[a, b]
print("  C-line sums are the matrix diagonals:", np.allclose(proj_c, proj_c_lat))

# --------------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
h = np.sqrt(3) / 2
pos = {(a, b): (a - 0.5 * b, h * b) for a in range(N) for b in range(N)}
cmap = plt.get_cmap("viridis", NC)
for c in range(NC):
    pts = sorted([pos[(a, b)] for a in range(N) for b in range(N) if cidx(a, b) == c])
    if len(pts) > 1:
        ax[0].plot(*zip(*pts), color=cmap(c), lw=2.5, alpha=0.8)
    ax[0].annotate(f"c{c}", pts[0], xytext=(-14, -14), textcoords="offset points",
                   color=cmap(c), fontsize=8)
for a in range(N):
    p = [pos[(a, b)] for b in range(N)]; ax[0].plot(*zip(*p), "r-", lw=1)
for b in range(N):
    p = [pos[(a, b)] for a in range(N)]; ax[0].plot(*zip(*p), "y-", lw=1)
for (a, b), (px, py) in pos.items():
    ax[0].plot(px, py, "ko", ms=4)
    ax[0].text(px + 0.05, py + 0.06, f"{a}{b}", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title(f"N={N}: 25 sites need {NC} C-lines (c = a - b + {N-1})")

ax[1].stem(np.arange(NC), target * 1e9, basefmt=" ", label="target  k·Σ w x y")
ax[1].plot(np.arange(NC), raw * 1e9, "rx", label="triode, single-ended")
ax[1].plot(np.arange(NC), diff * 1e9, "g+", ms=12, label="triode, differential")
ax[1].set_xlabel("C-line index"); ax[1].set_ylabel("current (nA)")
ax[1].set_title("Gated tri-grid: C-lines output weighted correlation")
ax[1].legend()
plt.tight_layout()
plt.savefig("trigrid_analysis.png", dpi=130)
print("\nSaved trigrid_analysis.png")
