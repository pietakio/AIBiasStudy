import numpy as np
N=5; rng=np.random.default_rng(0)
# nodes: a_i x b_j, c-line index k=i-j (+2 offset); hexagon = |i-j|<=2
nodes=[(i,j) for i in range(N) for j in range(N) if abs(i-j)<=2]
print("triple-junction nodes:",len(nodes))
# --- Case 1: passive star (Y) memristors at each node -> still linear (Y-Delta)
def solve(Va,Vb,Vc,g):
    Ic=np.zeros(N)
    for (i,j) in nodes:
        k=i-j+2; ga,gb,gc=g[(i,j)]
        Vn=(ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        Ic[k]+=gc*(Vn-Vc[k])
    return Ic
g={n:rng.uniform(0.1,1,3) for n in nodes}
x,y=rng.normal(size=N),rng.normal(size=N); z=np.zeros(N)
lin = solve(x+y,z,z,g) - (solve(x,z,z,g)+solve(y,z,z,g))
print("superposition error (passive Y network):",np.abs(lin).max())
# --- Case 2: 3-terminal triode device: I = w_ij * Vb_j * Va_i into c-line (virtual ground)
w={n:1.0 for n in nodes}
Ic=np.zeros(N)
for (i,j) in nodes: Ic[i-j+2]+=w[(i,j)]*x[i]*y[j]
ref=np.array([sum(x[i]*y[i-l] for i in range(N) if 0<=i-l<N) for l in range(-2,3)])
print("tri-grid output :",np.round(Ic,4))
print("cross-corr lags -2..2:",np.round(ref,4))
