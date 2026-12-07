import numpy as np
N=5; rng=np.random.default_rng(0)
# nodes: a-index i, b-index j, c-index k = i - j + 2 (Rachel's labelling), keep 0<=k<N
nodes=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("nodes in hexagon:",len(nodes))
x=rng.normal(size=N); y=rng.normal(size=N)
# ideal 3-terminal node, uniform conductance: I_k = sum x_i*y_j over nodes on c-line k
I=np.zeros(N)
for i,j,k in nodes: I[k]+=x[i]*y[j]
full=np.correlate(x,y,'full')       # lags -(N-1)..(N-1)
print(np.allclose(I, full[N-1-2:N-1+3]))   # lags -2..2 = band
