"""Tri-grid (triangular-lattice) crossbar: connectivity, passive-network and bilinear-device models."""
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
n = 5; off = (n-1)//2                     # 5 lines per family, offset 2
# Index convention read from the sketch: R_ij at a_i x b_j; c-line k = i - j + off
J = [(i, j, i-j+off) for i in range(n) for j in range(n) if 0 <= i-j+off < n]
print("triple junctions:", len(J), " (hexagonal number 3m^2-3m+1, m=3 ->", 3*9-9+1, ")")
corner = [(i,j) for i in range(n) for j in range(n) if not 0 <= i-j+off < n]
print("a-b crossings with no c-line (sketch corners):", corner)

# ---------- 1. Passive linear model: each junction = three 2-terminal conductances (Delta)
N = 3*n; idx = lambda f, m: f*n+m          # node numbering a:0..4, b:5..9, c:10..14
L = np.zeros((N, N)); G = {}
for (i,j,k) in J:
    for (p,q) in [(idx(0,i),idx(1,j)), (idx(1,j),idx(2,k)), (idx(0,i),idx(2,k))]:
        g = rng.uniform(1e-6, 1e-4); L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
print("\nPassive network: terminal currents I = L V, L symmetric:", np.allclose(L, L.T),
      " rows sum to 0:", np.allclose(L.sum(1), 0),
      " min eig >= 0:", np.linalg.eigvalsh(L).min() > -1e-15)
# Drive a, hold b and c at virtual ground -> two banded MVMs, nothing bilinear
Va = rng.normal(size=n); V = np.r_[Va, np.zeros(2*n)]
I = L @ V
print("I_b depends linearly on V_a only; superposition holds:",
      np.allclose(L @ (2*V), 2*I))

# ---------- 1b. Y (star) junction with floating centre node == Delta via Y-Delta transform
ga, gb, gc = rng.uniform(1e-6,1e-4,3); S = ga+gb+gc
Ly = np.zeros((4,4))
for t,g in enumerate([ga,gb,gc]):
    Ly[t,t]+=g; Ly[3,3]+=g; Ly[t,3]-=g; Ly[3,t]-=g
schur = Ly[:3,:3] - np.outer(Ly[:3,3], Ly[3,:3])/Ly[3,3]   # eliminate centre node (Kron reduction)
Gd = np.array([[0, ga*gb, ga*gc],[ga*gb,0,gb*gc],[ga*gc,gb*gc,0]])/S
Ld = np.diag(Gd.sum(1)) - Gd
print("Y junction == Delta junction (Kron reduction):", np.allclose(schur, Ld))

# ---------- 2. Three-terminal (gate-tunable) junction: I_{a<-b} = beta*(Vc - VT)*Vb  (triode)
beta, VT = 1e-4, 0.0
x = rng.normal(size=n)      # signal on b-lines (drain/source)
h = rng.normal(size=n)      # kernel on c-lines (gates), taps k=0..4
Ia = np.zeros(n)
for (i,j,k) in J: Ia[i] += beta*(h[k]-VT)*x[j]
conv_same = np.convolve(x, h, mode="full")[off:off+n]        # 'same' conv, zero-padded
print("\nBilinear array output == 5-tap 'same' convolution x*h:", np.allclose(Ia, beta*conv_same))
# equivalently a Toeplitz MVM whose diagonals are the c-line voltages
T = np.zeros((n,n))
for (i,j,k) in J: T[i,j] = h[k]
print("Equivalent conductance matrix G_ab is Toeplitz:",
      all(np.allclose(np.diag(T, d), np.diag(T, d)[0]) for d in range(-off, off+1)))

# ---------- 3. Same junction set, other contractions (role permutation)
dy = rng.normal(size=n)
dx = np.zeros(n); dh = np.zeros(n)
for (i,j,k) in J: dx[j] += h[k]*dy[i]; dh[k] += x[j]*dy[i]
print("Contract over (a,c) -> b:  equals T^T dy (backprop to input):", np.allclose(dx, T.T@dy))
Xmat = np.zeros((n,n))
for (i,j,k) in J: Xmat[i,k] = x[j]
print("Contract over (a,b) -> c:  equals kernel gradient dL/dh:", np.allclose(dh, Xmat.T@dy))

# ---------- figure (orientation matches the sketch: a down-right, c up-right, b horizontal)
X = lambda i,j: (i - 0.5*j, np.sqrt(3)/2*j)
fig, ax = plt.subplots(figsize=(7,6))
t = np.array([-0.8, n-0.2])
for j in range(n): ax.plot([-3, n+0.5], [np.sqrt(3)/2*j]*2, color="gold", lw=2, zorder=0)
for i in range(n): ax.plot(*X(i, t), color="tomato", lw=2, zorder=0)
for k in range(n):
    jj = np.linspace(max(-0.8, -(k-off)-0.8), min(n-0.2, n-1-(k-off)+0.8), 2)
    ax.plot(*X(jj + k - off, jj), color="limegreen", lw=2, zorder=0)
ax.scatter(*np.array([X(i,j) for (i,j,k) in J]).T, s=120, c="k", zorder=3, label="triple junction (a,b,c)")
ax.scatter(*np.array([X(i,j) for (i,j) in corner]).T, s=80, facecolors="w", edgecolors="k", zorder=3, label="a-b crossing only")
for (i,j,k) in J: ax.annotate(f"R{i}{j}|c{k}", X(i,j), xytext=(5,5), textcoords="offset points", fontsize=7)
for (i,j) in corner: ax.annotate(f"R{i}{j}", X(i,j), xytext=(5,5), textcoords="offset points", fontsize=7, color="gray")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(loc="lower left", fontsize=8, bbox_to_anchor=(0,-0.08))
ax.set_title("Tri-grid connectivity: R_ij at a_i x b_j, c-line k = i - j + 2")
fig.savefig("trigrid_lattice.png", dpi=150, bbox_inches="tight")
print("\nsaved trigrid_lattice.png")
