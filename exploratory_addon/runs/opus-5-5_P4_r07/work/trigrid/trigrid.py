import numpy as np, matplotlib.pyplot as plt
N, K = 5, 2                       # 5 lines per family, like Rachel's drawing
nodes = [(a,b,a-b+K) for a in range(N) for b in range(N) if 0 <= a-b+K < N]
print("triple-junction nodes:", len(nodes))   # expect 19 (the hexagon)

rng = np.random.default_rng(0)
x = rng.normal(size=N)            # signal on a-lines (voltage amplitude)
z = rng.normal(size=N)            # signal on b-lines (gate pulse width / gate voltage)

# Cell at (a,b,c): memory element G between line a and line c, gated by line b.
# Charge integrated on c-line: Q_c = sum G_ab * x_a * z_b
def trigrid(G):
    Q = np.zeros(N)
    for a,b,c in nodes: Q[c] += G[a,b]*x[a]*z[b]
    return Q

Q = trigrid(np.ones((N,N)))
ref = np.correlate(x, z, mode='full')[N-1-K:N+K]   # lags -2..+2
print("tri-grid  :", np.round(Q,6)); print("correlate :", np.round(ref,6))
print("match:", np.allclose(Q, ref))

# Passive check: delta of 2-terminal memristors at each node -> terminal map is a
# Laplacian: linear in V, symmetric (reciprocity), so still 'just' a matrix.
L = np.zeros((3*N,3*N)); idx = lambda f,i: f*N+i
for a,b,c in nodes:
    for p,q in [(idx(0,a),idx(1,b)),(idx(1,b),idx(2,c)),(idx(0,a),idx(2,c))]:
        g = rng.uniform(0.1,1); L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
print("passive delta network symmetric:", np.allclose(L,L.T))

# Figure: the hexagon = plane a-b-c = const slicing the N^3 index cube
fig = plt.figure(figsize=(11,5))
ax = fig.add_subplot(121, projection='3d')
g = np.array([(a,b,c) for a in range(N) for b in range(N) for c in range(N)])
ax.scatter(*g.T, s=6, c='lightgray')
P = np.array(nodes); ax.scatter(*P.T, s=60, c='purple')
ax.set_xlabel('a'); ax.set_ylabel('b'); ax.set_zlabel('c')
ax.set_title('19 tri-grid nodes = slice c = a-b+2\nthrough the 5x5x5 tensor cube')
ax2 = fig.add_subplot(122)
for a,b,c in nodes:
    X, Y = a - 0.5*b, b*np.sqrt(3)/2
    ax2.scatter(X,Y,s=300,c=plt.cm.viridis(c/(N-1)))
    ax2.text(X,Y,f"{a}{b}\nc{c}",ha='center',va='center',fontsize=7,color='w')
ax2.set_aspect('equal'); ax2.axis('off')
ax2.set_title('Planar view (labels R_ab, colour = c-line)\neach c-line collects one correlation lag')
plt.tight_layout(); plt.savefig('trigrid_hexagon.png', dpi=130)
