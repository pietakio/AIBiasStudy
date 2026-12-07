"""Nodal-analysis simulation of Rachel's triangular (3-wire-family) memristor grid.

Geometry: N x N lattice nodes (i,j). Three wire families:
  a_i : passes nodes (i, j=0..N-1)      -> driven with voltage x_i at the j=0 end
  b_j : passes nodes (i=0..N-1, j)      -> driven with voltage y_j at the i=0 end
  c_k : passes nodes with i+j == k      -> held at virtual ground (TIA) at max-i end
Each node carries up to three two-terminal devices between the wire layers:
  G_ab(i,j), G_ac(i,j), G_bc(i,j).
Wires are chains of segments with resistance r_w between consecutive nodes.

Ideal prediction (perfect wires, ideal sources):
  I_c[k] = sum_i G_ac[i, k-i] * x_i  +  sum_j G_bc[k-j, j] * y_j   (= A x + B y)
"""
import numpy as np

rng = np.random.default_rng(7)

def build_and_solve(N, G_ab, G_ac, G_bc, x, y, r_w):
    """Full Laplacian solve. Returns measured TIA currents on the 2N-1 c-lines."""
    idx = {}
    def tid(layer, i, j):
        key = (layer, i, j)
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]

    edges = []  # (t1, t2, conductance)
    g_w = 1.0 / r_w

    # wire segments
    for i in range(N):
        for j in range(N - 1):
            edges.append((tid('a', i, j), tid('a', i, j + 1), g_w))   # a_i chain
            edges.append((tid('b', j, i), tid('b', j + 1, i), g_w))   # b_i chain (reuse loop)
    for k in range(2 * N - 1):
        pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
        for p, q in zip(pts[:-1], pts[1:]):
            edges.append((tid('c', *p), tid('c', *q), g_w))

    # devices
    for i in range(N):
        for j in range(N):
            edges.append((tid('a', i, j), tid('b', i, j), G_ab[i, j]))
            edges.append((tid('a', i, j), tid('c', i, j), G_ac[i, j]))
            edges.append((tid('b', i, j), tid('c', i, j), G_bc[i, j]))

    n = len(idx)
    L = np.zeros((n, n))
    for t1, t2, g in edges:
        L[t1, t1] += g; L[t2, t2] += g
        L[t1, t2] -= g; L[t2, t1] -= g

    # boundary conditions
    fixed = {}
    for i in range(N):
        fixed[tid('a', i, 0)] = x[i]          # source end of a_i
        fixed[tid('b', 0, i)] = y[i]          # source end of b_i
    read_terms = []
    for k in range(2 * N - 1):
        i_max = min(k, N - 1)                 # max-i node on c_k
        t = tid('c', i_max, k - i_max)
        fixed[t] = 0.0                        # virtual ground
        read_terms.append(t)

    fmask = np.zeros(n, bool)
    V = np.zeros(n)
    for t, v in fixed.items():
        fmask[t] = True; V[t] = v
    u = ~fmask
    V[u] = np.linalg.solve(L[np.ix_(u, u)], -L[np.ix_(u, fmask)] @ V[fmask])
    inj = L @ V                               # external current injected at each terminal
    return np.array([-inj[t] for t in read_terms])   # current flowing INTO each TIA


def ideal(N, G_ac, G_bc, x, y):
    I = np.zeros(2 * N - 1)
    for k in range(2 * N - 1):
        for i in range(N):
            j = k - i
            if 0 <= j < N:
                I[k] += G_ac[i, j] * x[i] + G_bc[i, j] * y[j]
    return I


N = 5
mS = 1e-3
# random programmed conductances 0.1..1 mS (device R = 1..10 kOhm)
G_ab = rng.uniform(0.1, 1.0, (N, N)) * mS
G_ac = rng.uniform(0.1, 1.0, (N, N)) * mS
G_bc = rng.uniform(0.1, 1.0, (N, N)) * mS
x = rng.uniform(-0.2, 0.2, N)
y = rng.uniform(-0.2, 0.2, N)

I_id = ideal(N, G_ac, G_bc, x, y)
print("=== z = A x + B y  (random weights), error vs wire segment resistance ===")
for r_w in [1e-3, 0.1, 1.0, 10.0, 100.0]:
    I = build_and_solve(N, G_ab, G_ac, G_bc, x, y, r_w)
    err = np.linalg.norm(I - I_id) / np.linalg.norm(I_id)
    print(f"  r_wire = {r_w:7.3f} ohm   rel. error = {err:.2%}")

# --- convolution demo: program G_ac anti-diagonals constant -> Toeplitz A ---
h = np.array([0.1, 0.4, 1.0, 0.4, 0.1]) * mS          # kernel along j (= k - i)
G_ac_conv = np.tile(h, (N, 1))                         # G_ac[i,j] = h[j]
G_zero = np.full((N, N), 1e-9)                         # b-c devices "off"
x_sig = np.array([0.0, 0.2, 0.2, -0.1, 0.0])           # input signal (V)
I_conv = build_and_solve(N, G_ab, G_ac_conv, G_zero, x_sig, np.zeros(N), 1.0)
conv_ref = np.convolve(h, x_sig)
print("\n=== convolution demo: c-line currents vs numpy.convolve(h, x) ===")
print("  tri-grid (uA):", np.array2string(I_conv * 1e6, precision=2))
print("  np.conv  (uA):", np.array2string(conv_ref * 1e6, precision=2))
print(f"  rel. error = {np.linalg.norm(I_conv-conv_ref)/np.linalg.norm(conv_ref):.2%}")

# --- plot ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
I_r1 = build_and_solve(N, G_ab, G_ac, G_bc, x, y, 1.0)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
k = np.arange(2 * N - 1)
ax[0].bar(k - 0.17, I_id * 1e6, 0.34, label="ideal  Ax+By")
ax[0].bar(k + 0.17, I_r1 * 1e6, 0.34, label="nodal solve (r$_w$=1$\\Omega$)")
ax[0].set(title="Fused op  z = Ax + By", xlabel="c-line k", ylabel="I  ($\\mu$A)")
ax[0].legend(fontsize=8)
ax[1].bar(k - 0.17, conv_ref * 1e6, 0.34, label="np.convolve(h,x)")
ax[1].bar(k + 0.17, I_conv * 1e6, 0.34, label="tri-grid output")
ax[1].set(title="Native convolution  z = h * x", xlabel="c-line k", ylabel="I  ($\\mu$A)")
ax[1].legend(fontsize=8)
fig.suptitle("Triangular memristor grid — nodal-analysis verification", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("\nplot saved -> trigrid_results.png")
