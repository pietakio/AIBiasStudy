"""
Tri-grid (3-layer triangular crossbar) demos.

Geometry: a-lines i=0..N-1, c-lines k=0..N-1, b-lines j=0..2N-2.
Concurrency (planar triangular grid): a_i, c_k, b_j meet iff j = i + k.

Demo 1 (Option B, gated nodes): memtransistor at each node, c gates a->b.
    I_b[j] = sum_{i+k=j} g[i,k] * x[i] * z[k]   -> weighted convolution.
    Check against np.convolve for g = all-ones, and a weighted case.

Demo 2 (Option A, delta-of-resistors nodes): full nodal analysis with
    finite TIA input resistance. Show crosstalk when c-lines float vs
    the clean I_b = A x when c-lines are held at (virtual) ground.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5
J = 2 * N - 1  # number of b-lines

# ---------------- Demo 1: trilinear / convolution mode ----------------
x = rng.uniform(-1, 1, N)          # voltages on a-lines
z = rng.uniform(0.2, 1.0, N)       # gate drive on c-lines (conductance scale)
g = np.ones((N, N))                # programmed weights at nodes

def trigrid_gated(x, z, g):
    I = np.zeros(J)
    for i in range(N):
        for k in range(N):
            I[i + k] += g[i, k] * x[i] * z[k]
    return I

I_uniform = trigrid_gated(x, z, np.ones((N, N)))
conv_ref  = np.convolve(x, z)
err1 = np.max(np.abs(I_uniform - conv_ref))
print(f"[Demo 1a] uniform-weight tri-grid vs np.convolve: max err = {err1:.2e}")

gw = rng.uniform(0.5, 1.5, (N, N))  # programmable weighted convolution
I_weighted = trigrid_gated(x, z, gw)
ref_weighted = np.array([sum(gw[i, j - i] * x[i] * z[j - i]
                             for i in range(max(0, j - N + 1), min(N, j + 1)))
                         for j in range(J)])
err1b = np.max(np.abs(I_weighted - ref_weighted))
print(f"[Demo 1b] weighted bilinear contraction self-check: max err = {err1b:.2e}")

# ---------------- Demo 2: linear delta-node mode, nodal analysis -------
# Devices: at node (i,k) on b-line j=i+k:  G_ab[i,j], G_cb[k,j], G_ac[i,k]
G_ab = rng.uniform(0.1, 1.0, (N, J)) * 1e-4   # siemens (100 uS scale)
G_cb = rng.uniform(0.1, 1.0, (N, J)) * 1e-4
G_ac = rng.uniform(0.1, 1.0, (N, N)) * 1e-4
mask = np.zeros((N, N), bool)                 # which (i,k) nodes exist: all
mask[:, :] = True

Va = rng.uniform(-0.5, 0.5, N)                # driven ideally
R_tia = 100.0                                 # TIA input resistance (ohms)
g_tia = 1.0 / R_tia

def solve(c_grounded: bool):
    """Unknowns: Vb (J) and, if floating, Vc (N). a-lines ideal sources."""
    nb, nc = J, (0 if c_grounded else N)
    n = nb + nc
    L = np.zeros((n, n)); s = np.zeros(n)
    # b-line equations
    for j in range(J):
        L[j, j] += g_tia                      # TIA to ground
        for i in range(N):
            k = j - i
            if 0 <= k < N and mask[i, k]:
                L[j, j] += G_ab[i, j]; s[j] += G_ab[i, j] * Va[i]
                L[j, j] += G_cb[k, j]
                if not c_grounded:
                    L[j, nb + k] -= G_cb[k, j]
    # c-line equations (floating case)
    if not c_grounded:
        for k in range(N):
            r = nb + k
            for i in range(N):
                if mask[i, k]:
                    j = i + k
                    L[r, r] += G_ac[i, k]; s[r] += G_ac[i, k] * Va[i]
                    L[r, r] += G_cb[k, j]; L[r, j] -= G_cb[k, j]
    V = np.linalg.solve(L, s)
    Vb = V[:nb]
    return g_tia * Vb                          # current measured by TIAs

I_ideal    = np.array([sum(G_ab[i, j] * Va[i]
                       for i in range(N) if 0 <= j - i < N) for j in range(J)])
I_grounded = solve(c_grounded=True)
I_floating = solve(c_grounded=False)

def relerr(I): return np.linalg.norm(I - I_ideal) / np.linalg.norm(I_ideal)
print(f"[Demo 2] rel. error vs ideal Ax:  c grounded = {relerr(I_grounded):.3%}, "
      f"c floating = {relerr(I_floating):.3%}")

# ---------------- Figure ----------------
fig, axes = plt.subplots(1, 3, figsize=(14, 4))

ax = axes[0]
w = 0.4; jj = np.arange(J)
ax.bar(jj - w/2, I_uniform, w, label="tri-grid output $I_{b_j}$", color="#7bc47f")
ax.bar(jj + w/2, conv_ref,  w, label="np.convolve(x, z)", color="#f28e8e")
ax.set_title("Gated tri-grid = convolution\n(max err %.1e)" % err1)
ax.set_xlabel("b-line index j"); ax.legend(fontsize=8)

ax = axes[1]
node_j = np.add.outer(np.arange(N), np.arange(N))
im = ax.imshow(node_j, cmap="viridis", origin="lower")
for i in range(N):
    for k in range(N):
        ax.text(k, i, f"$b_{{{i+k}}}$", ha="center", va="center",
                color="w", fontsize=8)
ax.set_xlabel("c-line k"); ax.set_ylabel("a-line i")
ax.set_title("Which output each node feeds:\nanti-diagonals $i{+}k{=}j$ (= convolution)")

ax = axes[2]
w = 0.27
ax.bar(jj - w, I_ideal,    w, label="ideal $Ax$", color="#888")
ax.bar(jj,     I_grounded, w, label="c-lines grounded", color="#7bc47f")
ax.bar(jj + w, I_floating, w, label="c-lines floating", color="#f2b36e")
ax.set_title("Linear mode: sneak paths via c-layer\n(grounding c decouples it)")
ax.set_xlabel("b-line index j"); ax.set_ylabel("TIA current (A)"); ax.legend(fontsize=8)

fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=150)
print("saved trigrid_demo.png")
