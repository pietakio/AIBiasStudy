import numpy as np, sympy as sp, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
n = 3                     # hexagon side -> 2n-1 = 5 lines per family (Richard's drawing)
N = 2*n - 1
# a-lines (red) index i, b-lines (yellow) index j, c-lines (green) index k = i - j + (n-1)
nodes = [(i, j, i - j + n - 1) for i in range(N) for j in range(N) if abs(i - j) <= n - 1]
print("nodes:", len(nodes), " (hexagon formula 3n(n-1)+1 =", 3*n*(n-1)+1, ")")
for k in range(N):
    print(f"green line Ic{k}:", [f"R{i}{j}" for i, j, kk in nodes if kk == k])

# --- 1. Passive linear node (Y-network of 3 memristors): output stays LINEAR in inputs
Ga, Gb, Gc, Va, Vb = sp.symbols('G_a G_b G_c V_a V_b', positive=True)
Vn = (Ga*Va + Gb*Vb) / (Ga + Gb + Gc)          # c-line at virtual ground
print("\nY-node current into c-line:", sp.simplify(Gc*Vn), "  <- linear in V_a, V_b: no product term")

# --- 2. Multiplicative node (memtransistor: a=gate, b=source drive, c=drain at virtual ground)
x = rng.normal(size=N); y = rng.normal(size=N)
W = np.ones((N, N))                             # uniform weights
Ic = np.zeros(N); Ib = np.zeros(N)
for i, j, k in nodes:
    I = W[i, j] * x[i] * y[j]                   # linear-region transistor: I ~ g*(Vg-Vth)*Vds
    Ic[k] += I; Ib[j] += I
full = np.correlate(x, y, mode='full')          # lags -(N-1)..(N-1)
print("\nc-line currents      :", np.round(Ic, 4))
print("numpy correlate lags -2..2:", np.round(full[N-1-(n-1):N+(n-1)][::-1], 4))
W = rng.uniform(0.2, 1, (N, N)); Ib[:] = 0
for i, j, k in nodes: Ib[j] += W[i, j]*x[i]*y[j]
mask = np.array([[abs(i-j) <= n-1 for j in range(N)] for i in range(N)])
print("b-line = y * (W_band^T x) ?", np.allclose(Ib, y * ((W*mask).T @ x)))

# --- figure
fig, ax = plt.subplots(figsize=(7, 6.5))
P = lambda i, j: np.array([i - 0.5*j, j*np.sqrt(3)/2])   # hex embedding
for i in range(N): ax.plot(*np.array([P(i, 0), P(i, N-1)]).T + np.array([[0,0],[0,0]]).T*0, color='tab:red', alpha=.35, lw=4)
for j in range(N): ax.plot(*np.array([P(0, j), P(N-1, j)]).T, color='gold', alpha=.5, lw=4)
for k in range(N):
    pts = [P(i, j) for i, j, kk in nodes if kk == k]
    ax.plot(*np.array(pts).T, color='tab:green', alpha=.5, lw=4)
    ax.annotate(f"Ic{k}\nlag {k-(n-1)}", pts[0]-[.25,.55], color='green', ha='center', fontsize=8, annotation_clip=False)
for i in range(N):
    for j in range(N):
        on = abs(i-j) <= n-1
        ax.plot(*P(i, j), 'ko' if on else 'o', mfc='k' if on else 'w', mec='gray', ms=7)
        ax.text(*(P(i, j)+[.08,.08]), f"R{i}{j}", fontsize=7, color='k' if on else 'gray')
ax.set_title("Tri-grid: green lines = diagonals (i−j = const) of the red×yellow matrix\n"
             "filled = triple nodes (hexagon, 19); hollow = red/yellow-only crossings")
ax.set_aspect('equal'); ax.set_ylim(-1.2, 4); ax.axis('off'); plt.tight_layout(); plt.savefig('trigrid_lattice.png', dpi=150)
