import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Rachel's labeling: site R_ij sits on a-line i and b-line j; c-line index k = i - j + 2
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("number of triple-junction sites:", len(sites))   # hexagon -> 19

# ---------- 1. passive "delta" junction: one memristor between each pair of lines at each site
Gab, Gbc, Gac = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)

def c_currents(Va, Vb):
    # c-lines held at virtual ground by TIAs -> Kirchhoff sum
    return Gac.T @ Va + Gbc.T @ Vb
Va, Vb = rng.normal(size=N), rng.normal(size=N)
lhs = c_currents(Va, Vb)
rhs = c_currents(Va, 0 * Vb) + c_currents(0 * Va, Vb)
print("superposition holds (no Va*Vb term):", np.allclose(lhs, rhs))

# ---------- 2. float the c-lines: Kron reduction (Schur complement)
# drive a, hold b at virtual ground, c floats -> each c-line settles to a weighted average
D = Gac.sum(0) + Gbc.sum(0)
Vc = (Gac.T @ Va) / D
Ib_direct = Gab.T @ Va + Gbc @ Vc
M = Gab + Gac @ np.diag(1 / D) @ Gbc.T          # effective a->b matrix
print("floating-c effective matrix check:", np.allclose(Ib_direct, M.T @ Va))

# ---------- 3. multiplier junction (memtransistor: gate=a, drain=b, source=c)
# triode region: I = w_ij * (Va_i - Vth) * Vb_j ; set Vth=0, w=1
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in sites:
    Ic[k] += x[i] * y[j]
full = np.correlate(x, y, mode="full")   # lags -4..4 ; lag L = i - j
print("tri-grid c-currents :", np.round(Ic, 4))
print("numpy correlate lags -2..2:", np.round(full[2:7], 4))
print("match:", np.allclose(Ic, full[2:7]))

# ---------- figure: the lattice with c-line diagonals coloured
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
pos = lambda i, j: (i - 0.5 * j, j * np.sqrt(3) / 2)
cols = plt.cm.viridis(np.linspace(0, 0.9, N))
for i, j, k in sites:
    px, py = pos(i, j)
    ax[0].scatter(px, py, s=260, color=cols[k], zorder=3)
    ax[0].text(px, py, f"{i}{j}", ha="center", va="center", fontsize=8, color="w", zorder=4)
for k in range(N):
    pts = np.array([pos(i, j) for i, j, kk in sites if kk == k])
    ax[0].plot(pts[:, 0], pts[:, 1], color=cols[k], lw=3, label=f"c{k}: lag {k-2}")
ax[0].set_aspect("equal"); ax[0].axis("off"); ax[0].legend(fontsize=8, loc="upper right")
ax[0].set_title("19-site hex tri-grid: each c-line = one diagonal i−j")
ax[1].stem(range(-4, 5), full, linefmt="C7-", markerfmt="C7o", basefmt=" ", label="full correlation")
ax[1].plot(range(-2, 3), Ic, "C3s", ms=10, mfc="none", mew=2, label="tri-grid c-currents")
ax[1].set_xlabel("lag"); ax[1].legend(); ax[1].set_title("Multiplier junctions → windowed cross-correlation")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
