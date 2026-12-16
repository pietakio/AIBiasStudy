import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5
# Triple points from the sketch: R_ij on a_i & b_j; c-line index k = i - j + 2 (c0 = R02,R13,R24 ...)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes))   # 19 = centered hexagonal number

# ---------- 1) Passive version: a Y of 3 memristors at each triple point ----------
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}          # (g_a, g_b, g_c)
def passive_Ic(Va, Vb):                                    # c-lines held at virtual ground
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        V0 = (ga*Va[i] + gb*Vb[j]) / (ga + gb + gc)        # centre node of the Y
        Ic[k] += gc * V0
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
lin = passive_Ic(x, y) - passive_Ic(x, 0*y) - passive_Ic(0*x, y)
print("passive superposition residual:", np.abs(lin).max())   # ~0 -> purely linear: I_c = A x + B y

# Y-Delta check: star (ga,gb,gc) == triangle g_ab = ga*gb/S etc. -> same as 3 pairwise crossbars
A = np.zeros((N, N)); B = np.zeros((N, N))
for (i, j, k) in nodes:
    ga, gb, gc = g[(i, j, k)]; S = ga + gb + gc
    A[k, i] += ga*gc/S; B[k, j] += gb*gc/S
print("delta-equivalent residual:", np.abs(passive_Ic(x, y) - (A@x + B@y)).max())

# ---------- 2) Active version: 3-terminal device (a=source, c=drain, b=gate), I ~ w * Vgate * Vsource ----------
w = {n: 1.0 for n in nodes}                                 # uniform weights
def active_Ic(x, y):
    Ic = np.zeros(N)
    for (i, j, k) in nodes: Ic[k] += w[(i, j, k)] * x[i] * y[j]
    return Ic
full = np.correlate(x, y, mode="full")                      # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
band = full[(lags >= -2) & (lags <= 2)]
print("active tri-grid :", np.round(active_Ic(x, y), 4))
print("np.correlate    :", np.round(band, 4), "(central 5 lags)")

# ---------- figure: geometry of the index constraint ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
M = np.full((N, N), np.nan)
for (i, j, k) in nodes: M[j, i] = k
im = ax[0].imshow(M, origin="lower", cmap="viridis")
for (i, j, k) in nodes: ax[0].text(i, j, f"R{i}{j}\nc{k}", ha="center", va="center", color="w", fontsize=8)
for i in range(N):
    for j in range(N):
        if np.isnan(M[j, i]): ax[0].text(i, j, f"R{i}{j}\n(no c)", ha="center", va="center", fontsize=7, color="gray")
ax[0].set_xlabel("a-line index i"); ax[0].set_ylabel("b-line index j")
ax[0].set_title("Each c-line collects one diagonal of the (a,b) matrix\n19 triple points; 6 corner crossings have no c-line")
s3 = np.sqrt(3)/2
for (i, j, k) in nodes:
    px, py = i - 0.5*j, s3*j       # hmm: simple skewed lattice coords
    ax[1].plot(px, py, "o", color=plt.cm.viridis(k/4), ms=14); ax[1].text(px, py, f"{i}{j}", ha="center", va="center", fontsize=7, color="w")
ax[1].set_aspect("equal"); ax[1].set_title("Same 19 points on the triangular lattice (hexagon)"); ax[1].axis("off")
plt.tight_layout(); plt.savefig("trigrid_geometry.png", dpi=130)
