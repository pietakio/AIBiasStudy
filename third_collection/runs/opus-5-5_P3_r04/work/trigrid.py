"""
Tri-grid (triangular-lattice) memristive array: two device models.

Lines: a_i (red), b_j (yellow, horizontal), c_k (green). In a triangular lattice
every node lies on exactly one line of each family, and the third index is fixed
by the other two:  k = i - j + offset.  (Axial coordinates on a hex lattice.)

Model A: passive 2-terminal devices. Each node = internal node joined to a_i, b_j, c_k
         by three conductances (a "star"). Solve Kirchhoff exactly.
Model B: gated 3-terminal device (memtransistor-like). Line c gates the a-b channel:
         I = W_ij * V_c * (V_a - V_b)   (idealised triode-region behaviour)
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N = 5
off = N // 2
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"N={N} lines per family -> {len(nodes)} triple nodes (hexagon)")

# ---------------- Model A: passive star nodes, exact nodal analysis ----------------
M = len(nodes)
g = rng.uniform(0.1, 1.0, size=(M, 3))   # conductances to a, b, c lines

def terminal_currents(Va, Vb, Vc):
    """Lines are held at given voltages; return current flowing INTO each line."""
    V = [Va, Vb, Vc]
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        idx = (i, j, k)
        # internal node voltage = conductance-weighted mean (KCL at the star centre)
        vs = np.array([V[f][idx[f]] for f in range(3)])
        vn = (g[n] @ vs) / g[n].sum()
        for f, I in enumerate((Ia, Ib, Ic)):
            I[idx[f]] += g[n, f] * (vn - vs[f])
    return np.concatenate([Ia, Ib, Ic])

# Build the 3N x 3N transfer matrix column by column
L = np.column_stack([terminal_currents(*np.split(e, 3)) for e in np.eye(3 * N)])
print("Model A: matrix symmetric?          ", np.allclose(L, L.T))
print("Model A: rows sum to zero (Laplacian)?", np.allclose(L.sum(1), 0))
x, y = rng.normal(size=3 * N), rng.normal(size=3 * N)
sup = np.allclose(terminal_currents(*np.split(x + 2 * y, 3)),
                  terminal_currents(*np.split(x, 3)) + 2 * terminal_currents(*np.split(y, 3)))
print("Model A: superposition holds (purely linear)?", sup)
print("Model A: diagonal block structure (a-a, b-b, c-c couplings are zero off-diagonal?):")
for name, s in zip("abc", range(3)):
    blk = L[s*N:(s+1)*N, s*N:(s+1)*N]
    print(f"   {name}-{name} block off-diagonal max |.| = {np.abs(blk - np.diag(np.diag(blk))).max():.3f}")

# ---------------- Model B: gated (multiplicative) nodes ----------------
def gated_readout(W, xa, zc):
    """b-lines at virtual ground; I_bj = sum_i W_ij * z_{i-j+off} * x_i."""
    yb = np.zeros(N)
    for (i, j, k) in nodes:
        yb[j] += W[i, j] * zc[k] * xa[i]
    return yb

xa, zc = rng.normal(size=N), rng.normal(size=N)
W1 = np.ones((N, N))
yb = gated_readout(W1, xa, zc)
# reference: y_j = sum_i x_i z_{i-j+off}  -> a cross-correlation
ref = np.array([sum(xa[i] * zc[i - j + off] for i in range(N) if 0 <= i - j + off < N)
                for j in range(N)])
print("\nModel B (W=1) equals cross-correlation of x and z?", np.allclose(yb, ref))
print("Model B: bilinear? f(2x,z)=2f, f(x,2z)=2f, but f(x+x',z+z') != f(x,z)+f(x',z'):",
      np.allclose(gated_readout(W1, 2*xa, zc), 2*yb),
      np.allclose(gated_readout(W1, xa, 2*zc), 2*yb),
      not np.allclose(gated_readout(W1, xa + xa, zc + zc), 2*yb))

# ---------------- Figure ----------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.8))
pos = lambda i, j: (i - 0.5 * j, j * np.sqrt(3) / 2)   # equilateral lattice
for i in range(N):
    p = [pos(i, j) for j in (-1.0, N)]; ax[0].plot(*zip(*p), color="#e74c3c", lw=2)
for j in range(N):
    p = [pos(i, j) for i in (-2.5, N + 0.5)]; ax[0].plot(*zip(*p), color="#f1c40f", lw=2)
for k in range(N):
    p = [pos(k - off + j, j) for j in (-1.0, N)]; ax[0].plot(*zip(*p), color="#2ecc71", lw=2)
for (i, j, k) in nodes:
    ax[0].plot(*pos(i, j), "ko", ms=7)
ax[0].set_title(f"Tri-grid: {len(nodes)} triple nodes, k = i - j + {off}")
ax[0].set_aspect("equal"); ax[0].axis("off")

im = ax[1].imshow(L, cmap="RdBu_r", vmin=-np.abs(L).max(), vmax=np.abs(L).max())
for s in (N, 2 * N):
    ax[1].axhline(s - .5, color="k", lw=.8); ax[1].axvline(s - .5, color="k", lw=.8)
ax[1].set_xticks([N/2-.5, 1.5*N-.5, 2.5*N-.5], ["a", "b", "c"])
ax[1].set_yticks([N/2-.5, 1.5*N-.5, 2.5*N-.5], ["a", "b", "c"])
ax[1].set_title("Model A (passive): I = L V\nsymmetric 3-block Laplacian, purely linear")
plt.colorbar(im, ax=ax[1], fraction=.046)

ax[2].plot(range(N), ref, "o-", label="cross-correlation (numpy reference)")
ax[2].plot(range(N), yb, "x--", ms=12, label="gated tri-grid output on b-lines")
ax[2].set_xlabel("b-line index j"); ax[2].set_ylabel("output current (a.u.)")
ax[2].set_title("Model B (gated nodes, W=1):\nthe geometry computes a correlation")
ax[2].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
