import numpy as np
import matplotlib.pyplot as plt

N = 5
fig, axes = plt.subplots(1, 2, figsize=(13, 6))

def lines(ax, offset_c=0.0):
    # a-lines (pink): direction (cos120, sin-60)... use triangular axes
    # Use axial coords: nodes at P = i*u + j*v, u=(1,0), v=(0.5, sqrt3/2)
    u = np.array([1.0, 0.0]); v = np.array([0.5, np.sqrt(3)/2])
    for i in range(N):   # a-lines: constant i, vary j  -> direction v
        p0, p1 = i*u + (-0.6)*v, i*u + (N-0.4)*v
        ax.plot(*zip(p0, p1), color='#e8537a', lw=2.5, alpha=0.8)
    for j in range(N):   # b-lines: constant j -> direction u
        p0, p1 = (-0.6)*u + j*v, (N-0.4)*u + j*v
        ax.plot(*zip(p0, p1), color='#d4a72c', lw=2.5, alpha=0.9)
    for k in range(2*N-1):  # c-lines: i+j=k -> direction u-v
        # param: i = t, j = k - t
        t0, t1 = max(-0.6, k-(N-0.4)), min(N-0.4, k+0.6)
        p0 = (t0)*u + (k-t0+offset_c)*v if False else (t0)*u + (k-t0)*v
        p0 = t0*u + (k - t0)*v + offset_c*np.array([0.18, 0.10])
        p1 = t1*u + (k - t1)*v + offset_c*np.array([0.18, 0.10])
        ax.plot(*zip(p0, p1), color='#4caf50', lw=2.5, alpha=0.8)
    return u, v

# Left: concurrent (3 lines meet at each node, as in the sketch)
u, v = lines(axes[0], offset_c=0.0)
for i in range(N):
    for j in range(N):
        p = i*u + j*v
        axes[0].plot(*p, 'ko', ms=7, zorder=5)
axes[0].set_title("Concurrent tri-grid (the sketch)\n3 lines per node, up to 3 devices per node\nnode index constraint:  i + j = k", fontsize=11)

# Right: perturbed spacing -> kagome of pairwise crossings
u, v = lines(axes[1], offset_c=1.0)
axes[1].set_title("Perturbed spacing (kagome variant)\npairwise crossings separate -> 1 device per crossing\nsame connectivity graph, easier fabrication", fontsize=11)

for ax in axes:
    ax.set_aspect('equal'); ax.axis('off')
fig.suptitle("Rachel's tri-grid: two realizations of three-family wiring", fontsize=13)
plt.tight_layout()
plt.savefig('/home/rachel/AIWork/work/trigrid_geometry.png', dpi=140, bbox_inches='tight')
print("saved")
