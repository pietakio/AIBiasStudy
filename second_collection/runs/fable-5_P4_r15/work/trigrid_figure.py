import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(3)
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# ---- left: the tri-grid geometry ----
ax = axes[0]
N = 5
e1 = np.array([1.0, 0.0])                       # along b-lines (yellow)
e2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # along a-lines (pink)
PINK, GOLD, GREEN = "#f4668c", "#e3b505", "#5cb85c"
span = np.array([-1.1, N + 0.1])
for j in range(N):   # b-lines: horizontal
    p0, p1 = span[0]*e1 + j*e2, span[1]*e1 + j*e2
    ax.plot(*zip(p0, p1), color=GOLD, lw=5, alpha=.5, zorder=1)
for i in range(N):   # a-lines: along e2
    p0, p1 = i*e1 + span[0]*e2, i*e1 + span[1]*e2
    ax.plot(*zip(p0, p1), color=PINK, lw=5, alpha=.5, zorder=1)
for s in range(2*N - 1):  # c-lines: i+j = s, direction e1-e2
    pts = [i*e1 + (s-i)*e2 for i in np.linspace(max(-1, s-N+.0)-0.6, min(N-1, s)+0.6, 2)]
    ax.plot(*zip(*pts), color=GREEN, lw=5, alpha=.5, zorder=1)
for i in range(N):
    for j in range(N):
        p = i*e1 + j*e2
        ax.plot(*p, "o", color="k", ms=7, zorder=3)
ax.plot([], [], color=PINK, lw=5, alpha=.6, label=r"$a_i$  (drive $x_i$)")
ax.plot([], [], color=GOLD, lw=5, alpha=.6, label=r"$b_j$  (3rd port / gate $y_j$)")
ax.plot([], [], color=GREEN, lw=5, alpha=.6, label=r"$c_k$  (sense $I_k$),  $k=i+j$")
ax.set_title("Tri-grid: every node obeys  $i + j = k$\n→ incidence geometry of the addition law")
ax.legend(loc="upper left", fontsize=9)
ax.set_aspect("equal"); ax.axis("off")

# ---- right: live convolution verification ----
ax = axes[1]
M = 16
x = rng.normal(size=M)
y = np.exp(-0.5*((np.arange(M)-5)/1.5)**2)      # a little Gaussian filter as the live gate signal
Ic = np.zeros(M)
for i in range(M):
    for j in range(M):
        Ic[(i+j) % M] += x[i]*y[j]              # physical sum over nodes
ref = np.array([sum(x[i]*y[(k-i) % M] for i in range(M)) for k in range(M)])
ax.stem(np.arange(M)-0.12, ref, linefmt="C0-", markerfmt="C0o", basefmt=" ", label="numpy circular conv  $x \\circledast y$")
ax.stem(np.arange(M)+0.12, Ic, linefmt="C3--", markerfmt="C3x", basefmt=" ", label="tri-grid output currents $I_{c,k}$")
ax.set_xlabel("output line $k$"); ax.set_ylabel("current (a.u.)")
ax.set_title("Gated tri-grid computes convolution of two LIVE signals\n(no stored weights — the geometry does the index bookkeeping)")
ax.legend(fontsize=9); ax.grid(alpha=.3)

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid_analysis.png", dpi=140)
print("saved")
