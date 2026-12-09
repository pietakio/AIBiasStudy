import numpy as np
rng = np.random.default_rng(0)
n = 5
S = 6  # middle slice of a 5x5x5 cube: i+j+k = 6
verts = [(i,j,S-i-j) for i in range(n) for j in range(n) if 0 <= S-i-j < n]
print("vertices in hexagon:", len(verts))
for j in range(n):
    print(f"  b{j}: {sum(1 for v in verts if v[1]==j)} vertices")

# --- Model B: 3-terminal device (memtransistor in linear regime) at each triple point
# a = gate, b = source (driven), c = drain held at virtual ground
# I_c,k += w_ijk * (Va_i - VT) * Vb_j
x = rng.uniform(0.5,1.0,n); y = rng.uniform(0,0.2,n); VT = 0.3
w = {v:1.0 for v in verts}             # uniform weights
Ic = np.zeros(n)
for (i,j,k) in verts:
    Ic[k] += w[(i,j,k)] * (x[i]-VT) * y[j]
conv_same = np.convolve(x-VT, y, 'same')  # outputs i+j = 2..6
print("\nmemtransistor tri-grid, I_c[k] (k reversed):", np.round(Ic[::-1],5))
print("np.convolve(x-VT, y, 'same')            :", np.round(conv_same,5))
print("match:", np.allclose(Ic[::-1], conv_same))

# --- Model A: linear two-terminal memristors, b-lines left FLOATING
# a driven, c at virtual ground. Pairwise conductances at each vertex.
Gab = np.zeros((n,n)); Gbc = np.zeros((n,n)); Gac = np.zeros((n,n))
for (i,j,k) in verts:
    Gab[i,j] = rng.uniform(1,10); Gbc[j,k] = rng.uniform(1,10); Gac[i,k] = rng.uniform(1,10)
# full nodal solve
Vb = np.linalg.solve(np.diag(Gab.sum(0)+Gbc.sum(1)), Gab.T @ x)   # KCL at floating b
Ic_sim = Gac.T @ x + Gbc.T @ Vb
Db = np.diag(Gab.sum(0)+Gbc.sum(1))
Ic_kron = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ x
print("\nfloating-b Kron reduction matches closed form:", np.allclose(Ic_sim, Ic_kron))
