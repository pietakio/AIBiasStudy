"""
Tri-grid ("triangular crossbar") analog compute fabric — circuit verification.

Three wire families:
  a-lines (index i, 0..N-1)  : driven with input voltages x_i
  b-lines (index j, 0..N-1)  : held at virtual ground, currents I_b read (TIA)
  c-lines (index k = i + j)  : held at virtual ground, currents I_c read (TIA)

Model A ("delta" devices): at lattice point (i,j) we place
  - a memristor U_ij between a_i and b_j        (ordinary crossbar part)
  - a memristor W_ij between a_i and c_{i+j}    (the new diagonal part)

Claim:  I_b[j] = sum_i U_ij x_i          (matrix-vector product)
        I_c[k] = sum_{i+j=k} W_ij x_i    (-> convolution if W_ij = h_j)
        ... SIMULTANEOUSLY, from one voltage drive.

Model B ("Y" devices): one 3-terminal star per lattice node:
  node n_(i,j) connects to a_i via Ga_ij, b_j via Gb_ij, c_{i+j} via Gc_ij.
  Full nodal analysis vs. analytic effective weight
      w_eff = Ga*Gc / (Ga+Gb+Gc)   (divisive normalization!)
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5                      # 5 lines per family, like Richard's drawing
K = 2 * N - 1              # c-lines needed for the FULL convolution (k = 0..8)

x = rng.uniform(-1, 1, N)          # input voltages on a-lines (volts)
h = rng.uniform(0.1, 1.0, N)       # kernel, stored as conductances (mS scale)
M = rng.uniform(0.1, 1.0, (N, N))  # arbitrary matrix on the a-b devices

# ---------- Model A: delta devices, ideal wires + virtual grounds ----------
# Every wire's voltage is known (x on a-lines, 0 on b- and c-lines),
# so each device current is just G * (Va - 0). Sum onto its output wire.
W = np.tile(h, (N, 1))             # W_ij = h_j  (constant along a-direction)

I_b = np.zeros(N)
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_b[j] += M[i, j] * x[i]           # device a_i -- b_j
        I_c[i + j] += W[i, j] * x[i]       # device a_i -- c_{i+j}

matvec_ref = M.T @ x
conv_ref = np.convolve(h, x)       # length 2N-1

print("=== Model A: delta devices ===")
print("I_b  == M^T x        ?", np.allclose(I_b, matvec_ref))
print("I_c  == conv(h, x)   ?", np.allclose(I_c, conv_ref))
print("I_c      :", np.round(I_c, 4))
print("convolve :", np.round(conv_ref, 4))

# Circular convolution: tie c-wires together modulo N (polynomial mult mod x^N - 1)
I_c_cyc = np.zeros(N)
for k in range(K):
    I_c_cyc[k % N] += I_c[k]
circ_ref = np.real(np.fft.ifft(np.fft.fft(h) * np.fft.fft(x)))
print("cyclic tie-off == circular conv ?", np.allclose(I_c_cyc, circ_ref))

# ---------- Model B: Y (star) devices, honest nodal analysis ----------
Ga = rng.uniform(0.1, 1.0, (N, N))
Gb = rng.uniform(0.1, 1.0, (N, N))
Gc = rng.uniform(0.1, 1.0, (N, N))

# Unknowns: internal lattice node voltages v_ij (wires ideal, b/c at 0 V).
# KCL at node: Ga(x_i - v) + Gb(0 - v) + Gc(0 - v) = 0  ->  v = Ga x_i / (Ga+Gb+Gc)
# Verify by building and solving the sparse linear system explicitly.
A_sys = np.zeros((N * N, N * N))
rhs = np.zeros(N * N)
for i in range(N):
    for j in range(N):
        n = i * N + j
        A_sys[n, n] = Ga[i, j] + Gb[i, j] + Gc[i, j]
        rhs[n] = Ga[i, j] * x[i]
v = np.linalg.solve(A_sys, rhs).reshape(N, N)

I_c_Y = np.zeros(K)
I_b_Y = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_c_Y[i + j] += Gc[i, j] * v[i, j]
        I_b_Y[j] += Gb[i, j] * v[i, j]

w_eff_c = Ga * Gc / (Ga + Gb + Gc)       # analytic effective weights
w_eff_b = Ga * Gb / (Ga + Gb + Gc)
I_c_pred = np.zeros(K)
I_b_pred = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_c_pred[i + j] += w_eff_c[i, j] * x[i]
        I_b_pred[j] += w_eff_b[i, j] * x[i]

print("\n=== Model B: Y devices (full nodal analysis) ===")
print("I_c == divisive-normalized weights ?", np.allclose(I_c_Y, I_c_pred))
print("I_b == divisive-normalized weights ?", np.allclose(I_b_Y, I_b_pred))

# ---------- Figure: the tri-grid + the convolution readout ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.5))

u = np.array([1.0, 0.0])                       # b-direction (horizontal)
w = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])  # a-direction step
pos = lambda i, j: i * w + j * u

for i in range(N):   # a-lines (red): constant i, run along u? no—along j
    ax1.plot(*zip(pos(i, -0.7), pos(i, N - 0.3)), color="#e2556a", lw=3, alpha=0.75)
for j in range(N):   # b-lines (gold): constant j, run along w
    ax1.plot(*zip(pos(-0.7, j), pos(N - 0.3, j)), color="#e6c229", lw=3, alpha=0.8)
for k in range(K):   # c-lines (green): i + j = k, direction u - w
    pts = [pos(i, k - i) for i in np.linspace(max(-0.5, k - N + 0.5),
                                              min(N - 0.5, k + 0.5), 2)]
    ax1.plot(*zip(*pts), color="#5cb85c", lw=3, alpha=0.75)
for i in range(N):
    for j in range(N):
        ax1.plot(*pos(i, j), "ko", ms=7)
ax1.set_title("Tri-grid: a-lines (red), b-lines (gold),\n"
              "c-lines (green) sum along $i+j=k$")
ax1.set_aspect("equal"); ax1.axis("off")

kk = np.arange(K)
ax2.bar(kk - 0.18, I_c, 0.36, label=r"analog readout $I_c[k]$", color="#5cb85c")
ax2.bar(kk + 0.18, conv_ref, 0.36, label=r"np.convolve(h, x)", color="#444477")
ax2.set_xlabel("c-line index $k$"); ax2.set_ylabel("current (a.u.)")
ax2.set_title("c-line currents = convolution, exactly")
ax2.legend(); ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=140)
print("\nSaved figure: tri_grid_demo.png")
