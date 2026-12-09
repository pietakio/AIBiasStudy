import numpy as np, matplotlib.pyplot as plt
N = 5; C = (N-1)//2
# Rachel's labeling: vertex R_ij sits on a-line i and b-line j; the c-line is fixed: k = i - j + C
V = [(i,j,i-j+C) for i in range(N) for j in range(N) if 0 <= i-j+C < N]
print("vertices:", len(V))   # expect 19 (hexagon)

# Gated (3-terminal) model: drive a with x, gate c with z, read b at virtual ground
# I_bj = sum_{vertices on b_j} w_ij * x_i * z_k
rng = np.random.default_rng(0)
x, z = rng.normal(size=N), rng.normal(size=N)
y = np.zeros(N)
for i,j,k in V: y[j] += x[i]*z[k]           # all weights = 1
full = np.correlate(x, z, mode='full')      # lags -(N-1)..(N-1)
# y_j = sum_k x_{j+k-C} z_k  -> lag (j-C)
ref = np.array([sum(x[j+k-C]*z[k] for k in range(N) if 0<=j+k-C<N) for j in range(N)])
print("tri-grid output :", np.round(y,4))
print("correlation ref :", np.round(ref,4))
print("match:", np.allclose(y, ref))
print("these are the central", N, "of", len(full), "lags of np.correlate")

# draw lattice with (i,j,k) labels
fig, ax = plt.subplots(figsize=(7,6))
s3 = np.sqrt(3)/2
pos = lambda i,j: (i - 0.5*j, s3*j)  # a-lines slope down-right, b horizontal
for i,j,k in V:
    px,py = pos(i,j); ax.plot(px,py,'ko',ms=4)
    ax.text(px,py+0.1,f"{i}{j}\nk={k}",ha='center',fontsize=7)
for i,j,k in V:
    for (di,dj) in [(1,0),(0,1),(1,1)]:
        if (i+di,j+dj,i+di-j-dj+C) in V:
            col = {(1,0):'gold',(0,1):'tomato',(1,1):'limegreen'}[(di,dj)]
            ax.plot(*zip(pos(i,j),pos(i+di,j+dj)),color=col,lw=2,zorder=0)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid: R_ij with c-line k = i - j + 2  (19 vertices = i+j+k-type constraint)")
plt.savefig("trigrid_lattice.png",dpi=130,bbox_inches='tight')
