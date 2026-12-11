"""
Tri-grid (triangular 3-rail memristor array) simulation.

Geometry: three wire families a_i, b_j, c_k meeting at triple junctions
with k = i + j.  Each junction (i,j) is a Y of three memristors:
  g_a[i,j] -> line a_i,   g_b[i,j] -> line b_j,   g_c[i,j] -> line c_{i+j}

Operating mode (unless stated): a-lines driven with voltages x,
b-lines held at virtual ground (read currents), c-lines grounded/driven.
Because every memristor connects an internal node to a *driven* rail,
internal nodes decouple and have the closed form
  u_ij = (g_a x_i + g_b V_b_j + g_c V_c_{i+j}) / (g_a + g_b + g_c)
  I_b[j] = sum_i g_b (u_ij - V_b_j)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n  = 8               # a-lines and b-lines
nk = 2 * n - 1       # c-lines needed to cover every junction = full-conv length!
I, J = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
K = I + J            # which c-line passes through junction (i,j)

def circuit_output(x, ga, gb, gc, Vc_line):
    """Exact Kirchhoff solution, all rails driven, b at virtual ground."""
    s = ga + gb + gc
    u = (ga * x[:, None] + gc * Vc_line[K]) / s
    return (gb * u).sum(axis=0)          # I_b[j]

# ----------------------------------------------------------------------
# DEMO 1 - kernel stored on the c-rails -> Hankel coupling -> convolution
# ----------------------------------------------------------------------
g0 = 1.0
# target kernel tap w_k, realized via effective coupling w_k = g0^2/(2g0 + gc_k)
w = 0.10 + 0.30 * np.exp(-0.5 * ((np.arange(nk) - 7) / 2.0) ** 2)   # in (0, 0.5)
gc_line = g0**2 / w - 2 * g0                                        # invert
ga = np.full((n, n), g0); gb = np.full((n, n), g0)
gc = gc_line[K]

T = g0 * g0 / (2 * g0 + gc)              # effective a_i -> b_j coupling matrix
x = rng.standard_normal(n)
y_circ = circuit_output(x, ga, gb, gc, np.zeros(nk))

y_ref  = np.array([sum(w[i + j] * x[i] for i in range(n)) for j in range(n)])
y_np   = np.convolve(x, w[::-1], mode="full")[nk - 1 - (n - 1): nk]  # m = nk-1-j
y_np   = y_np[::-1]

err1 = np.max(np.abs(y_circ - y_ref))
err2 = np.max(np.abs(y_circ - y_np))
print(f"[demo 1] circuit vs Hankel-MVM reference : max err = {err1:.2e}")
print(f"[demo 1] circuit vs np.convolve          : max err = {err2:.2e}")
print(f"[demo 1] effective matrix is Hankel? "
      f"{np.allclose(T, w[K])}  (T[i,j] == w[i+j])")

# ----------------------------------------------------------------------
# DEMO 2 - reprogram ONE c-rail => one pulse updates an entire shared tap
# ----------------------------------------------------------------------
k0 = 7
w2 = w.copy(); w2[k0] = 0.45
gc_line2 = g0**2 / w2 - 2 * g0
T2 = g0 * g0 / (2 * g0 + gc_line2[K])
changed = np.argwhere(~np.isclose(T, T2))
print(f"[demo 2] junctions changed by reprogramming c-rail k={k0}: "
      f"{len(changed)} (all on anti-diagonal i+j={k0}: "
      f"{all(i + j == k0 for i, j in changed)})")

# ----------------------------------------------------------------------
# DEMO 3 - gated (1T1R) variant: kernel applied as VOLTAGES on c-rails
#          y_j = sum_i g0 * f(h[i+j]) * x_i   -> instant kernel swap
# ----------------------------------------------------------------------
f = lambda v: 1.0 / (1.0 + np.exp(-6 * (v - 0.5)))   # transistor-ish gate
h1 = np.exp(-0.5 * ((np.arange(nk) - 5) / 1.5) ** 2)       # kernel A
h2 = np.exp(-0.5 * ((np.arange(nk) - 10) / 1.5) ** 2)      # kernel B (just move voltages!)
sig = np.sin(np.arange(n) * 0.9) + 0.3 * rng.standard_normal(n)

def gated_output(xv, h):
    return np.array([sum(g0 * f(h[i + j]) * xv[i] for i in range(n))
                     for j in range(n)])

y_h1, y_h2 = gated_output(sig, h1), gated_output(sig, h2)
ref_h1 = np.array([sum(g0 * f(h1)[i + j] * sig[i] for i in range(n)) for j in range(n)])
print(f"[demo 3] gated conv matches correlation with f(h): "
      f"{np.allclose(y_h1, ref_h1)}")

# ----------------------------------------------------------------------
# DEMO 4 - floating c-rails: sneak paths are STRUCTURED (diagonal pooling)
# ----------------------------------------------------------------------
ga_r = rng.uniform(0.2, 1.0, (n, n))     # a standard random weight crossbar
gb_u = np.full((n, n), g0)
gc_u = np.full((n, n), 0.5)

def output_floating_c(x):
    s = ga_r + gb_u + gc_u
    Vc = np.zeros(nk)
    for k in range(nk):
        m = (K == k)
        num   = (gc_u * ga_r * x[:, None] / s)[m].sum()
        denom = (gc_u * (1 - gc_u / s))[m].sum()
        Vc[k] = num / denom
    u = (ga_r * x[:, None] + gc_u * Vc[K]) / s
    return (gb_u * u).sum(axis=0)

H_grounded = (ga_r * gb_u / (ga_r + gb_u + gc_u))            # effective matrix
H_floating = np.column_stack([output_floating_c(e) for e in np.eye(n)]).T
# rows of H_floating: H_floating[i, j] = response at b_j to unit input on a_i
H_floating = np.array([output_floating_c(e) for e in np.eye(n)])
D = H_floating - H_grounded
print(f"[demo 4] floating-c crosstalk magnitude: mean |delta| = {np.abs(D).mean():.3f} "
      f"(vs mean coupling {H_grounded.mean():.3f})")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(2, 3, figsize=(15, 9))
fig.suptitle("Tri-grid (3-rail triangular memristor array) — what the geometry buys you",
             fontsize=13)

ax = axes[0, 0]
im = ax.imshow(T, cmap="viridis"); plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title("Effective a→b matrix: Hankel by geometry\n(T[i,j] depends only on i+j)")
ax.set_xlabel("b line j"); ax.set_ylabel("a line i")

ax = axes[0, 1]
im = ax.imshow(np.abs(T2 - T), cmap="magma"); plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title(f"One pulse on c-rail k={k0}\nupdates a whole shared tap (anti-diagonal)")
ax.set_xlabel("b line j"); ax.set_ylabel("a line i")

ax = axes[0, 2]
ax.plot(y_circ, "o-", label="circuit currents $I_b$")
ax.plot(y_np, "x--", label="np.convolve reference")
ax.set_title("Circuit output = convolution of x with stored kernel")
ax.legend(); ax.set_xlabel("output line j")

ax = axes[1, 0]
ax.plot(sig, "k.-", label="input signal on a-rails")
ax.plot(y_h1, "o-", label="gated output, kernel voltages h1")
ax.plot(y_h2, "s-", label="same hardware, kernel h2 (instant swap)")
ax.set_title("1T1R variant: kernel applied as voltages\n(dynamic convolution, no reprogramming)")
ax.legend(fontsize=8); ax.set_xlabel("line index")

ax = axes[1, 1]
im = ax.imshow(H_grounded, cmap="viridis"); plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title("Random weights, c-rails grounded\n(ordinary crossbar behaviour)")

ax = axes[1, 2]
im = ax.imshow(D, cmap="coolwarm", vmin=-np.abs(D).max(), vmax=np.abs(D).max())
plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title("Let c-rails float: crosstalk is organized\nalong diagonals (pooling, not noise)")

plt.tight_layout()
plt.savefig("tri_grid_demo.png", dpi=130)
print("saved tri_grid_demo.png")
