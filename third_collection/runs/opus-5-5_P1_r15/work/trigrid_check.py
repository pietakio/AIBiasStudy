import numpy as np
rng = np.random.default_rng(0)
N, n = 5, 6                       # 5 lines per family; nodes where i+j+k = 6
pts = [(i,j,k) for i in range(N) for j in range(N) for k in range(N) if i+j+k==n]
print("triple points:", len(pts))  # 19 -> hexagon of side 3
# delta junction: three memristors per node (a-b, b-c, c-a)
G = {p:(rng.uniform(.1,1),rng.uniform(.1,1),rng.uniform(.1,1)) for p in pts}
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gca=np.zeros((N,N))
for (i,j,k),(x,y,z) in G.items(): Gab[i,j]=x; Gbc[j,k]=y; Gca[k,i]=z
print("a-b coupling sparsity (anti-diagonal band):\n", (Gab>0).astype(int))

# full nodal solve: a driven, b at virtual ground, c floating
Va = rng.uniform(-1,1,N)
# KCL at floating c-lines: sum_i Gca(k,i)(Va_i - Vc_k) + sum_j Gbc(j,k)(0 - Vc_k) = 0
D = Gca.sum(1) + Gbc.sum(0)
Vc = (Gca@Va)/D
Ib_solve = Gab.T@Va + Gbc@Vc      # current into b-lines
Ib_formula = (Gab.T + Gbc@np.diag(1/D)@Gca) @ Va
print("c floating: nodal solve == Kron formula:", np.allclose(Ib_solve, Ib_formula))
print("c-line voltages are convex averages, |Vc|<=max|Va|:", np.all(np.abs(Vc)<=np.abs(Va).max()))

# gated (3-terminal) junction: I_ab ~ w * Vc * Va  -> output on b is a weighted convolution
a = rng.uniform(0,1,N); c = rng.uniform(0,1,N)
yb = np.zeros(N)
for (i,j,k) in pts: yb[j] += a[i]*c[k]           # all weights = 1
full = np.convolve(a,c)                            # (a*c)[m], m = i+k = n-j
print("gated tri-grid, b_j == (a*c)[n-j] restricted to hexagon:",
      [round(yb[j],4) for j in range(N)])
print("hexagon-truncated terms of the true convolution:",
      [round(sum(a[i]*c[n-j-i] for i in range(N) if 0<=n-j-i<N and (i,j,n-j-i) in pts),4) for j in range(N)])
