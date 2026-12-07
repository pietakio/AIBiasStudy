"""Tri-grid memristor crossbar: geometry + circuit checks.
Wires: a_i (red), b_j (yellow), c_k (green), N=5 each.
From the sketch: c_k passes through node R_ij when k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; m = (N-1)//2

# ---------- geometry ----------
triple = [(i, j, i-j+m) for i in range(N) for j in range(N) if 0 <= i-j+m < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i-j+m < N]
print("triple points:", len(triple), " ab-only crossings:", len(ab_only), ab_only)
# cube-slice check: with j'=N-1-j, k'=N-1-k  ->  i + j' + k' = const
print("i + j' + k' values:", {i+(N-1-j)+(N-1-k) for i,j,k in triple})
cube_slice = [(x,y,z) for x in range(N) for y in range(N) for z in range(N) if x+y+z == 3*m]
print("points of 5x5x5 cube on its central diagonal plane:", len(cube_slice))

# ---------- Model 1: two-terminal memristors between every pair of wires at each crossing ----------
Gab = rng.uniform(0.1, 1, (N, N))                 # all 25 a-b crossings
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))    # only exist at triple points
for i, j, k in triple:
    Gac[i, k] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
print("\nGac sparsity (banded):\n", (Gac > 0).astype(int))

# full nodal analysis: wires ordered [a | b | c]; Laplacian L, I = L V
W = np.block([[np.zeros((N,N)), Gab, Gac],
              [Gab.T, np.zeros((N,N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N,N))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0,N), slice(N,2*N), slice(2*N,3*N)
Va = rng.normal(size=N)

# Mode 1: drive a, clamp b and c at virtual ground
V = np.zeros(3*N); V[A] = Va
I = L @ V
print("\nMode 1 (b,c clamped): I_b = Gab^T Va ?", np.allclose(-I[B], Gab.T @ Va),
      "| I_c = Gac^T Va ?", np.allclose(-I[C], Gac.T @ Va))

# Mode 2: drive a, FLOAT b (no net current), read c at virtual ground
Lbb = L[B, B]; Vb = np.linalg.solve(Lbb, -L[B, A] @ Va)
V = np.zeros(3*N); V[A] = Va; V[B] = Vb
Ic = -(L @ V)[C]
D = Gab.sum(0) + Gbc.sum(1)
pred = (Gac.T + Gbc.T @ np.diag(1/D) @ Gab.T) @ Va
print("Mode 2 (b floating): I_c = (Gac^T + Gbc^T D^-1 Gab^T) Va ?", np.allclose(Ic, pred))
print("   floating V_b is a weighted average of neighbours:", np.allclose(Vb, (Gab.T @ Va)/D))

# ---------- Model 2: three-terminal (gated) device at each triple point ----------
# I_b[j] = sum_i g_ij * Va[i] * Vc[k(i,j)]   (channel conductance proportional to gate voltage)
g = rng.uniform(0.1, 1, (N, N)); Vc = rng.normal(size=N)
def gated(g, Va, Vc):
    Ib = np.zeros(N)
    for i, j, k in triple: Ib[j] += g[i, j]*Va[i]*Vc[k]
    return Ib
Ib = gated(np.ones((N,N)), Va, Vc)
conv = np.convolve(Va, Vc[::-1])          # full length 2N-1
print("\nModel 2, uniform g: I_b == central part of conv(Va, reversed Vc)?",
      np.allclose(Ib, conv[m:m+N]))
# polynomial multiplication demo (relabel c -> reversed)
p = np.array([1,2,0,0,0.]); q = np.array([0,0,1,3,0.])   # (1+2x) * (x^2+3x^3)
print("   poly demo: grid ->", gated(np.ones((N,N)), p, q[::-1]), " numpy ->", np.convolve(p,q)[m:m+N])
# bilinearity: doubling either input doubles output; output is NOT linear map of Va alone
print("   bilinear:", np.allclose(gated(g, 2*Va, Vc), 2*gated(g, Va, Vc)), np.allclose(gated(g, Va, 3*Vc), 3*gated(g, Va, Vc)))
print("   free parameters: 2-terminal crossbar", N*N, "| tri-grid delta model", len(ab_only)+3*len(triple), "| full 3-tensor", N**3)

# ---------- figure ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
h = np.sqrt(3)/2; pos = lambda i, j: (i - j/2, j*h)
a0 = ax[0]
for j in range(N):
    a0.plot([pos(0,j)[0]-.6 if j<=m else pos(j-m,j)[0]-.6, 4.6], [j*h]*2, color="gold", lw=3, zorder=1)
    a0.text(4.75, j*h, f"$b_{j}$", va="center")
for i in range(N):
    (x0,y0),(x1,y1) = pos(i,N-1), pos(i,0); dx,dy=(x1-x0),(y1-y0)
    a0.plot([x0-.2*dx,x1+.12*dx],[y0-.2*dy,y1+.12*dy], color="tomato", lw=3, zorder=1); a0.text(x0-.27*dx-.1,y0-.27*dy,f"$a_{i}$")
for k in range(N):
    pts=[pos(i,j) for i,j,kk in triple if kk==k]; (x0,y0),(x1,y1)=pts[0],pts[-1]; d=np.array([.5,h])
    a0.plot([x0-.7*d[0],x1+.7*d[0]],[y0-.7*d[1],y1+.7*d[1]], color="limegreen", lw=3, zorder=1); a0.text(x0-.95*d[0]-.1,y0-.95*d[1]-.1,f"$c_{k}$")
for i,j,k in triple:
    a0.scatter(*pos(i,j), s=330, c="k", zorder=3); a0.text(*pos(i,j), f"{i}{j}{k}", color="w", ha="center", va="center", fontsize=7.5, zorder=4)
for i,j in ab_only:
    a0.scatter(*pos(i,j), s=330, c="w", edgecolors="k", zorder=3); a0.text(*pos(i,j), f"{i}{j}", ha="center", va="center", fontsize=7.5, zorder=4)
a0.set_title("Tri-grid nodes labelled (i j k),  k = i − j + 2\n19 triple points (black), 6 a–b-only crossings (white)"); a0.set_aspect("equal"); a0.axis("off")
ax[1].imshow(np.hstack([(Gab>0), np.zeros((N,1)), (Gac>0), np.zeros((N,1)), (Gbc>0)]), cmap="Purples", vmin=0, vmax=1.3)
ax[1].set_xticks([2,8,14]); ax[1].set_xticklabels(["$G_{ab}$ (full)", "$G_{ac}$ (banded)", "$G_{bc}$ (banded)"]); ax[1].set_yticks([])
ax[1].set_title("Which wire pairs actually meet\n(pairwise two-terminal model)")
ax[2].plot(range(N), Ib, "o-", ms=11, label="tri-grid currents $I_b$ (gated model)")
ax[2].plot(range(-m, N+m), conv, "k--x", label="np.convolve($V_a$, reversed $V_c$)")
ax[2].axvspan(-.3, N-.7, color="gold", alpha=.2); ax[2].legend(fontsize=8); ax[2].set_xlabel("output index")
ax[2].set_title("Uniform 3-terminal devices:\nthe grid convolves two signals")
plt.tight_layout(); plt.savefig("trigrid_overview.png", dpi=130)
print("saved trigrid_overview.png")
