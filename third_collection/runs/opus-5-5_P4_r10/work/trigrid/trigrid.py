import numpy as np, itertools
N=5
# --- 1. Read the drawing's labelling: R_ij = a_i x b_j, which c_k passes through? ---
# Triangular lattice: b_j horizontal (n=j), c_k ascending (m=k-2), a_i descending (m+n=i-2)
triples=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple points:",len(triples),"of",N*N,"a-b crossings")
print("double-only:",[f"R{i}{j}" for i in range(N) for j in range(N) if not 0<=i-j+2<N])

# --- 2. Passive linear nodes (star of 3 conductances per triple point): superposition holds ---
rng=np.random.default_rng(0)
g=rng.uniform(0.1,1,(len(triples),3))
def outputs(Va,Vc):
    # b-lines held at virtual ground; each node voltage = weighted avg of its 3 wires
    Ib=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in zip(triples,g):
        vn=(ga*Va[i]+gc*Vc[k])/(ga+gb+gc)
        Ib[j]+=gb*vn
    return Ib
x,y=rng.normal(size=N),rng.normal(size=N)
print("linear: I(x,y) - I(x,0) - I(0,y) =",np.abs(outputs(x,y)-outputs(x,0*y)-outputs(0*x,y)).max())

# --- 3. Multiplicative 3-terminal nodes (I ~ G * Va * Vc, e.g. memtransistor in linear region) ---
def tri(G,x,y):
    z=np.zeros(N)
    for (i,j,k) in triples: z[j]+=G[i,j]*x[i]*y[k]
    return z
G=np.ones((N,N))
yr=y[::-1]                         # re-index c lines right-to-left
full=np.convolve(x,yr)              # length 9
print("uniform tri-grid  :",np.round(tri(G,x,y),4))
print("np.convolve window:",np.round(full[2:7],4))
