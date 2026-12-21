import numpy as np
import matplotlib.pyplot as plt

# Verify the three geometries visible in Rachel's drawing:
# 1. Central 19-node Hexagon: i, j, k in {0..4} with k = i - j + 2
# 2. The three 25-node Rhombuses: (a,b), (a,c), (b,c)
# 3. Their union: the 37-node Hexagram (Star of David)

N = 5
k0 = 2

# Basis vectors for plotting the grid in 2D:
# Let b-wires be horizontal (y = j)
# Let a-wires go down-right at -60 deg, so increasing i shifts right by 1, and increasing j shifts right by 1/2, up by sqrt(3)/2
def node_xy(i, j):
    x = i - 0.5 * j
    y = (np.sqrt(3) / 2.0) * j
    return x, y

fig, axes = plt.subplots(1, 2, figsize=(14, 6.5))

# Panel 1: Reconstructing Rachel's exact drawing and corner discoveries
ax = axes[0]
ax.set_title("Rachel's Tri-Grid: 19-Node Hexagon & The Three 5×5 Rhombuses", fontsize=12, fontweight='bold')

# Plot the 19 triple-intersection nodes (inside shaded hexagon)
hex_pts = []
for i in range(N):
    for j in range(N):
        k = i - j + k0
        x, y = node_xy(i, j)
        if 0 <= k < N:
            ax.plot(x, y, 'ko', markersize=8, zorder=5)
            ax.text(x + 0.08, y - 0.18, f"$R_{{{i}{j}}}$\n($c_{k}$)", fontsize=7.5, ha='left', va='top')
        else:
            # Top-left and bottom-right (a,b) corners!
            ax.plot(x, y, 'o', color='#d95f02', markersize=7, zorder=5)
            ax.text(x + 0.08, y - 0.15, f"$R_{{{i}{j}}}$ (a-b only)", fontsize=7.5, color='#d95f02')

# Also show (a,c) corners (where j = i - k + 2 is outside 0..4, i.e., j in {-2,-1, 5,6})
for i in range(N):
    for k in range(N):
        j = i - k + k0
        if j < 0 or j >= N:
            x, y = node_xy(i, j)
            ax.plot(x, y, 's', color='#1b9e77', markersize=6, zorder=5)
            ax.text(x + 0.1, y, f"(a{i},c{k})", fontsize=7, color='#1b9e77')

# Also show (b,c) corners (where i = j + k - 2 is outside 0..4, i.e., i in {-2,-1, 5,6})
for j in range(N):
    for k in range(N):
        i = j + k - k0
        if i < 0 or i >= N:
            x, y = node_xy(i, j)
            ax.plot(x, y, '^', color='#7570b3', markersize=6, zorder=5)
            ax.text(x + 0.1, y, f"(b{j},c{k})", fontsize=7, color='#7570b3')

# Draw the wires
for i in range(N):
    xs, ys = zip(*[node_xy(i, j) for j in range(-2, N+2)])
    ax.plot(xs, ys, color='#ff6699', lw=2.2, alpha=0.6, label='a-wires (pink)' if i==0 else "")
for j in range(N):
    xs, ys = zip(*[node_xy(i, j) for i in range(-2, N+2)])
    ax.plot(xs, ys, color='#e6b800', lw=2.2, alpha=0.6, label='b-wires (yellow)' if j==0 else "")
for k in range(N):
    # k = i - j + 2 => i = j + k - 2
    pts = [node_xy(j + k - k0, j) for j in range(-2, N+2)]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color='#33cc33', lw=2.2, alpha=0.6, label='c-wires (green)' if k==0 else "")

ax.set_aspect('equal')
ax.legend(loc='upper right', fontsize=8)
ax.axis('off')

# Panel 2: Demonstrate Simultaneous Row/Col MVM + Diagonal/Convolutional Projection
ax2 = axes[1]
ax2.set_title("Three Coordinate Projections of the Same Physical Weights $G_{ij}$", fontsize=12, fontweight='bold')
G = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        if abs(i - j) <= 2:
            G[i, j] = (i + 1) * (j + 1)

im = ax2.imshow(G, cmap='YlGnBu', origin='lower')
for i in range(N):
    for j in range(N):
        k = i - j + k0
        if 0 <= k < N:
            ax2.text(j, i, f"$R_{{{i}{j}}}$\n$c_{k}$", ha='center', va='center', color='black' if G[i,j]<12 else 'white', fontsize=9)
        else:
            ax2.text(j, i, f"$R_{{{i}{j}}}$\n(no $c_k$)", ha='center', va='center', color='gray', fontsize=8)
ax2.set_xlabel("Yellow wires $b_j$ (column index $j$)")
ax2.set_ylabel("Pink wires $a_i$ (row index $i$)")
plt.tight_layout()
plt.savefig("trigrid_geometry_and_projections.png", dpi=150)
print("Saved trigrid_geometry_and_projections.png successfully.")
