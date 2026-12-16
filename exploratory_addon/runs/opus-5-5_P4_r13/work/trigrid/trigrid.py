import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5; c0 = 2
# Triangular lattice: b lines horizontal (j), c lines at +60deg (u=k), a lines at -60deg (u+j = i)
# => a triple point exists at (i,j) iff k = i - j + c0 lies in 0..N-1
nodes = [(i,j,i-j+c0) for i in range(N) for j in range(N) if 0 <= i-j+c0 < N]
print("triple points:", len(nodes))   # expect 19 = centered hexagonal number

# 1) Which entries of the a-b matrix exist, and which c line serves each
M = -np.ones((N,N), int)
for i,j,k in nodes: M[j,i] = k
print("a-b matrix (rows=b_j, cols=a_i), entry = index of c line through that node (-1 = no node):\n", M)

# 2) PASSIVE linear network: Y-connected memristors at every node, solve Kirchhoff exactly.
#    Drive a with x, c with y, hold b at virtual ground, read I_b.
G = {n: rng.uniform(0.5, 2.0, 3) for n in nodes}   # (G_a, G_b, G_c) per node
def passive(x, y):
    Ib = np.zeros(N)
    for (i,j,k),(ga,gb,gc) in G.items():
        Vn = (ga*x[i] + gb*0 + gc*y[k]) / (ga+gb+gc)   # floating star node
        Ib[j] += gb*Vn
    return Ib
x, y = rng.normal(size=N), rng.normal(size=N)
lin = passive(x, y) - (passive(x, 0*y) + passive(0*x, y))
print("\npassive: superposition residual (0 => purely linear, no x*y products):", np.abs(lin).max())

# 3) MULTIPLICATIVE node (gate-tunable device, c = gate, a->b channel, linear regime):
#    I = beta_ij * V_c * V_a   (after subtracting the V_T reference term differentially)
def gated(x, y, beta=None):
    Ib = np.zeros(N)
    for (i,j,k) in nodes:
        b = 1.0 if beta is None else beta[(i,j)]
        Ib[j] += b * y[k] * x[i]
    return Ib
Ib = gated(x, y)
corr = np.array([sum(x[i]*y[i-j+c0] for i in range(N) if 0 <= i-j+c0 < N) for j in range(N)])
print("gated, uniform beta: I_b        =", np.round(Ib,4))
print("cross-correlation  (x * y)_lag   =", np.round(corr,4))
print("bilinear? I(2x,y)/I(x,y) =", np.round(gated(2*x,y)/Ib,3), " I(x,2y)/I(x,y) =", np.round(gated(x,2*y)/Ib,3))

# Figure: lattice + the matrix view
fig, ax = plt.subplots(1,2, figsize=(12,5.5))
pos = lambda i,j: ((i-j) + j/2, j*np.sqrt(3)/2)   # u = i-j
for j in range(N): ax[0].plot([-2.6, 5.5],[j*np.sqrt(3)/2]*2, color='gold', lw=3, alpha=.6)
for k in range(N):
    u = k-c0; ax[0].plot([u-0.6, u+N/2+0.1],[ -0.6*np.sqrt(3), (N/2+0.1)*np.sqrt(3)], color='limegreen', lw=3, alpha=.6)
for i in range(N):
    js = np.array([-0.6, N-0.4]); us = i-js
    ax[0].plot(us+js/2, js*np.sqrt(3)/2, color='tomato', lw=3, alpha=.6)
for i,j,k in nodes:
    px,py = pos(i,j); ax[0].plot(px,py,'ko',ms=7); ax[0].text(px+.07,py+.1,f"{i}{j}{k}",fontsize=7)
for i in range(N):
    for j in range(N):
        if not 0 <= i-j+c0 < N:
            px,py = pos(i,j); ax[0].plot(px,py,'x',color='gray')
ax[0].set_title("Tri-grid: dots = triple points (labels i j k), x = a-b crossings with no c line")
ax[0].set_aspect('equal'); ax[0].axis('off'); ax[0].set_xlim(-3,6)
im = np.where(M>=0, M, np.nan)
ax[1].imshow(im, cmap='viridis'); 
for j in range(N):
    for i in range(N):
        ax[1].text(i,j, 'c%d'%M[j,i] if M[j,i]>=0 else '', ha='center', va='center', color='w')
ax[1].set_xlabel("a line i (input)"); ax[1].set_ylabel("b line j (output)")
ax[1].set_title("a-b weight matrix: each c line = one DIAGONAL\n(banded / Toeplitz-shaped -> convolution)")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
