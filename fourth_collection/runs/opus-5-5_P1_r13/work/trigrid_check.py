import numpy as np
n=5; S=6
triples=[(i,j,S-i-j) for i in range(n) for j in range(n) if 0<=S-i-j<n]
print("triple junctions:",len(triples))
rng=np.random.default_rng(0)
x=rng.normal(size=n); z=rng.normal(size=n)
# multiplicative junction, unit weight: current into b_j = sum x_i z_k
y=np.zeros(n)
for i,j,k in triples: y[j]+=x[i]*z[k]
print("tri-grid  :",np.round(y[::-1],6))
print("conv same :",np.round(np.convolve(x,z,'same'),6))
