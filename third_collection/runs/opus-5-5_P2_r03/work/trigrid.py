"""Tri-grid (triangular 3-family crossbar) analysis.
Geometry from sketch: a-lines, b-lines, c-lines, 5 each; node (a,b) lies on c = a - b + 2.
"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N, K = 5, 2
nodes = [(a, b, a - b + K) for a in range(N) for b in range(N) if 0 <= a - b + K < N]
print("triple-intersection nodes:", len(nodes), "(vs", N*N, "for a full a-b crossbar)")
for c in range(N): print(f"  c{c}:", [(a, b) for a, b, cc in nodes if cc == c])

# ---------- 1. Passive model: Y-junction of 3 memristors per node to a floating internal node
nL = 3*N; nI = len(nodes); n = nL + nI
idx = lambda fam, i: {"a": 0, "b": N, "c": 2*N}[fam] + i
L = np.zeros((n, n))
def add(i, j, g): L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for k, (a, b, c) in enumerate(nodes):
    for fam, i in (("a", a), ("b", b), ("c", c)):
        add(nL + k, idx(fam, i), rng.uniform(0.1, 1.0))
# Kron reduction: eliminate internal nodes -> terminal Laplacian
Lred = L[:nL,:nL] - L[:nL,nL:] @ np.linalg.solve(L[nL:,nL:], L[nL:,:nL])
# drive a and c lines, read b lines at virtual ground
def passive_out(x, z):
    V = np.zeros(nL); V[:N] = x; V[2*N:] = z
    return Lred[N:2*N] @ V
x, z = rng.normal(size=N), rng.normal(size=N)
print("\nPassive: superposition holds  ->",
      np.allclose(passive_out(x, z), passive_out(x, 0*z) + passive_out(0*x, z)))
print("Passive: no x*z cross term     ->",
      np.allclose(passive_out(2*x, z) - passive_out(x, z), passive_out(x, 0*z)))

# ---------- 2. Gated model: c-line gates a->b conductance (memtransistor-like)
# I_b = sum_a W_ab * z_{a-b+K} * x_a  (ideal linear-region gate)
W = np.zeros((N, N)); mask = np.zeros((N, N))
for a, b, c in nodes: W[b, a] = rng.uniform(0.1, 1.0); mask[b, a] = 1
def gated_out(x, z, W=W):
    y = np.zeros(N)
    for a, b, c in nodes: y[b] += W[b, a] * z[c] * x[a]
    return y
T = np.array([[z[a-b+K] if 0 <= a-b+K < N else 0 for a in range(N)] for b in range(N)])
print("\nGated: y = (W o Toeplitz(z)) x  ->", np.allclose(gated_out(x, z), (W*T) @ x))
Wu = mask.copy()  # uniform weights -> pure windowed cross-correlation
corr = np.array([sum(x[a]*z[a-b+K] for a in range(N) if 0 <= a-b+K < N) for b in range(N)])
print("Gated, uniform W: equals windowed cross-correlation ->", np.allclose(gated_out(x, z, Wu), corr))
print("Gated: bilinear in (x,z) ->", np.allclose(gated_out(2*x, 3*z), 6*gated_out(x, z)))

# ---------- plot geometry
fig, ax = plt.subplots(figsize=(6, 5))
P = lambda a, b: np.array([a + 0.5*b, b*np.sqrt(3)/2])  # triangular embedding
cols = {"a": "tab:red", "b": "goldenrod", "c": "tab:green"}
for i in range(N):
    for fam, sel in (("a", lambda p: p[0]==i), ("b", lambda p: p[1]==i), ("c", lambda p: p[2]==i)):
        pts = np.array([P(a, b) for a, b, c in nodes if sel((a, b, c))])
        ax.plot(pts[:,0], pts[:,1], color=cols[fam], lw=3, alpha=.6)
for a, b, c in nodes:
    p = P(a, b); ax.plot(*p, "ko", ms=5); ax.annotate(f"{a}{b}{c}", p+0.06, fontsize=7)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Tri-grid nodes (a,b,c), c = a - b + 2  [19 nodes]")
plt.savefig("trigrid_geometry.png", dpi=150, bbox_inches="tight"); print("\nsaved trigrid_geometry.png")
