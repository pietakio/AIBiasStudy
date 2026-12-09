"""Tri-grid (triangular-lattice crossbar) sanity checks.
Node (i,j) = intersection of a-line i and b-line j; the c-line through it is k = i - j + n.
Hexagon of side n+1 with N = 2n+1 lines per family (drawing: N=5, n=2)."""
import numpy as np
rng = np.random.default_rng(0)
N, n = 5, 2
nodes = [(i, j, i - j + n) for i in range(N) for j in range(N) if abs(i - j) <= n]
print("nodes in hexagon:", len(nodes), " (formula 3m(m-1)+1, m=n+1:", 3*(n+1)*n+1, ")")

# --- 1. Linear passive star (Y) node -> network is just three overlaid crossbars (Delta) ---
g = {nd: rng.uniform(0.1, 1, 3) for nd in nodes}            # g_a, g_b, g_c per node
def currents_star(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in g.items():
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)  # internal node (KCL)
        Ia[i] += ga*(Va[i]-Vn); Ib[j] += gb*(Vb[j]-Vn); Ic[k] += gc*(Vc[k]-Vn)
    return np.concatenate([Ia, Ib, Ic])
# extract the 15x15 conductance matrix column by column
Y = np.column_stack([currents_star(*np.split(e, 3)) for e in np.eye(3*N)])
print("linear?   ", np.allclose(currents_star(*np.split(np.ones(3*N), 3)), Y.sum(1)))
print("symmetric?", np.allclose(Y, Y.T), " rows sum to 0?", np.allclose(Y.sum(1), 0))
Gab = -Y[:N, N:2*N]; Gac = -Y[:N, 2*N:]; Gbc = -Y[N:2*N, 2*N:]
print("a-b coupling pattern (band |i-j|<=n):\n", (Gab > 1e-12).astype(int))
print("a-c coupling pattern:\n", (Gac > 1e-12).astype(int))

# --- 2. Multiplicative node (I_c += w_ij * x_i * y_j) -> one-shot correlation ---
N2 = 8                                  # full parallelogram: all N2^2 a-b pairs, 2N2-1 c-lines
x, y = rng.normal(size=N2), rng.normal(size=N2)
Ic = np.zeros(2*N2 - 1)
for i in range(N2):
    for j in range(N2):
        Ic[i - j + N2 - 1] += x[i]*y[j]           # w_ij = 1
print("c-line currents == np.correlate(x,y,'full')?", np.allclose(Ic, np.correlate(x, y, 'full')))
Ic2 = np.zeros(2*N2 - 1)                           # relabel b as j -> N2-1-j: c indexes i+j
for i in range(N2):
    for j in range(N2):
        Ic2[i + j] += x[i]*y[j]
print("with flipped b labels == np.convolve(x,y)?  ", np.allclose(Ic2, np.convolve(x, y)))
