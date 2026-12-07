"""
Tri-grid crossbar exploration (Rachel's sketch).
Vertices indexed (a, b); position p = a*u + b*v, u=(1,0), v=(-1/2, sqrt3/2).
Green "/" lines have direction u+v, so the c-line through (a,b) is c = a - b (+ offset).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
verts = [(a, b) for a in range(N) for b in range(N)]
cidx = lambda a, b: a - b + (N - 1)          # 0 .. 2N-2  -> 2N-1 c-lines
print(f"N={N}: a-lines={N}, b-lines={N}, c-lines needed={2*N-1}")

# ---------------------------------------------------------------
# 1) PASSIVE junction: star (Y) of three programmable conductances
#    from a hidden centre node to each of the three wires.
#    Inputs on a and c, output b held at virtual ground (TIA).
# ---------------------------------------------------------------
ga, gb, gc = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))

def passive_Ib(Va, Vc):
    Ib = np.zeros(N)
    for a, b in verts:
        c = cidx(a, b)
        S = ga[a, b] + gb[a, b] + gc[a, b]
        Vn = (ga[a, b]*Va[a] + gc[a, b]*Vc[c]) / S     # Vb = 0
        Ib[b] += gb[a, b] * Vn
    return Ib

Va = rng.normal(size=N); Vc = rng.normal(size=2*N-1)
lhs = passive_Ib(Va, Vc)
rhs = passive_Ib(Va, 0*Vc) + passive_Ib(0*Va, Vc)
print("\nPassive Y-junction: superposition error =", np.abs(lhs - rhs).max())
print("  -> output is (matrix1 @ Va) + (matrix2 @ Vc): a SUM, never a product.")

# Y-Delta check: star is identical to three pairwise memristors
Gab = ga*gb/(ga+gb+gc); Gcb = gc*gb/(ga+gb+gc)
Ib_delta = np.zeros(N)
for a, b in verts:
    Ib_delta[b] += Gab[a, b]*Va[a] + Gcb[a, b]*Vc[cidx(a, b)]
print("  Y vs Delta-equivalent error =", np.abs(lhs - Ib_delta).max())

# ---------------------------------------------------------------
# 2) GATED junction: c-line is a gate (1T1R / memtransistor in triode)
#    I_ab ≈ G_ab * (Vc - Vth) * Va   -> genuine multiplication
# ---------------------------------------------------------------
def gated_Ib(G, x, z):          # x on a-lines, z = Vc - Vth on c-lines
    Ib = np.zeros(N)
    for a, b in verts:
        Ib[b] += G[a, b] * z[cidx(a, b)] * x[a]
    return Ib

x = rng.normal(size=N); z = rng.normal(size=2*N-1)
ones = np.ones((N, N))
# Uniform weights: I_b[b] = sum_a x[a] z[a-b+N-1]  == cross-correlation
ref = np.correlate(z, x, mode="valid")[::-1]
print("\nGated, uniform G: matches np.correlate? ",
      np.allclose(gated_Ib(ones, x, z), ref))

# Convolution form: inputs on a & b, output on c (current summed per c-line)
def gated_Ic(G, x, y):
    Ic = np.zeros(2*N-1)
    for a, b in verts:
        Ic[cidx(a, b)] += G[a, b] * x[a] * y[b]
    return Ic
y = rng.normal(size=N)
print("Gated, inputs on a & b, read c: matches np.convolve(x, y[::-1])? ",
      np.allclose(gated_Ic(ones, x, y), np.convolve(x, y[::-1])))

# Programmable G: a 3-way tensor T[a,b,c] living on the plane c = a-b
G = rng.uniform(0, 1, (N, N))
T = np.zeros((N, N, 2*N-1))
for a, b in verts: T[a, b, cidx(a, b)] = G[a, b]
print("Programmable G == einsum('abc,a,c->b', T, x, z)? ",
      np.allclose(gated_Ib(G, x, z), np.einsum('abc,a,c->b', T, x, z)))
print(f"  T has {T.size} slots, {N*N} programmable ({N*N/T.size:.1%}): "
      "a 'planar slice' of a 3-tensor")

# ---------------------------------------------------------------
# 3) Figure: the lattice with the c = a - b labelling
# ---------------------------------------------------------------
u = np.array([1, 0]); v = np.array([-0.5, np.sqrt(3)/2])
P = {(a, b): a*u + b*v for a, b in verts}
fig, ax = plt.subplots(figsize=(8, 6.5))
for a in range(N):
    p0, p1 = P[(a, 0)] - 0.4*v, P[(a, N-1)] + 0.4*v
    ax.plot(*zip(p0, p1), color="crimson", lw=2)
    ax.text(*(p1 + 0.15*v), f"a{a}", color="crimson", ha="center")
for b in range(N):
    p0, p1 = P[(0, b)] - 0.4*u, P[(N-1, b)] + 0.4*u
    ax.plot(*zip(p0, p1), color="goldenrod", lw=2)
    ax.text(*(p1 + 0.1*u), f"b{b}", color="goldenrod", va="center")
w = u + v
for k in range(2*N-1):
    pts = [P[(a, b)] for a, b in verts if cidx(a, b) == k]
    pts.sort(key=lambda p: p[1])
    p0, p1 = pts[0] - 0.3*w, pts[-1] + 0.3*w
    ax.plot(*zip(p0, p1), color="green", lw=2, alpha=0.7)
    ax.text(*(p0 - 0.15*w), f"c{k}", color="green", ha="center", va="top")
for (a, b), p in P.items():
    ax.plot(*p, "ko", ms=5)
    ax.text(p[0]+0.05, p[1]+0.07, f"{a}{b}", fontsize=7)
ax.set_title("Tri-grid: every vertex sits on exactly one a, b, c line, with c = a − b\n"
             f"N={N} → {2*N-1} c-lines = length of a full convolution output")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
print("\nsaved trigrid_lattice.png")
