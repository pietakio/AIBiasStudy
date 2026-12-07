import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N, K = 5, 9
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

# ---- left: geometry -------------------------------------------------
# junction (i,j) at position p = i*u_a + j*u_b on triangular lattice
u_a = np.array([1.0, 0.0])                      # step along yellow line
u_b = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
pts = {(i, j): i*u_a + j*u_b for i in range(N) for j in range(N)}

for j in range(N):   # yellow lines (constant j): vary i
    P = np.array([pts[(i, j)] for i in range(N)])
    ax1.plot(P[:, 0], P[:, 1], color="#e6c800", lw=5, alpha=.65, zorder=1)
for i in range(N):   # pink lines (constant i): vary j
    P = np.array([pts[(i, j)] for j in range(N)])
    ax1.plot(P[:, 0], P[:, 1], color="#ff6b8a", lw=5, alpha=.65, zorder=1)
for k in range(K):   # green lines: i + j = k
    P = np.array([pts[(i, k - i)] for i in range(N) if 0 <= k - i < N])
    if len(P) > 1:
        lw, al = (7, .95) if k == 4 else (5, .5)
        ax1.plot(P[:, 0], P[:, 1], color="#52c452", lw=lw, alpha=al, zorder=2)

for (i, j), p in pts.items():
    hot = (i + j == 4)
    ax1.scatter(*p, s=120 if hot else 55, c="#222" if hot else "#555",
                zorder=3)
ax1.set_title("Tri-grid: junction $(i,j)$ lies on green line $k=i+j$\n"
              "(bold green = anti-diagonal $k=4$: one write line!)")
ax1.set_aspect("equal"); ax1.axis("off")

# ---- right: convolution check ---------------------------------------
x = rng.uniform(-1, 1, N)
w = rng.uniform(0.1, 1.0, N)
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c[i + j] += w[j] * x[i]           # tri-grid KCL at green lines
ref = np.convolve(x, w)
kk = np.arange(K)
ax2.bar(kk - .18, I_c, .36, label="tri-grid read-out $I_{c,k}$",
        color="#52c452")
ax2.bar(kk + .18, ref, .36, label="np.convolve(x, w)", color="#ff6b8a")
ax2.set_xlabel("green line index $k$"); ax2.set_ylabel("current (a.u.)")
ax2.set_title("One-shot convolution: $I_{c,k}=\\sum_{i+j=k} w_j x_i$")
ax2.legend(); ax2.grid(alpha=.3)

plt.tight_layout()
plt.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("saved trigrid_results.png")
