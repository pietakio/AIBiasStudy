import numpy as np
N=5; off=2
# nodes from Rachel's sketch: R_{i,j} = (a_i, b_j); third line c_k with k = i - j + 2
nodes=[(i,j,i-j+off) for i in range(N) for j in range(N) if 0<=i-j+off<N]
print("node count:",len(nodes))
for j in reversed(range(N)):
    print(f"b{j}: "+"  ".join(f"R{i}{jj}(c{k})" for i,jj,k in nodes if jj==j))

rng=np.random.default_rng(0)
Vb=rng.normal(size=N); Vc=rng.normal(size=N)

# (1) Ideal 3-terminal multiplicative device (memtransistor-like, I = G*Vgate*Vds),
#     uniform G, gate on c, drive on b, read current into a-lines (virtual ground)
Ia=np.zeros(N)
for i,j,k in nodes: Ia[i]+=Vb[j]*Vc[k]
# compare with a discrete convolution/correlation
full=np.zeros(2*N-1)
for j in range(N):
    for k in range(N): full[j-k+N-1]+=Vb[j]*Vc[k]   # i = j - k + 2  -> correlation-type sum
print("\nI_a from tri-grid        :",np.round(Ia,4))
print("cross-correlation (middle):",np.round(full[N-1-off:N-1-off+N],4))

# (2) Linear passive Y-junction at each node: superposition holds => no Vb*Vc term ever.
def solve_linear(Vb,Vc,g=(1.0,1.0,1.0)):
    ga,gb,gc=g; Ia=np.zeros(N)
    for i,j,k in nodes:   # a held at 0 V (virtual ground); centre node voltage:
        Vm=(gb*Vb[j]+gc*Vc[k])/(ga+gb+gc); Ia[i]+=ga*Vm
    return Ia
x=solve_linear(Vb,np.zeros(N))+solve_linear(np.zeros(N),Vc)
print("\nlinear Y-grid superposition error:",np.abs(solve_linear(Vb,Vc)-x).max())
