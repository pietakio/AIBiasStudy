import numpy as np
N=5
# Richard's labelling: a_i (red, down-right), b_j (yellow, horizontal), c_k (green, up-right)
# read off the drawing: R00->c2, R20->c4, R02->c0  =>  k = i - j + 2
nodes=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple nodes:",len(nodes))
print("a-b crossings with no c-line (outside hexagon):",
      [f"R{i}{j}" for i in range(N) for j in range(N) if not 0<=i-j+2<N])
for name,idx in [("a",0),("b",1),("c",2)]:
    print(f"nodes per {name}-line:",[sum(1 for n in nodes if n[idx]==m) for m in range(N)])

rng=np.random.default_rng(1)
a,b,c=rng.normal(size=(3,N))

# --- 1. gated/multiplicative node: I = G * a_i * c_k, collected on b_j
Ib=np.zeros(N)
for i,j,k in nodes: Ib[j]+=a[i]*c[k]
full=np.correlate(c,a,mode='full')       # lags -4..4
print("\nb-line currents      :",np.round(Ib,4))
print("xcorr(a,c), lags -2..2:",np.round(full[N-1-2:N-1+3][::-1],4))
# a-lines: sum over j+k=i+2 of b_j c_k  -> convolution
Ia=np.zeros(N)
for i,j,k in nodes: Ia[i]+=b[j]*c[k]
print("a-line (b,c inputs)  :",np.round(Ia,4))
print("conv(b,c)[2:7]       :",np.round(np.convolve(b,c)[2:7],4))

# --- 2. passive Y node (three memristors to a floating centre): Kron reduction
L=3*N; M=len(nodes)
G=np.zeros((L+M,L+M))
g=rng.uniform(0.5,2,size=(M,3))
for n,(i,j,k) in enumerate(nodes):
    for f,line in enumerate((i,N+j,2*N+k)):
        x=g[n,f]; u,v=line,L+n
        G[u,u]+=x;G[v,v]+=x;G[u,v]-=x;G[v,u]-=x
Y=G[:L,:L]-G[:L,L:]@np.linalg.solve(G[L:,L:],G[L:,:L])   # terminal admittance
print("\npassive: symmetric (reciprocal)?",np.allclose(Y,Y.T),
      "| rank",np.linalg.matrix_rank(Y),"of",L)
Gab=-Y[:N,N:2*N]
print("passive a->b transfer (zeros = no shared node):\n",np.round(Gab,3))
