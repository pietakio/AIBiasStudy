import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(42); N = 5
g_ab = rng.uniform(0.1,1.0,(N,N)); g_ac = rng.uniform(0.1,1.0,(N,N))
M_ab = g_ab.T
M_ac = np.zeros((N,N))
for i in range(N):
    for j in range(N): M_ac[(i+j)%N, i] = g_ac[i,j]
w = np.array([0.9,0.5,0.2,0.05,0.0])
M_conv = np.zeros((N,N))
for i in range(N):
    for j in range(N): M_conv[(i+j)%N, i] = w[j]

fig, ax = plt.subplots(1, 3, figsize=(12.5, 4))
for a, M, t in zip(ax, [M_ab, M_ac, M_conv],
    ["a→b port: arbitrary matrix\n(this is the classic crossbar)",
     "a→c port: same devices,\ngeometry shears rows by i+j=k",
     "program g_ac(i,j)=w_j:\ncirculant ⇒ hardware convolution"]):
    im = a.imshow(M, cmap="viridis", vmin=0, vmax=1)
    a.set_title(t, fontsize=10); a.set_xlabel("input line i"); a.set_ylabel("output line")
    a.set_xticks(range(N)); a.set_yticks(range(N))
fig.suptitle("Tri-grid: one triangular array, three electrical ports — the third port is born convolutional", fontsize=11)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_structure.png", dpi=140)
print("saved")
