import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; s = 3                          # 5 lines per family, hexagon of side 3
# lattice coords: node (i,j): x = i - j/2 ... b horizontal (index j), a down-right (index i), c up-right (index k)
nodes = [(i,j) for i in range(N) for j in range(N) if abs(i-j) <= s-1]
print("nodes in hexagon:", len(nodes), " (3s^2-3s+1 =", 3*s*s-3*s+1, ")")
print("outside hexagon:", [(i,j) for i in range(N) for j in range(N) if abs(i-j) > s-1])
kof = lambda i,j: i - j + (s-1)       # c-line index 0..4

# ---------- Mode A: linear two-terminal Y-cells (3 resistors to a floating centre) ----------
# full nodal analysis: unknowns = centre voltages; lines are driven/grounded ideally
g = {n: rng.uniform(0.5, 2.0, 3) for n in nodes}  # (g_a, g_b, g_c)
def currents(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i,j),(ga,gb,gc) in g.items():
        k = kof(i,j); vm = (ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        Ia[i] += ga*(Va[i]-vm); Ib[j] += gb*(Vb[j]-vm); Ic[k] += gc*(Vc[k]-vm)
    return Ia, Ib, Ic
# linearity check: superposition
x1, x2 = rng.normal(size=N), rng.normal(size=N); z = np.zeros(N)
_, Ib1, _ = currents(x1, z, z); _, Ib2, _ = currents(x2, z, z); _, Ib12, _ = currents(x1+x2, z, z)
print("Mode A superposition error:", np.abs(Ib12 - Ib1 - Ib2).max())
# Read b while driving a: equivalent banded matrix
M = np.array([currents(np.eye(N)[i], z, z)[1] for i in range(N)])
print("Effective a->b transfer matrix (banded, |i-j|<=2):\n", np.round(-M,3))

# ---------- Mode B: multiplicative 3-terminal cell: I = G_ij * x_i * y_j, collected on c-line ----------
G = np.ones((N,N))
x, y = rng.normal(size=N), rng.normal(size=N)
zc = np.zeros(N)
for (i,j) in nodes: zc[kof(i,j)] += G[i,j]*x[i]*y[j]
ref = np.correlate(x, y, mode="full")[N-1-(s-1):N-1+(s-1)+1]   # lags -2..2
print("Mode B c-line outputs :", np.round(zc,4))
print("np.correlate lags -2..2:", np.round(ref,4))
# separability test: in an ordinary crossbar w/ gate lines, out_j = y_j * sum_i G_ij x_i (y factors out).
# Here y cannot be factored: check rank of the bilinear tensor slices
T = np.zeros((N,N,N))
for (i,j) in nodes: T[i,j,kof(i,j)] = 1
print("rank of each output's bilinear form (crossbar would be 1):", [np.linalg.matrix_rank(T[:,:,k]) for k in range(N)])

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(7,6.5))
pos = lambda i,j: (i - j/2 + 0.0, j*np.sqrt(3)/2)
for (i,j) in nodes:
    px,py = pos(i,j); ax.plot(px,py,'ko',ms=5)
    ax.text(px+0.05,py+0.08,f"R{i}{j}\nk={kof(i,j)}",fontsize=7)
for j in range(N):
    xs=[pos(i,j)[0] for i in range(N) if abs(i-j)<=s-1]; ax.plot([min(xs)-.4,max(xs)+.4],[j*np.sqrt(3)/2]*2,color='gold',lw=3,alpha=.6)
for i in range(N):
    pts=np.array([pos(i,j) for j in range(N) if abs(i-j)<=s-1]); ax.plot(pts[:,0],pts[:,1],color='crimson',lw=3,alpha=.4)
for k in range(N):
    pts=np.array([pos(i,j) for (i,j) in nodes if kof(i,j)==k]); ax.plot(pts[:,0],pts[:,1],color='green',lw=3,alpha=.4)
ax.set_title("Tri-grid hexagon (side 3): a=red, b=yellow, c=green\nc-line k collects matrix diagonal i-j = k-2")
ax.set_aspect('equal'); ax.axis('off'); plt.savefig("trigrid_layout.png",dpi=150,bbox_inches='tight')
