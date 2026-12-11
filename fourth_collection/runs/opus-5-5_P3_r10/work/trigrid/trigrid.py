import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Node labels from Richard's sketch: R_ij = a_i x b_j, and the c-line through it is k = i - j + 2
hexnodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("hexagon nodes:", len(hexnodes))
# Check: hexagon = central diagonal slice of the N^3 cube (flip j,k -> i + j' + k' = const)
print("slice sums:", {i + (N-1-j) + (N-1-k) for i, j, k in hexnodes})

# --- 1) Passive star junction: 3 memristors to a floating center at each node ---
def passive_Ib(x, y, G):
    Ib = np.zeros(N)
    for (i, j, k), (ga, gb, gc) in zip(hexnodes, G):
        Vn = (ga*x[i] + gc*y[k]) / (ga+gb+gc)   # b-lines at virtual ground
        Ib[j] += gb*Vn
    return Ib
G = rng.uniform(0.1, 1, (len(hexnodes), 3))
x, y = rng.normal(size=N), rng.normal(size=N)
lhs = passive_Ib(x, y, G); rhs = passive_Ib(x, 0*y, G) + passive_Ib(0*x, y, G)
print("passive superposition error:", np.abs(lhs-rhs).max())

# --- 2) Active tri-junction (I = W * Va * Vb, collected on c-lines) ---
def active_Ic(x, y, nodes, W, Nc):
    Ic = np.zeros(Nc)
    for (i, j, k), w in zip(nodes, W): Ic[k] += w * x[i] * y[j]
    return Ic
# full rhombus: all N^2 a-b nodes, 2N-1 c-lines -> every lag
rhomb = [(i, j, i - j + N - 1) for i in range(N) for j in range(N)]
Ic = active_Ic(x, y, rhomb, np.ones(N*N), 2*N-1)
print("rhombus c-currents :", np.round(Ic, 4))
print("np.correlate(x, y) :", np.round(np.correlate(x, y, 'full')[::-1], 4))
Ihex = active_Ic(x, y, hexnodes, np.ones(len(hexnodes)), N)
print("hexagon (lags -2..2):", np.round(Ihex, 4))

# --- figure ---
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
pos = lambda i, j: (i + 0.5*j, j*np.sqrt(3)/2)   # triangular lattice embedding
for i in range(N):
    for j in range(N):
        inhex = 0 <= i - j + 2 < N
        px, py = pos(i - j*0, j)
for (i, j, k) in rhomb:
    X, Y = pos(i - j, j)  # shear so a-lines tilt like the sketch
cols = plt.cm.viridis(np.linspace(0, 1, 2*N-1))
for (i, j, k) in rhomb:
    X, Y = pos(i, j); inhex = 0 <= i - j + 2 < N
    ax[0].scatter(X, Y, s=160 if inhex else 60, color=cols[k], edgecolor='k', zorder=3)
    ax[0].text(X, Y-0.28, f"R{i}{j}", ha='center', fontsize=7)
ax[0].set_title("Tri-grid: color = c-line (i - j = const)\nbig dots = Richard's hexagon (cube slice)")
ax[0].set_aspect('equal'); ax[0].axis('off')
lags = np.arange(-(N-1), N)
ax[1].bar(lags-0.15, Ic[::-1], 0.3, label='tri-grid c-line currents (rhombus)')
ax[1].bar(lags+0.15, np.correlate(x, y, 'full'), 0.3, label='np.correlate(x, y)')
ax[1].set_xlabel('lag (= which c-line)'); ax[1].legend(); ax[1].set_title("Active junctions: one read = full cross-correlation")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
