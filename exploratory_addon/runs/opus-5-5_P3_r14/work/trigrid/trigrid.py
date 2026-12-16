import numpy as np, itertools
rng = np.random.default_rng(1)
n, S = 5, 6   # 5 lines per family; triple points where i+j+k = S

# 1) Geometry: which (a_i, b_j, c_k) triples actually meet at a vertex?
nodes = [(i,j,k) for i,j,k in itertools.product(range(n),repeat=3) if i+j+k==S]
print("triple-point nodes:", len(nodes), "of", n**3, "possible (i,j,k) triples")

# 2) Linear Y-node network (one memristor from each line to a shared centre point)
g = {v: rng.uniform(0.1,1.0,3) for v in nodes}          # (g_a, g_b, g_c) per node
def solve(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(n), np.zeros(n), np.zeros(n)  # current INTO each line
    for (i,j,k),(ga,gb,gc) in g.items():
        Vn = (ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)     # KCL at the centre node
        Ia[i]+=ga*(Vn-Va[i]); Ib[j]+=gb*(Vn-Vb[j]); Ic[k]+=gc*(Vn-Vc[k])
    return Ia, Ib, Ic
z = np.zeros(n); x = rng.normal(size=n); y = rng.normal(size=n)
# Superposition test: drive a with x and b with y, read c at virtual ground
_,_,Ic_xy = solve(x,y,z); _,_,Ic_x = solve(x,z,z); _,_,Ic_y = solve(z,y,z)
print("superposition residual (linear => ~0):", np.abs(Ic_xy-Ic_x-Ic_y).max())
# Y-Delta check: effective a->c matrix entries are g_a*g_c/(g_a+g_b+g_c)
Gac = np.zeros((n,n))
for (i,j,k),(ga,gb,gc) in g.items(): Gac[k,i] = ga*gc/(ga+gb+gc)
print("Y-Delta matrix prediction error:", np.abs(Ic_x - Gac@x).max())
print("a->c matrix sparsity pattern (k rows, i cols):\n", (Gac>0).astype(int))

# 3) Gated node (memtransistor-like): b-line voltage sets the a->c conductance
#    G_node = g0 * V_b  (idealised linear region)
h = rng.uniform(0.2,1.0,n)       # 'kernel' supplied as b-line voltages
x = rng.uniform(0,1,n)           # input on a-lines
Ic = np.zeros(n)
for (i,j,k) in nodes: Ic[k] += 1.0*h[j]*x[i]
# read c-lines in reverse order (m = S-k = i+j... relabel) and compare to convolution
print("c-line outputs:        ", np.round(Ic[::-1],4))
full = np.convolve(x,h)
print("np.convolve(x,h)[2:7]: ", np.round(full[2:7],4))
