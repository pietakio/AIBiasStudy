"""Tri-grid (triangular-lattice) crossbar: index structure + two junction models.
Labeling follows the sketch: a_i (red), b_j (yellow), c_k (green); triple point
at (a_i, b_j) lies on c_k with k = i - j + 2 (5 lines per family)."""
import numpy as np
N, off = 5, 2
trip = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(trip))  # expect 19 (hexagon)
print("a-b crossings with no c line:", [(i, j) for i in range(N) for j in range(N)
                                         if not 0 <= i - j + off < N])
rng = np.random.default_rng(0)

# --- Model 1: passive star (Y) junction, all lines driven / virtual ground ---
g = {t: rng.uniform(1, 10, 3) for t in trip}        # arm conductances (uS)
def passive(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in g.items():
        Vm = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)  # centre node
        Ia[i] += ga*(Va[i]-Vm); Ib[j] += gb*(Vb[j]-Vm); Ic[k] += gc*(Vc[k]-Vm)
    return Ia, Ib, Ic
x, y, z0 = rng.uniform(-.2, .2, N), rng.uniform(-.2, .2, N), np.zeros(N)
Ic_xy = passive(x, y, z0)[2]
Ic_x  = passive(x, 0*y, z0)[2]; Ic_y = passive(0*x, y, z0)[2]
print("passive: superposition error |I(x,y)-I(x,0)-I(0,y)| =",
      np.abs(Ic_xy - Ic_x - Ic_y).max())  # ~1e-16 -> purely linear, no x*y terms

# --- Model 2: 3-terminal junction (drain=a, gate=b, source=c @ virtual gnd) ---
K = {t: rng.uniform(0.8, 1.2) for t in trip}       # programmable gain (e.g. Vth/K shift)
Vth = 0.3
def triode(Va, Vb):
    Ic = np.zeros(N)
    for (i, j, k) in trip:
        Ic[k] += K[(i, j, k)] * ((Vb[j] - Vth)*Va[i] - 0.5*Va[i]**2)
    return Ic
xd = rng.uniform(0, .05, N)          # small drain voltages (triode)
yg = rng.uniform(0.5, 1.0, N)        # gate voltages
Ic = triode(xd, yg)
# ideal target: weighted cross-correlation along diagonals, k = lag + 2
target = np.zeros(N)
for (i, j, k) in trip: target[k] += K[(i, j, k)] * xd[i] * yg[j]
# the residual terms (-Vth*x, -x^2/2) depend on x only -> remove with a reference read at Vb=0
ref = triode(xd, np.zeros(N))
print("triode: product-term recovery error =", np.abs((Ic - ref) - target).max())
print("uniform K check vs np.correlate:",
      np.allclose(sum(np.eye(1, N, k)[0]*xd[i]*yg[j] for i, j, k in trip),
                  np.correlate(xd, yg, 'full')[N-1-off:N+off]))
