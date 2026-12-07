import numpy as np
rng = np.random.default_rng(7)
w3 = np.exp(2j*np.pi/3)  # omega

# ---------- Demo 1: complex weights from nonnegative circulant triples ----------
def triple(w):
    """nonnegative (a,b,c) with a + b*w3 + c*w3^2 = w"""
    # real solve with slack dof, then shift by t*(1,1,1) (sums to 0 in the algebra)
    M = np.array([[1, np.cos(2*np.pi/3), np.cos(4*np.pi/3)],
                  [0, np.sin(2*np.pi/3), np.sin(4*np.pi/3)]])
    abc = np.linalg.lstsq(M, np.array([w.real, w.imag]), rcond=None)[0]
    abc -= abc.min()          # make nonnegative (adds t*(1+w3+w3^2)=0)
    return abc

def encode(x):   # complex scalar -> balanced 3-phase real triple
    return np.array([ (x*np.conj(w3**p)).real for p in range(3) ])

def decode(v):   # inverse on the zero-sum subspace
    return (2/3) * sum(v[p]*(w3**p) for p in range(3))

def circulant(abc):
    a,b,c = abc
    return np.array([[a,c,b],[b,a,c],[c,b,a]])

# scalar test
errs = []
for _ in range(200):
    w = rng.normal() + 1j*rng.normal()
    x = rng.normal() + 1j*rng.normal()
    abc = triple(w)
    assert abc.min() >= -1e-12          # conductances nonnegative!
    y = decode(circulant(abc) @ encode(x))
    errs.append(abs(y - w*x))
print(f"complex scalar mult via 3 positive conductances: max err = {max(errs):.2e}")

# full complex matrix-vector product, built only from nonneg conductance blocks
n, m = 4, 3
W = rng.normal(size=(n,m)) + 1j*rng.normal(size=(n,m))
x = rng.normal(size=m) + 1j*rng.normal(size=m)
G = np.zeros((3*n, 3*m))
for i in range(n):
    for j in range(m):
        G[3*i:3*i+3, 3*j:3*j+3] = circulant(triple(W[i,j]))
v = np.concatenate([encode(xj) for xj in x])
y = G @ v
y_dec = np.array([decode(y[3*i:3*i+3]) for i in range(n)])
print(f"complex MVM  (all G >= 0: {G.min() >= 0}):  max err = {np.abs(y_dec - W@x).max():.2e}")

# ---------- Demo 2: tripartite one-shot  y = A^T x + C^T z  via Kirchhoff ----------
na, nb, nc = 5, 4, 3
A = rng.uniform(0.1, 1.0, (na, nb))   # a->b conductances
C = rng.uniform(0.1, 1.0, (nc, nb))   # c->b conductances
Va = rng.normal(size=na); Vc = rng.normal(size=nc)
# b-lines at virtual ground (TIA readout): current into b_j
Ib = A.T @ Va + C.T @ Vc
# verify with a full nodal solve: b nodes floating through huge load to ground (TIA ideal limit)
g_load = 1e9
Lbb = np.diag(A.sum(0) + C.sum(0) + g_load)
Vb = np.linalg.solve(Lbb, A.T @ Va + C.T @ Vc)   # ~0, virtual ground
I_meas = g_load * Vb
print(f"one-shot y = A^T x + C^T z :  max err = {np.abs(I_meas - Ib).max():.2e}")
