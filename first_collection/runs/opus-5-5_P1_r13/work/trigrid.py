import numpy as np
rng = np.random.default_rng(0)
N = 5
# From the drawing: c-line through (a,b) satisfies c = a - b + 2  (c2 passes R00,R11,R22,R33,R44)
nodes = [(a,b,a-b+2) for a in range(N) for b in range(N) if 0 <= a-b+2 < N]
print("triple points:", len(nodes), "of", N*N, "a-b pairs")
print("missing (outside hexagon):", sorted({(a,b) for a in range(N) for b in range(N)} - {(a,b) for a,b,_ in nodes}))

# --- 1. Gated (3-terminal) device: b-lines at virtual ground, a = input x, c = gate z
x = rng.normal(size=N); z = rng.normal(size=N)
y = np.zeros(N)
for a,b,c in nodes: y[b] += 1.0 * x[a] * z[c]       # uniform weights
# compare with cross-correlation: y_b = sum_a x_a z_{a-b+2}
ref = np.array([sum(x[a]*z[a-b+2] for a in range(N) if 0<=a-b+2<N) for b in range(N)])
print("gated tri-grid == correlation (lags -2..2):", np.allclose(y, ref))
print("np.correlate check:", np.allclose(ref, np.correlate(x, z, 'full')[N-1-2:N-1+3][::-1]))

# --- 2. Passive tri-grid: Delta of 3 conductances per node; c-lines left floating
g = {n: rng.uniform(0.1,1,3) for n in nodes}   # (g_ab, g_bc, g_ac)
Gab=np.zeros((N,N)); Gbc=np.zeros((N,N)); Gac=np.zeros((N,N))
for (a,b,c),(gab,gbc,gac) in g.items(): Gab[a,b]+=gab; Gbc[b,c]+=gbc; Gac[a,c]+=gac
# full Laplacian on 3N terminals (order a,b,c)
W = np.block([[np.zeros((N,N)),Gab,Gac],[Gab.T,np.zeros((N,N)),Gbc],[Gac.T,Gbc.T,np.zeros((N,N))]])
L = np.diag(W.sum(1)) - W
# drive a with x, hold b at virtual ground (0V), let c float -> solve KCL on c
A,B,C = slice(0,N),slice(N,2*N),slice(2*N,3*N)
Vc = np.linalg.solve(L[C,C], -L[C,A]@x)          # b at 0V
Ib = -(L[B,A]@x + L[B,C]@Vc)                      # current into virtual-ground b lines
Dc = np.diag(L[C,C].diagonal())
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T       # Schur complement form
print("passive, c floating: I_b = (G_ab + G_ac Dc^-1 G_cb)^T x :", np.allclose(Ib, Geff.T@x))
