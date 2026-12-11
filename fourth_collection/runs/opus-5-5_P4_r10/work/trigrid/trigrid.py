"""Tri-grid crossbar: Richard's 3-family lattice.
Lines: a_i (red, down-right), b_j (yellow, horizontal), c_k (green, up-right).
Triple junction (i,j) carries c-line k = i - j + 2  (matches the labels in the sketch)."""
import numpy as np, matplotlib.pyplot as plt
N, OFF = 5, 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("triple junctions:", len(nodes))          # expect 19 (hexagon)

rng = np.random.default_rng(1)
x = rng.normal(size=N)   # drive on a-lines (dynamic input #1)
u = rng.normal(size=N)   # drive on c-lines = gates (dynamic input #2)
W = np.ones((N, N))      # stored weights at the junctions

def trigrid(x, u, W):
    """Gated device: I = W_ij * u_k * x_i flows into virtual-ground b_j."""
    I = np.zeros(N)
    for i, j, k in nodes: I[j] += W[i, j] * u[k] * x[i]
    return I

# 1) uniform weights -> b-lines read the central 5 lags of the cross-correlation of x and u
full = np.correlate(x, u, mode="full")            # 9 lags, lag 0 at index N-1
print("tri-grid b-currents :", np.round(trigrid(x, u, W), 4))
print("np.correlate (lags -2..2):", np.round(full[N-1-2:N-1+3][::-1], 4))

# 2) rhombus region (all 25 a-c pairs) -> 9 b-lines -> full linear convolution = polynomial product
def rhombus(x, u):
    I = np.zeros(2*N - 1)
    for i in range(N):
        for k in range(N): I[i + k] += x[i] * u[k]  # b-index = i + k (anti-diagonal orientation)
    return I
print("rhombus == polynomial product:", np.allclose(rhombus(x, u), np.convolve(x, u)))

# 3) torus (wrap-around lines) -> Latin square of Z_N -> circular convolution, diagonalised by the DFT
def torus(x, u):
    I = np.zeros(N)
    for i in range(N):
        for j in range(N): I[j] += x[i] * u[(i - j) % N]
    return I
print("torus == circular correlation via DFT (X * conj(U)):",
      np.allclose(np.fft.fft(torus(x, u)), np.fft.fft(x) * np.conj(np.fft.fft(u))))

# 4) Effective matrix the b-lines "see": W ∘ Toeplitz(u)  (u rewrites the diagonals on the fly)
Weff = np.zeros((N, N))
for i, j, k in nodes: Weff[j, i] = W[i, j] * u[k]
print("effective matrix (rows=b_j, cols=a_i) — constant along diagonals:\n", np.round(Weff, 2))

# 5) realistic-ish device: MOSFET-like triode  I = beta*(Vg - Vt)*Vds - beta*Vds^2/2
beta, Vt = 1.0, 0.3
def triode(x, u, vscale=0.05):
    I = np.zeros(N)
    for i, j, k in nodes:
        Vds = vscale * x[i]; Vg = Vt + 1.0 + 0.5 * u[k]   # bias so gate stays on
        I[j] += beta * ((Vg - Vt) * Vds - Vds**2 / 2)
    return I
ref = triode(x, np.zeros(N))            # differential reference column cancels the offset term
est = (triode(x, u) - ref) / (0.5 * 0.05)
print("triode-model correlation:", np.round(est, 4), " ideal:", np.round(trigrid(x, u, W), 4))

# ---- figure ----
h = np.sqrt(3) / 2
pos = lambda i, j: (i - 0.5 * j, j * h)
fig, ax = plt.subplots(figsize=(8, 7))
for j in range(N):  ax.plot([-3.2, 5.2], [j*h]*2, color="gold", lw=3, alpha=.6)
for i in range(N):  ax.plot(*zip(pos(i, N-0.3), pos(i, -0.7)), color="crimson", lw=3, alpha=.5)
for k in range(N):
    i0 = k - OFF; ax.plot(*zip(pos(i0 - 0.7, -0.7), pos(i0 + N - 0.3, N - 0.3)), color="limegreen", lw=3, alpha=.5)
for i in range(N):
    for j in range(N):
        tri = 0 <= i - j + OFF < N
        X, Y = pos(i, j)
        ax.plot(X, Y, "o", ms=16 if tri else 9, color="indigo" if tri else "lightgray", zorder=3)
        ax.text(X, Y, f"{i}{j}" + (f"\nk={i-j+OFF}" if tri else ""), color="white" if tri else "k",
                ha="center", va="center", fontsize=6, zorder=4)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Richard's tri-grid: 19 triple junctions (purple), 6 a–b-only corners (gray)\n"
             "green c-line k runs along the matrix diagonal i − j = k − 2  →  Toeplitz / convolution")
plt.savefig("trigrid_lattice.png", dpi=150, bbox_inches="tight")
