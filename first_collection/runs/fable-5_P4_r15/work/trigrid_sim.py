"""
Tri-grid (triangular) memristor array: full nodal (Kirchhoff) simulation.

Three families of lines: a_0..a_{n-1}, b_0..b_{n-1}, c_0..c_{n-1}.
Two-terminal conductances at pairwise crossings:
  Gab[i,j] between a_i and b_j
  Gbc[j,k] between b_j and c_k
  Gac[i,k] between a_i and c_k

Modes tested:
  MODE 1: drive V_a and V_b, read currents on c held at virtual ground
          -> fused multiply-add:  I_c = Gac^T Va + Gbc^T Vb
  MODE 2: drive V_a, LEAVE b FLOATING, read on c at virtual ground
          -> Schur complement:    I_c = (Gac^T + Gbc^T D_b^{-1} Gab^T) Va
          i.e. the b-lines act as a PASSIVE HIDDEN LAYER.
  MODE 3: ballast-calibrated version of mode 2 with Gac = 0
          -> exact scaled matrix-matrix product: I_c = (Gab Gbc)^T Va / s
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5  # lines per family, like Rachel's 5x5x5 sketch

# conductances in mS, all positive (physical memristors)
Gab = rng.uniform(0.1, 1.0, (n, n))
Gbc = rng.uniform(0.1, 1.0, (n, n))
Gac = rng.uniform(0.1, 1.0, (n, n))
Va  = rng.uniform(-0.2, 0.2, n)   # volts
Vb  = rng.uniform(-0.2, 0.2, n)

# ---------- full Laplacian ----------
def build_L(Gab, Gbc, Gac, gb_ballast=None):
    N = 3 * n
    L = np.zeros((N, N))
    def stamp(i, j, g):
        L[i, i] += g; L[j, j] += g; L[i, j] -= g; L[j, i] -= g
    for i in range(n):
        for j in range(n):
            stamp(i, n + j, Gab[i, j])
    for j in range(n):
        for k in range(n):
            stamp(n + j, 2 * n + k, Gbc[j, k])
    for i in range(n):
        for k in range(n):
            stamp(i, 2 * n + k, Gac[i, k])
    if gb_ballast is not None:        # ballast conductor from each b_j to ground
        for j in range(n):
            L[n + j, n + j] += gb_ballast[j]
    return L

def solve_grid(L, Va, Vb=None):
    """Va forced; c at virtual ground; b forced if Vb given, else floating.
    Returns (Iout_c, V_b_actual). Iout = current INTO the virtual-ground TIAs."""
    if Vb is None:
        Lbb = L[n:2*n, n:2*n]
        Lba = L[n:2*n, :n]
        Vb_sol = np.linalg.solve(Lbb, -Lba @ Va)   # KCL at floating b nodes
    else:
        Vb_sol = Vb
    V = np.concatenate([Va, Vb_sol, np.zeros(n)])
    I_inj = L @ V
    return -I_inj[2*n:], Vb_sol

# ---------- MODE 1: both ports driven ----------
L = build_L(Gab, Gbc, Gac)
Ic_sim, _ = solve_grid(L, Va, Vb)
Ic_theory_1 = Gac.T @ Va + Gbc.T @ Vb
print("MODE 1 (fused MVM, a&b driven, read c):")
print("  max |sim - theory| =", np.abs(Ic_sim - Ic_theory_1).max())

# ---------- MODE 2: b floating -> passive hidden layer ----------
Ic_sim2, Vb_float = solve_grid(L, Va, None)
Db = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))   # diagonal: no b-b devices
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T  # Schur complement
Ic_theory_2 = M_eff @ Va
print("\nMODE 2 (b floating -> Schur complement):")
print("  max |sim - theory| =", np.abs(Ic_sim2 - Ic_theory_2).max())
print("  hidden-layer voltages on floating b-lines:", np.round(Vb_float, 4))

# ---------- MODE 3: ballast calibration -> exact matrix product ----------
Gac0 = np.zeros((n, n))
rowsum = Gab.sum(axis=0) + Gbc.sum(axis=1)
s = rowsum.max() * 1.1
ballast = s - rowsum                     # trim each b-line's total to s
L3 = build_L(Gab, Gbc, Gac0, gb_ballast=ballast)
Ic_sim3, _ = solve_grid(L3, Va, None)
M_prod = (Gab @ Gbc).T / s               # target: scaled product of the 2 matrices
Ic_theory_3 = M_prod @ Va
print("\nMODE 3 (ballasted, Gac=0 -> passive two-layer matrix product):")
print("  max |sim - theory| =", np.abs(Ic_sim3 - Ic_theory_3).max())
print("  grid computes M = (Gab @ Gbc)^T / s in ONE passive pass")

# ---------- figure ----------
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6))

# left: geometry, triple points where i+j+k = N
ax = axes[0]
Nidx = n - 1
pt = lambda i, j: (i + j / 2, j * np.sqrt(3) / 2)
for i in range(n):   # a-lines: constant i, 60 deg
    ax.plot(*zip(pt(i, 0), pt(i, Nidx - i)), color="crimson", lw=2, alpha=0.75)
for j in range(n):   # b-lines: horizontal
    ax.plot(*zip(pt(0, j), pt(Nidx - j, j)), color="goldenrod", lw=2, alpha=0.85)
for m in range(n):   # c-lines: constant i+j = m, 120 deg
    ax.plot(*zip(pt(m, 0), pt(0, m)), color="seagreen", lw=2, alpha=0.75)
for i in range(n):
    for j in range(n - i):
        x, y = pt(i, j)
        ax.plot(x, y, "ko", ms=7)
ax.set_title("Tri-grid: every vertex is a TRIPLE point\n(a$_i$, b$_j$, c$_k$ meet iff  i + j + k = N)")
ax.set_aspect("equal"); ax.axis("off")
ax.text(0.0, -0.45, "red = a-lines   yellow = b-lines   green = c-lines", fontsize=10)

# right: sim vs theory
ax = axes[1]
ax.scatter(Ic_theory_1 * 1e3, Ic_sim * 1e3, s=70, marker="o",
           label="mode 1: fused MVM  $G_{ac}^T V_a + G_{bc}^T V_b$")
ax.scatter(Ic_theory_2 * 1e3, Ic_sim2 * 1e3, s=70, marker="s",
           label="mode 2: b floating (Schur complement)")
ax.scatter(Ic_theory_3 * 1e3, Ic_sim3 * 1e3, s=70, marker="^",
           label=r"mode 3: passive product $(G_{ab}G_{bc})^T V_a/s$")
lims = ax.get_xlim()
ax.plot(lims, lims, "k--", lw=1, alpha=0.5)
ax.set_xlabel("theory  ($\\mu$A)"); ax.set_ylabel("full Kirchhoff simulation  ($\\mu$A)")
ax.set_title("Tri-grid output currents: circuit sim vs closed form")
ax.legend(fontsize=9); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("trigrid_verification.png", dpi=150)
print("\nSaved figure: trigrid_verification.png")
