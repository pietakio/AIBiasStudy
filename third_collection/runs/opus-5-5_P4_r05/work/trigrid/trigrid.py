import numpy as np, sympy as sp, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
N = 5
# From the drawing: red line a0 holds R00..R04, yellow b0 holds R00..R40,
# green c0 runs R02-R13-R24, c2 is the main diagonal R00..R44  =>  c = a - b + 2
cidx = lambda a, b: a - b + 2
hexa = [(a, b) for a in range(N) for b in range(N) if 0 <= cidx(a, b) < N]
print("triple points inside hexagon:", len(hexa), " (corners on only 2 lines:",
      [f"R{a}{b}" for a in range(N) for b in range(N) if not 0 <= cidx(a,b) < N], ")")

# 1) Passive case: Y of three memristors at a triple point -> pure pairwise (delta) couplings
Ga, Gb, Gc, Va, Vb, Vc, Vn = sp.symbols("G_a G_b G_c V_a V_b V_c V_n")
vn = sp.solve(Ga*(Va-Vn)+Gb*(Vb-Vn)+Gc*(Vc-Vn), Vn)[0]
Ia = sp.simplify(Ga*(Va-vn)); S = Ga+Gb+Gc
print("I_a from Y-junction equals delta form:",
      sp.simplify(Ia - (Ga*Gb/S*(Va-Vb) + Ga*Gc/S*(Va-Vc))) == 0)

# 2) Gated case (memtransistor in triode): I_ab = W_ab * z_c * (x_a - 0), b lines at virtual ground
rng = np.random.default_rng(1)
x, z = rng.normal(size=N), rng.normal(size=N)
W = np.ones((N, N))
y = np.zeros(N)
for a, b in hexa: y[b] += W[a, b] * z[cidx(a, b)] * x[a]
print("read b lines  :", np.round(y, 4))
print("np.correlate  :", np.round(np.correlate(x, z, "same"), 4))
# rotate roles: drive b, gate c, read a -> the transpose = convolution (backprop through the layer)
xa = np.zeros(N)
for a, b in hexa: xa[a] += z[cidx(a, b)] * y[b]
print("read a lines  :", np.round(xa, 4))
print("np.convolve   :", np.round(np.convolve(y, z, "same"), 4))

# 3) General W: array = sum_k z_k * M_k  (live mixture of 5 stored diagonal matrices)
W = rng.normal(size=(N, N))
Mk = [np.array([[W[a,b] if cidx(a,b)==k else 0 for a in range(N)] for b in range(N)]) for k in range(N)]
y2 = np.zeros(N)
for a, b in hexa: y2[b] += W[a, b] * z[cidx(a, b)] * x[a]
print("mixture-of-matrices identity holds:", np.allclose(y2, sum(z[k]*Mk[k] for k in range(N)) @ x))

# figure: (a,b) grid coloured by which green line passes through
C = np.full((N, N), np.nan)
for a, b in hexa: C[b, a] = cidx(a, b)
fig, ax = plt.subplots(figsize=(5, 4.5))
ax.imshow(C, cmap="viridis", origin="lower")
for a in range(N):
    for b in range(N):
        ax.text(a, b, f"R{a}{b}\n" + (f"c{cidx(a,b)}" if 0 <= cidx(a,b) < N else "2 lines"),
                ha="center", va="center", fontsize=7, color="w" if 0<=cidx(a,b)<N else "k")
ax.set_xlabel("a line (red)"); ax.set_ylabel("b line (yellow)")
ax.set_title("Rachel's hexagon = a banded Toeplitz matrix\n(green lines are its diagonals)")
plt.tight_layout(); plt.savefig("trigrid_band.png", dpi=150)
