import numpy as np, matplotlib.pyplot as plt
N = 5
# --- 1. Geometry: three line families on a triangular lattice. Each node sits on a_i, b_j, c_k
# with one constraint, here k = i + j  (green lines = short diagonals of the 60-degree rhombi -> true triangular lattice)
nodes = [(i, j, i + j) for i in range(N) for j in range(N)]
hexa  = [n for n in nodes if 1 <= n[2] <= 2*N-3 and abs(n[0]+n[1]-(N-1)) <= (N-1)//2*1+0 or False]
# hexagon = nodes where all 3 families have only N lines each: k in a window of N values centred
hexa = [n for n in nodes if abs(n[2] - (N - 1)) <= (N - 1)//2]
print("a-b crossings:", len(nodes), " c-lines needed for all of them:", 2*N-1)
print("nodes if c also limited to", N, "lines (the hexagon-ish region):", len(hexa))

# --- 2. Passive linear 3-terminal node (star of conductances) == delta of 3 pairwise conductances
ga, gb, gc = np.random.rand(3)
Va, Vb, Vc = np.random.randn(3)
Vm = (ga*Va + gb*Vb + gc*Vc)/(ga+gb+gc)
I_star = gb*(Vm - Vb)                 # current into line b
S = ga+gb+gc
I_delta = ga*gb/S*(Va-Vb) + gb*gc/S*(Vc-Vb)
print("star vs delta current into b:", I_star, I_delta)

# --- 3. Gated (memtransistor-like) node: c is a gate, current a->b is G_ij * s(V_c)*V_a
rng = np.random.default_rng(1)
x = rng.standard_normal(N)            # inputs on a-lines
z = rng.standard_normal(2*N - 1)      # gate inputs on c-lines (diagonals)
W = np.ones((N, N))                   # all stored weights = 1
y = np.array([sum(W[i, j]*x[i]*z[i + j] for i in range(N)) for j in range(N)])
corr = np.array([np.dot(x, z[j:j+N]) for j in range(N)])  # cross-correlation sum_i x_i z_{i+j}
print("tri-grid output with W=1:   ", np.round(y, 4))
print("numpy cross-correlation:    ", np.round(corr, 4))

# --- plot the lattice
fig, ax = plt.subplots(figsize=(6, 5))
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3)/2])
pos = lambda i, j: i*e1 + j*e2
for i, j, k in nodes:
    p = pos(i, j); inhex = (i, j, k) in hexa
    ax.plot(*p, 'o', color='purple' if inhex else 'lightgray', ms=10)
    ax.annotate(f"{i}{j}{k}", p, fontsize=7, ha='center', va='center', color='white' if inhex else 'k')
for t in range(N):
    ax.plot(*zip(pos(t, 0), pos(t, N-1)), color='tomato', lw=1, zorder=0)       # a-lines
    ax.plot(*zip(pos(0, t), pos(N-1, t)), color='gold', lw=2, zorder=0)         # b-lines
for k in range(2*N-1):
    pts = [pos(i, j) for i, j, kk in nodes if kk == k]
    ax.plot(*zip(*pts), color='limegreen', lw=1, zorder=0)                      # c-lines
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: node label = (a,b,c) index; purple = 5 lines/family region")
plt.savefig("trigrid_lattice.png", dpi=130, bbox_inches='tight')
