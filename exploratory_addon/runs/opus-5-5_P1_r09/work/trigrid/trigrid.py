"""Tri-grid (three line families at 60 deg) - indexing + two junction models.
Labels follow the sketch: R_ij sits where a-line i crosses b-line j.
c-lines (green) run lower-left -> upper-right, so i-j is constant along them:
   c0: R02,R13,R24   c2: R00,R11,...,R44   c4: R20,R31,R42   => k = i - j + 2
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple points: {len(nodes)} of {N*N} a-b crossings")
for k in range(N):
    print(f"  c{k}:", " ".join(f"R{i}{j}" for i, j, kk in nodes if kk == k))

# ---------- Model 1: passive 2-terminal devices (star node: a,b,c -> centre) --------
# full nodal analysis: a-lines driven, b-lines driven, c-lines at virtual ground
ga, gb, gc = (rng.uniform(1e-6, 1e-4, len(nodes)) for _ in range(3))
def passive_Ic(Va, Vb):
    Ic = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Vm = (ga[n]*Va[i] + gb[n]*Vb[j]) / (ga[n] + gb[n] + gc[n])   # centre node KCL
        Ic[k] += gc[n] * Vm
    return Ic
x, z = rng.uniform(0, .2, N), rng.uniform(0, .2, N)
lin = passive_Ic(x, z) - passive_Ic(x, 0*z) - passive_Ic(0*x, z)
print("\npassive: superposition residual (0 => purely linear, no x*z terms):", np.abs(lin).max())

# ---------- Model 2: 3-terminal multiplicative device (FET in triode) ---------------
# gate = a-line, drain = b-line, source = c-line (virtual ground)
# I_DS = K[(V_G - V_th) V_DS - V_DS^2/2]
K = np.ones(len(nodes)) * 1e-4; Vth = 0.3
def fet_Ic(Va, Vb, K=K):
    Ic = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ic[k] += K[n] * ((Va[i] - Vth) * Vb[j] - Vb[j]**2 / 2)
    return Ic
# encode x on gates (offset by Vth), z on drains (small); subtract z-only reference
x = rng.uniform(0, 1, N); z = rng.uniform(0, 1, N); s = 0.05     # s = drain scale (V)
Ic = fet_Ic(Vth + x, s*z) - fet_Ic(Vth + 0*x, s*z)              # reference column/cycle
ideal = np.array([sum(x[i]*z[j] for i, j, kk in nodes if kk == k) for k in range(N)])
print("\nFET tri-grid output  :", np.round(Ic / (1e-4*s), 4))
print("sum_{i-j=k-2} x_i z_j:", np.round(ideal, 4))
full = np.correlate(x, z, mode="full")           # lags -(N-1)..(N-1)
print("np.correlate lags -2..2:", np.round(full[N-1-2:N-1+3], 4))

# ---------- figure: lattice with indices ----------------------------------------
fig, ax = plt.subplots(figsize=(6, 5.5))
pos = lambda i, j: (i + 0.5*j - 0.5*0, j*np.sqrt(3)/2)  # a_i crosses b_j
# draw each family as segments through its nodes
for i in range(N):
    p = np.array([pos(i, j) for j in range(N)]); ax.plot(*p.T, 'r-', lw=1.5, alpha=.6)
for j in range(N):
    p = np.array([pos(i, j) for i in range(N)]); ax.plot(*p.T, 'y-', lw=3, alpha=.6)
for k in range(N):
    p = np.array([pos(i, j) for i, j, kk in nodes if kk == k]); ax.plot(*p.T, 'g-', lw=1.5, alpha=.7)
for i in range(N):
    for j in range(N):
        tri = 0 <= i - j + 2 < N
        ax.plot(*pos(i, j), 'ko' if tri else 'wo', mec='k', ms=7)
        ax.annotate(f"{i}{j}" + (f"|{i-j+2}" if tri else ""), pos(i, j), fontsize=7,
                    xytext=(4, 4), textcoords='offset points')
ax.set_title("Tri-grid: node 'ij|k', k = i - j + 2\n(black = triple point, white = a-b only)")
ax.set_aspect('equal'); ax.axis('off'); plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
