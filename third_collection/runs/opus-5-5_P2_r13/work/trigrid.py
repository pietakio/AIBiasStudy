"""Tri-grid model. Families a (i), b (j), c (k); triple vertices satisfy k = i - j + (n-1).
Hexagon of side n: 0<=i,j,k<=2n-2  ->  band |i-j|<=n-1 of a (2n-1)x(2n-1) matrix."""
import numpy as np
rng = np.random.default_rng(0)
n = 3; N = 2*n-1; off = n-1
V = [(i,j,i-j+off) for i in range(N) for j in range(N) if 0 <= i-j+off < N]
print(f"lines/family={N}, triple vertices={len(V)} (3n^2-3n+1={3*n*n-3*n+1})")

# --- (1) passive delta: three 2-terminal devices per vertex (a-b, b-c, a-c) ---
M = 3*N; A = lambda i:i; B = lambda j:N+j; C = lambda k:2*N+k
L = np.zeros((M,M)); Gab = np.zeros((N,N)); Gac = np.zeros((N,N))
for (i,j,k) in V:
    g = rng.uniform(1,10,3)
    for (p,q),gg in zip([(A(i),B(j)),(B(j),C(k)),(A(i),C(k))], g):
        L[p,p]+=gg; L[q,q]+=gg; L[p,q]-=gg; L[q,p]-=gg
    Gab[i,j]=g[0]; Gac[i,k]=g[2]
vb, vc = rng.normal(size=N), rng.normal(size=N)
v = np.concatenate([np.zeros(N), vb, vc])       # a-lines held at virtual ground
Ia = -(L @ v)[:N]                               # current delivered into the TIAs
print("passive: I_a == Gab@vb + Gac@vc ?", np.allclose(Ia, Gab@vb + Gac@vc))
print("  Laplacian symmetric (reciprocal):", np.allclose(L,L.T), " rank:", np.linalg.matrix_rank(L), "/", M)

# --- (2) multiplicative (gated / 1T1R-like) device: I = w_ij * x_i * y_j * z_k ---
w = np.ones(len(V))                             # uniform weights first
x, y, z = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
Ia = np.zeros(N); Ib = np.zeros(N); Ic = np.zeros(N)
for (i,j,k),ww in zip(V,w):
    Ia[i] += ww*y[j]*z[k]; Ib[j] += ww*x[i]*z[k]; Ic[k] += ww*x[i]*y[j]
# reference: banded convolution / correlation restricted to the hexagon
ref_c = np.array([sum(x[i]*y[i-(k-off)] for i in range(N) if 0<=i-(k-off)<N) for k in range(N)])
ref_a = np.array([sum(y[j]*z[i-j+off] for j in range(N) if 0<=i-j+off<N) for i in range(N)])
print("gated: c-readout = cross-correlation(x,y) lags -2..2 :", np.allclose(Ic, ref_c))
print("gated: a-readout = convolution(y, z) (central part)  :", np.allclose(Ia, ref_a))
print("        check vs np.convolve:", np.allclose(Ia, np.convolve(y, z)[off:off+N]))
