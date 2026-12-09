"""Figure: tri-grid geometry + two of its signature computations."""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))

# ---- Panel 1: geometry, with the concurrency constraint i+j=k ----
ax = axes[0]
n = 5
for i in range(n):   # a-lines (one diagonal family)
    ax.plot([i, i + n - 1 + 2], [-1, n], color='crimson', lw=1.5, alpha=0.8)
for j in range(n):   # b-lines (horizontal)
    ax.plot([-1, n + 4], [j, j], color='goldenrod', lw=1.5, alpha=0.9)
# c-lines: anti-diagonals x+? — a_i crosses b_j at x = i + 1 + j? set a_i param: x = i+1+y
# crossing of a_i and b_j: (i+1+j, j). c_k passes through all cells with i+j=k.
for k in range(2 * n - 1):
    # points (i, k-i): x = k+1, y = k-i varies -> vertical? recompute: x = i+1+j = k+1 const!
    ax.plot([k + 1, k + 1], [-1, n], color='seagreen', lw=1.5, alpha=0.8)
for i in range(n):
    for j in range(n):
        ax.plot(i + 1 + j, j, 'ko', ms=5)
ax.annotate('$a_i,\\ b_j,\\ c_{i+j}$ all meet\nat one point', xy=(5, 2), xytext=(7.2, 3.6),
            fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.set_title('Tri-grid: 3rd wire family addresses\nanti-diagonals ($k=i+j$)')
ax.set_xlim(-1.2, 11.5); ax.set_ylim(-1.4, 5.2); ax.axis('off')

# ---- Panel 2: Mode C — floating middle layer creates a matrix-product term ----
na = nb = nc = 5
Gab = rng.uniform(0.1, 1.0, (na, nb))
Gac = rng.uniform(0.1, 1.0, (na, nc))
Gbc = rng.uniform(0.1, 1.0, (nb, nc))
Dc = np.diag(Gac.sum(axis=0) + Gbc.sum(axis=0))
prod = Gbc @ np.linalg.solve(Dc, Gac.T)
ax = axes[1]
im = ax.imshow(prod, cmap='viridis')
plt.colorbar(im, ax=ax, fraction=0.046)
ax.set_title('Mode C: floating $c$ layer adds\n$G_{bc}\\,D^{-1}G_{ac}^{T}$ — a passive\nmatrix product, one shot, no ADCs')
ax.set_xlabel('input line $a_i$'); ax.set_ylabel('output line $b_j$')

# ---- Panel 3: Mode D — convolution by anti-diagonal gating ----
x = rng.uniform(-1, 1, na)
w = rng.uniform(0.1, 1.0, nb)
Gcells = np.tile(w, (na, 1))
y = np.array([np.sum((Gcells * (np.add.outer(np.arange(na), np.arange(nb)) == k)) * x[:, None])
              for k in range(na + nb - 1)])
ref = np.convolve(x, w)
ax = axes[2]
k = np.arange(len(y))
ax.bar(k - 0.18, ref, width=0.36, label='np.convolve(x, w)', color='slateblue')
ax.bar(k + 0.18, y, width=0.36, label='tri-grid, $c_k$ gating', color='orange')
ax.set_title('Mode D: stepping the $c$ lines\nreads out a true convolution')
ax.set_xlabel('output sample $k$ (one per $c$ line)'); ax.set_ylabel('current (a.u.)')
ax.legend(fontsize=9)

plt.tight_layout()
plt.savefig('trigrid_modes.png', dpi=150, bbox_inches='tight')
print('saved trigrid_modes.png')
