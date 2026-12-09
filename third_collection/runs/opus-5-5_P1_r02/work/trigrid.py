"""Tri-grid exploration: geometry of three line families at 60 deg, and what
(a) a passive resistive version and (b) a gated (1T1R + PWM) version compute."""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
s3 = np.sqrt(3)
# Lattice point p = u*e1 + v*e2, e1=(1,0), e2=(1/2, sqrt3/2)
# b-lines (horizontal, yellow): constant v      -> j = v
# a-lines (down-right, red):    constant u+v    -> i = u+v - off
# c-lines (up-right, green):    constant u      -> k = u - off
# Choose offsets to reproduce the sketch: i,j,k all in 0..4.
pts = []
for i in range(n):
    for j in range(n):
        v = j; u = i - j            # a_i ∩ b_j
        k = u + 2                   # which c-line passes through it?
        x, y = u + v/2, v*s3/2
        pts.append((i, j, k, x, y, 0 <= k < n))
triple = [p for p in pts if p[5]]
print("a-b crossings:", len(pts), " triple points (inside hexagon):", len(triple))
print("outside (pairwise only):", [f"R{i}{j}" for i,j,k,*_ ,ok in pts if not ok])
assert all(k == i - j + 2 for i,j,k,*_ in triple)

# ---------- (a) passive linear version: Y-cells (3 resistors to a floating node)
rng = np.random.default_rng(0)
g = {(i,j): rng.uniform(0.2, 1.0, 3) for i,j,k,*_ in triple}   # (g_a, g_b, g_c)
def passive_currents(Va, Vb, Vc):
    Ib = np.zeros(n); Ic = np.zeros(n)
    for i,j,k,*_ in triple:
        ga, gb, gc = g[(i,j)]
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k])/(ga+gb+gc)
        Ib[j] += gb*(Vn - Vb[j]); Ic[k] += gc*(Vn - Vc[k])
    return Ib, Ic
x, z, z2 = rng.normal(size=n), rng.normal(size=n), rng.normal(size=n)
zero = np.zeros(n)
# superposition test: drive a and c together vs. separately (b at virtual ground)
both = passive_currents(x, zero, z)[0]
sep  = passive_currents(x, zero, zero)[0] + passive_currents(zero, zero, z)[0]
print("passive: max |I(x,z) - I(x,0) - I(0,z)| =", np.abs(both - sep).max(),
      "-> purely linear, no x*z term")

# ---------- (b) gated version: memristor W_ij between a_i and b_j, access
# transistor gate on c_k, PWM pulse width ~ z_k; b-lines integrate charge.
W = np.ones((n, n))
def gated_charge(x, z, W):
    Q = np.zeros(n)
    for i,j,k,*_ in triple:
        Q[j] += W[i,j] * x[i] * z[k]     # charge = G * V * t
    return Q
Q = gated_charge(x, z, W)
ref = np.array([sum(x[j+m]*z[m+2] for m in range(-2,3) if 0 <= j+m < n) for j in range(n)])
print("gated, W=1:  Q =", np.round(Q,4))
print("'same'-mode correlation x⋆z =", np.round(ref,4))
print("match:", np.allclose(Q, ref), "| numpy check:",
      np.allclose(ref, np.correlate(x, z, mode="same")))
# bilinearity check
print("bilinear in (x,z):", np.allclose(gated_charge(x, z+z2, W),
      gated_charge(x, z, W)+gated_charge(x, z2, W)))

# ---------- figure
fig, ax = plt.subplots(figsize=(7,6))
L = 7
for j in range(n):                      # b lines
    ax.plot([-3, 6], [j*s3/2]*2, color="gold", lw=3, alpha=.6)
for i in range(n):                      # a lines: u+v = i
    t = np.array([-1, 5]); v = t; u = i - v
    ax.plot(u+v/2, v*s3/2, color="tomato", lw=3, alpha=.6)
for k in range(n):                      # c lines: u = k-2
    v = np.array([-1, 5]); u = k-2
    ax.plot(u+v/2, v*s3/2, color="limegreen", lw=3, alpha=.6)
for i,j,k,xx,yy,ok in pts:
    ax.plot(xx, yy, "o", color="k" if ok else "grey", ms=8 if ok else 5)
    ax.text(xx+.08, yy+.1, f"({i},{j},{k})" if ok else f"({i},{j})", fontsize=7)
ax.set_title("Tri-grid: triple points satisfy k = i − j + 2  (19 of 25)\n"
             "red a_i, yellow b_j, green c_k; grey = a–b crossing only")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
print("saved trigrid_lattice.png")
