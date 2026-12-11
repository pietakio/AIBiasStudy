import numpy as np, itertools
n=5
# Nodes from the drawing: a-line i, b-line j, c-line k = i - j + 2, all in 0..4
nodes=[(i,j,i-j+2) for i in range(n) for j in range(n) if 0<=i-j+2<n]
print("node count:",len(nodes))
rng=np.random.default_rng(0)

# --- Passive case: each node = 3 memristors (to a, b, c wire) meeting at a floating island (Y)
g={nd:rng.uniform(0.1,1,3) for nd in nodes}
def currents(Va,Vb,Vc):
    Ia,Ib,Ic=np.zeros(n),np.zeros(n),np.zeros(n)
    for (i,j,k),(ga,gb,gc) in g.items():
        Vn=(ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)   # island voltage
        Ia[i]+=ga*(Vn-Va[i]); Ib[j]+=gb*(Vn-Vb[j]); Ic[k]+=gc*(Vn-Vc[k])
    return Ia,Ib,Ic
x,y,z=rng.normal(size=(3,n))
Ib1=currents(x,np.zeros(n),np.zeros(n))[1]; Ib2=currents(np.zeros(n),np.zeros(n),y)[1]
print("passive superposition holds:",np.allclose(currents(x,np.zeros(n),y)[1],Ib1+Ib2))
# effective a->b matrix equals Y-Delta value ga*gb/S
Gab=np.zeros((n,n))
for (i,j,k),(ga,gb,gc) in g.items(): Gab[i,j]=ga*gb/(ga+gb+gc)
print("Y-Delta matrix reproduces I_b:",np.allclose(Ib1,Gab.T@x))

# --- Gated case: c-line acts as a gate, device current ~ w_ij * V_c * V_a (triode-like)
w={nd:1.0 for nd in nodes}
Ib=np.zeros(n)
for (i,j,k) in nodes: Ib[j]+=w[(i,j,k)]*x[i]*y[k]
full=np.correlate(np.r_[x], np.r_[y], mode='full')  # reference correlation
ref=np.array([sum(x[i]*y[i-j+2] for i in range(n) if 0<=i-j+2<n) for j in range(n)])
print("gated tri-grid output == windowed cross-correlation:",np.allclose(Ib,ref))
print("bilinear (scales as product):",np.allclose(
    [sum(2*x[i]*3*y[k] for (i,jj,k) in nodes if jj==j) for j in range(n)],6*Ib))
