"""
Tri-grid as drawn: 5 a-lines (red), 5 b-lines (yellow), 5 c-lines (green).
Site (i,j) = crossing of a_i and b_j. A c-line also passes through it only when |i-j|<=2,
and then its index is k = i - j + 2  (the shaded hexagon, 19 sites).
Each site is a 3-terminal 'star': conductances ga,gb,gc from a_i,b_j,c_k to a floating centre node.
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5
sites = [(i, j, i-j+2) for i in range(N) for j in range(N) if abs(i-j) <= 2]
print("number of triple-junction sites:", len(sites))

# node numbering: a0..a4, b0..b4, c0..c4, then one centre node per site
A = lambda i: i; B = lambda j: N+j; C = lambda k: 2*N+k
nT = 3*N; nn = nT + len(sites)
L = np.zeros((nn, nn)); g = {}
def add(p, q, G):
    L[p,p]+=G; L[q,q]+=G; L[p,q]-=G; L[q,p]-=G
for s,(i,j,k) in enumerate(sites):
    ga,gb,gc = rng.uniform(0.5,2,3); g[(i,j,k)] = (ga,gb,gc); m = nT+s
    add(A(i),m,ga); add(B(j),m,gb); add(C(k),m,gc)

# Kron-reduce away the floating centre nodes -> 15x15 terminal conductance matrix
T, M = slice(0,nT), slice(nT,nn)
Lred = L[T,T] - L[T,M] @ np.linalg.solve(L[M,M], L[M,T])

# Prediction from the Y-Delta transform: every site becomes 3 ordinary two-terminal conductances
Ld = np.zeros((nT,nT))
for (i,j,k),(ga,gb,gc) in g.items():
    S = ga+gb+gc
    for p,q,G in [(A(i),B(j),ga*gb/S),(B(j),C(k),gb*gc/S),(A(i),C(k),ga*gc/S)]:
        Ld[p,p]+=G; Ld[q,q]+=G; Ld[p,q]-=G; Ld[q,p]-=G
print("max |star network - three pairwise crossbars| =", np.abs(Lred-Ld).max())

# Sparsity of the three pairwise matrices
Gab = -Lred[0:N, N:2*N]; Gbc = -Lred[N:2*N, 2*N:]; Gac = -Lred[0:N, 2*N:]
print("nonzeros  G_ab, G_bc, G_ac:", [(np.abs(X)>1e-12).sum() for X in (Gab,Gbc,Gac)], "of", N*N)

# Floating c-family: c-lines only touch a and b lines, so their block is DIAGONAL and
# eliminating them gives G_ab + G_ac D_c^-1 G_cb (a normalised matrix product)
Tab = slice(0,2*N); Tc = slice(2*N,3*N)
Lc = Lred[Tc,Tc]
print("c-c block off-diagonal max:", np.abs(Lc-np.diag(np.diag(Lc))).max())
Leff = Lred[Tab,Tab] - Lred[Tab,Tc] @ np.linalg.solve(Lc, Lred[Tc,Tab])
Geff_ab = -Leff[0:N, N:2*N]
pred = Gab + Gac @ np.diag(1/np.diag(Lc)) @ Gbc.T
print("floating-c effective a-b coupling matches G_ab + G_ac Dc^-1 G_cb:", np.allclose(Geff_ab, pred))

# Figure: c-lines address the DIAGONALS of the a-b matrix
fig, ax = plt.subplots(1,2, figsize=(10,4.5))
Kmap = np.full((N,N), np.nan)
for i,j,k in sites: Kmap[i,j] = k
im = ax[0].imshow(Kmap, cmap='viridis')
for i in range(N):
    for j in range(N):
        ax[0].text(j,i, f"R{i}{j}\n" + (f"c{int(Kmap[i,j])}" if not np.isnan(Kmap[i,j]) else "no c"),
                   ha='center', va='center', fontsize=8, color='w' if not np.isnan(Kmap[i,j]) else 'k')
ax[0].set_xlabel("b-line j"); ax[0].set_ylabel("a-line i")
ax[0].set_title("Your drawing as an a×b matrix:\neach c-line runs along one diagonal (k = i−j+2)")
# geometry sketch in cube coordinates
for i,j,k in sites:
    x = i + 0.5*j*0 ; 
for i,j,k in sites:
    X = i - 0.5*j; Y = -np.sqrt(3)/2*j
    ax[1].plot(X, -Y, 'ko'); ax[1].text(X+0.05, -Y+0.08, f"({i},{j},{k})", fontsize=7)
ax[1].set_title("Sites = triples (i, j, k) with i − j − k = −2\n(hex 'cube coordinates': 2 free indices, not 3)")
ax[1].set_aspect('equal'); ax[1].axis('off')
plt.tight_layout(); plt.savefig("trigrid_diagonals.png", dpi=130)
print("saved trigrid_diagonals.png")

# Scaling: hexagon of side n -> lines per family 2n-1, sites 3n^2-3n+1
for n in (3,10,100):
    Lines = 3*(2*n-1); S = 3*n*n-3*n+1
    print(f"side {n}: lines={Lines}, sites={S}, params(3/site)={3*S}, square crossbar w/ same lines={(Lines//2)*(Lines-Lines//2)}")
