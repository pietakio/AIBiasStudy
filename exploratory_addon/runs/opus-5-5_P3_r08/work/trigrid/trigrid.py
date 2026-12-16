"""
Tri-grid (triangular 3-family) crossbar explorer, based on Rachel's sketch.
Indexing read off the drawing: node R_ab sits on line a and line b; the c-line
through it is c = a - b + 2. Keeping only c in 0..4 gives the shaded hexagon (19 nodes).
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
nodes = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
print("nodes in hexagon:", len(nodes))
print("outside (only a-b cross):", [(a, b) for a in range(N) for b in range(N) if not 0 <= a-b+2 < N])

# ---------- 1) PASSIVE mode: 3 two-terminal memristors per node (a-b, b-c, a-c) ----------
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for a, b, c in nodes:
    Gab[a, b], Gbc[b, c], Gac[a, c] = rng.uniform(0.1, 1, 3)
# Full nodal analysis: drive a with x, hold b at virtual ground, let c FLOAT.
# Unknowns: V_c. KCL on each c line: sum_a Gac(Va-Vc) + sum_b Gbc(0-Vc) = 0
x = rng.uniform(-1, 1, N)
D = Gac.sum(0) + Gbc.sum(0)                    # total conductance on each c line
Vc = (Gac.T @ x) / D
I_b_nodal = Gab.T @ x + Gbc @ Vc                # current into grounded b lines
M = Gab + Gac @ np.diag(1 / D) @ Gbc.T          # predicted effective matrix
print("\nPassive, floating c: max |nodal - (Gab + Gac D^-1 Gcb) x| =",
      np.abs(I_b_nodal - M.T @ x).max())

# ---------- 2) GATED mode: 3-terminal device per node ----------
# a = gate (x), b = drain (y), c = source at virtual ground. Triode-ish: I = W*x*y
x = rng.uniform(0, 1, N); y = rng.uniform(0, 1, N)
W = np.ones((N, N))
Ic = np.zeros(N)
for a, b, c in nodes:
    Ic[c] += W[a, b] * x[a] * y[b]
full = np.correlate(x, y, mode="full")          # lags -(N-1)..(N-1)
print("\nGated, W=1: c-line currents      ", np.round(Ic, 4))
print("np.correlate(x,y), central 5 lags", np.round(full[N-1-2:N+2][::1], 4))
# polynomial product: flip numbering of b lines -> c collects a+b=const (convolution)
p = np.array([1, 2, 3, 0, 0.]); q = np.array([4, 5, 0, 0, 0.])
Iconv = np.zeros(2*N - 1)
for a in range(N):
    for b in range(N):
        Iconv[a + b] += p[a] * q[b]            # full rhombus, c = a+b (9 c-lines)
print("(1+2z+3z^2)(4+5z) via c-line currents:", Iconv[:5], " numpy:", np.convolve(p, q)[:5])

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.8))
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3)/2])
xy = {(a, b): np.array([a + 0.5*b, b*np.sqrt(3)/2]) for a in range(N) for b in range(N)}
# draw with a-lines going up-right here (mirror of sketch; topology identical)
cols = {"a": "crimson", "b": "goldenrod", "c": "limegreen"}
for a in range(N):
    P0, P1 = xy[(a, 0)], xy[(a, N-1)]; ax[0].plot(*zip(P0, P1), c=cols["a"], lw=2)
for b in range(N):
    P0, P1 = xy[(0, b)], xy[(N-1, b)]; ax[0].plot(*zip(P0, P1), c=cols["b"], lw=2)
for c in range(N):
    pts = [xy[(a, b)] for a, b, cc in nodes if cc == c]
    pts = sorted(pts, key=lambda p: p[1]); ax[0].plot(*zip(pts[0], pts[-1]), c=cols["c"], lw=2)
for (a, b), p_ in xy.items():
    inside = 0 <= a-b+2 < N
    ax[0].plot(*p_, "o", c="k" if inside else "lightgray", ms=7)
    ax[0].text(p_[0]+.05, p_[1]+.08, f"R{a}{b}", fontsize=7, color="k" if inside else "gray")
ax[0].set_title("Tri-grid: 19 triple nodes (black), c = a - b + 2\n(gray = a,b cross but no c line)")
ax[0].axis("equal"); ax[0].axis("off")
S = np.array([[1 if 0 <= a-b+2 < N else 0 for b in range(N)] for a in range(N)])
ax[1].imshow(S, cmap="Greys"); ax[1].set_title("Support of G_ab (band |a-b| <= 2)\nhexagon => banded matrices")
ax[1].set_xlabel("b"); ax[1].set_ylabel("a")
C = np.array([[a-b+2 if 0 <= a-b+2 < N else np.nan for b in range(N)] for a in range(N)])
im = ax[2].imshow(C, cmap="viridis"); plt.colorbar(im, ax=ax[2], label="c line index")
for a in range(N):
    for b in range(N):
        if not np.isnan(C[a, b]): ax[2].text(b, a, f"x{a}y{b}", ha="center", va="center", fontsize=7, color="w")
ax[2].set_title("Each c line collects one DIAGONAL of the\nouter product x y^T  => correlation")
ax[2].set_xlabel("b"); ax[2].set_ylabel("a")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
