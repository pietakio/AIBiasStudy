import numpy as np, matplotlib.pyplot as plt
N, K = 5, 2                      # 5 lines per family; offset matches drawing: c = a - b + 2
# --- 1. which a-b crossings are triple points? ---
trip = [(a, b, a-b+K) for a in range(N) for b in range(N) if 0 <= a-b+K < N]
print("triple points:", len(trip), "of", N*N, "a-b crossings")
for fam, idx in [("b (horizontal)", lambda a,b,c: a-c), ("c (green)", lambda a,b,c: a-b), ("a (red)", lambda a,b,c: b+c)]:
    ok = all(len({idx(*t) for t in trip if t[{'b':1,'c':2,'a':0}[fam[0]]]==k})<=1 for k in range(N))
    print(f"each {fam} line is a line of constant {['a-c','a-b','b+c'][['b','c','a'].index(fam[0])]}: {ok}")

# --- 2. gated (memtransistor) node: I_c = sum w * V_a * V_b  ->  weighted correlation ---
rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)
z = np.zeros(N)
for a, b, c in trip: z[c] += x[a]*y[b]          # all weights = 1
ref = np.correlate(x, y, mode="full")           # ref[m] = sum_a x[a+m-(N-1)] y[a] ... lag index
lags = np.arange(-(N-1), N)
ref_c = {lag: v for lag, v in zip(lags, ref)}
print("tri-grid output  :", np.round(z, 4))
print("np.correlate lags -2..2:", np.round([ref_c[c-K] for c in range(N)], 4))

# --- 3. hexagon vs parallelogram: full linear convolution needs 2N-1 c-lines ---
full = [(a, b) for a in range(N) for b in range(N)]
print("parallelogram: c-lines needed =", len({a-b for a,b in full}), "(= 2N-1, full correlation)")

# --- 4. role rotation = the three gradients of a bilinear layer ---
dz = rng.normal(size=N); W = {t: rng.uniform(.5, 1.5) for t in trip}
fwd  = lambda x, y: np.bincount([c for _,_,c in trip], [W[t]*x[t[0]]*y[t[1]] for t in trip], N)
dx = np.bincount([a for a,_,_ in trip], [W[t]*dz[t[2]]*y[t[1]] for t in trip], N)   # drive b,c read a
eps = 1e-6; num = np.array([(dz @ fwd(x+eps*np.eye(N)[i], y) - dz @ fwd(x, y))/eps for i in range(N)])
print("dL/dx via role rotation matches finite diff:", np.allclose(dx, num, atol=1e-4))

# --- figure ---
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
s3 = np.sqrt(3)/2
P = lambda a, b: np.array([a - 0.5*b, s3*b])   # triangular-lattice coordinates
for k in range(N):
    p = np.array([P(a, k) for a in range(-1, N+1)]); ax[0].plot(*p.T, color="gold", lw=3, alpha=.6)
    p = np.array([P(k, b) for b in range(-1, N+1)]); ax[0].plot(*p.T, color="red", lw=2, alpha=.5)
    p = np.array([P(a, a-k+K) for a in range(-1, N+2)]); ax[0].plot(*p.T, color="green", lw=2, alpha=.5)
for a in range(N):
    for b in range(N):
        t = 0 <= a-b+K < N
        ax[0].plot(*P(a, b), "o" if t else "x", color="k" if t else "gray", ms=8 if t else 6)
        if t: ax[0].annotate(f"{a}{b}{a-b+K}", P(a, b)+[.08, .08], fontsize=7)
ax[0].set_title("Hexagon: 19 triple points (abc labels)\nx = a-b crossings with no c-line"); ax[0].set_aspect("equal"); ax[0].axis("off")
M = np.full((N, N), np.nan)
for a, b, c in trip: M[a, b] = c
im = ax[1].imshow(M, cmap="viridis"); ax[1].set_xlabel("b"); ax[1].set_ylabel("a")
for a, b, c in trip: ax[1].text(b, a, int(c), ha="center", va="center", color="w")
ax[1].set_title("c-index on the a×b matrix:\nc-lines read the DIAGONALS (Toeplitz / Latin square)")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=130)
