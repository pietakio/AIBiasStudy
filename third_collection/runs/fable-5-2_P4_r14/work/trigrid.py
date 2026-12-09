"""Tri-grid crossbar: check geometry + what it computes, using Rachel's labelling.
a-lines (red, '\'), b-lines (yellow, horizontal), c-lines (green, '/'), 5 each.
R_ij sits where a_i crosses b_j."""
import numpy as np, itertools
rng = np.random.default_rng(0)
N = 5; n = (N-1)//2

# --- 1. Geometry: build actual lines in the plane, find which c-line passes through each a-b crossing
s3 = np.sqrt(3)
def pt(i, j):                       # lattice position of crossing a_i / b_j (read off the drawing)
    return np.array([i - 0.5*j, j*s3/2])   # along a b-row, i increases to the right; a-lines lean '\'
# c-lines lean '/', direction (1/2, s3/2). invariant along that direction: x - y/s3
def c_coord(p): return p[0] - p[1]/s3
cvals = sorted({round(c_coord(pt(i,j)),6) for i in range(N) for j in range(N)})
print("distinct '/' diagonals through the 25 a-b crossings:", len(cvals))
triple = {}
for i,j in itertools.product(range(N), repeat=2):
    k = i - j + n
    assert abs(c_coord(pt(i,j)) - (i-j)) < 1e-9      # '/' diagonal index is exactly i-j
    if 0 <= k < N: triple[(i,j)] = k
print("triple points (a,b,c all meet):", len(triple), " a-b only crossings:", N*N-len(triple))
for j in reversed(range(N)):
    print(f"  b{j}: " + " ".join(f"R{i}{j}->c{triple[(i,j)]}" if (i,j) in triple else f"R{i}{j}->--" for i in range(N)))
# slice of the cube
cube = [t for t in itertools.product(range(N), repeat=3) if t[0]+(N-1-t[1])+(N-1-t[2]) == 3*n]
print("points of 5x5x5 cube on the central plane:", len(cube))
print("nodes per line (a):", [sum(1 for (i,j) in triple if i==q) for q in range(N)])

# --- 2. Multiplicative (three-terminal) node: I(a_i->b_j) = G_ij * Vc_k * (Va_i - Vb_j)
G = np.ones((N,N))
a, b, c = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
# drive a, gate c, read b at virtual ground
Ib = np.array([sum(G[i,j]*c[k]*a[i] for (i,jj),k in triple.items() if jj==j) for j in range(N)])
# drive b, gate c, read a
Ia = np.array([sum(G[i,j]*c[k]*b[j] for (i,j),k in triple.items() if i==q) for q in range(N)])
print("\nuniform G, drive b, gate c, read a  == np.convolve(b,c,'same'):", np.allclose(Ia, np.convolve(b,c,'same')))
print("uniform G, drive a, gate c, read b  == np.correlate(a,c,'same'):", np.allclose(Ib, np.correlate(a,c,'same')))
# effective matrix is Toeplitz: 5 gate voltages set 19 entries
M = np.zeros((N,N))
for (i,j),k in triple.items(): M[i,j] = c[k]
print("effective matrix with gate vector c (weight sharing along '/' diagonals):\n", np.round(M,2))

# --- 3. Passive linear nodes: a-b and a-c conductances; c lines sum along diagonals
Gm = rng.uniform(0.1,1,size=(N,N))
mask = np.array([[ (i,j) in triple for j in range(N)] for i in range(N)])
ones = np.ones(N)
Ic = np.array([sum(Gm[i,j]*ones[i] for (i,j),k in triple.items() if k==q) for q in range(N)])
print("\npassive: all a at 1V, read c. centre c-line current == trace(G):", np.isclose(Ic[n], np.trace(Gm)))
print("          c-line currents == k-th diagonals sums:", np.allclose(Ic, [np.trace(Gm, offset=-(q-n)) for q in range(N)]))
# rank-1 stored matrix: diagonal read-out gives correlation of the two stored vectors
p, q = rng.uniform(0.1,1,N), rng.uniform(0.1,1,N)
Go = np.outer(p,q)
Ic = np.array([sum(Go[i,j] for (i,j),k in triple.items() if k==kk) for kk in range(N)])
print("          stored outer product p q^T, read c == correlate(p,q,'same'):", np.allclose(Ic, np.correlate(p,q,'same')))

# --- 4. Passive delta network (a-b, b-c, a-c device at each triple point): full Laplacian, float the b layer
Gab = np.zeros((N,N)); Gbc = np.zeros((N,N)); Gac = np.zeros((N,N))
for (i,j),k in triple.items():
    Gab[i,j], Gbc[j,k], Gac[i,k] = rng.uniform(0.1,1,3)
W = np.block([[np.zeros((N,N)), Gab, Gac],[Gab.T, np.zeros((N,N)), Gbc],[Gac.T, Gbc.T, np.zeros((N,N))]])
L = np.diag(W.sum(1)) - W
Va = rng.normal(size=N)
# unknown: Vb (floating, net current 0); Vc = 0 (virtual ground)
Lbb = L[N:2*N, N:2*N]; Lba = L[N:2*N, :N]
Vb = np.linalg.solve(Lbb, -Lba @ Va)
Ic_full = -(L[2*N:, :N] @ Va + L[2*N:, N:2*N] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("\ndelta nodes, b floating: I_c == (Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic_full, pred))
print("floating b wires sit at weighted averages:", np.allclose(Vb, (Gab.T @ Va)/np.diag(Db)))
