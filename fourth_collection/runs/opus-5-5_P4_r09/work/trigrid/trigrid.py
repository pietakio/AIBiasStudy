import numpy as np
N=5
# a_i x b_j crossings; c-line through (i,j) is k = i - j + 2 (read off Richard's labels)
nodes=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple nodes:",len(nodes))
for j in reversed(range(N)):
    print(f"b{j}: "," ".join(f"R{i}{j}" for i,jj,k in nodes if jj==j))
# hexagon = centre slice of the 5x5x5 cube: i + (4-j) + (4-k) = 6
print("all on plane i+j'+k'=6:",all(i+(4-j)+(4-k)==6 for i,j,k in nodes))

# ideal gated junction: I(node) = kappa * V_a * V_c  flowing into b-line
rng=np.random.default_rng(0)
x=rng.normal(size=N)   # signal on a-lines
w=rng.normal(size=N)   # kernel on c-lines (live voltages, nothing written)
I_b=np.zeros(N)
for i,j,k in nodes: I_b[j]+=x[i]*w[k]
# compare with banded Toeplitz / cross-correlation: y_j = sum_i x_i w_{i-j+2}
ref=np.array([sum(x[i]*w[i-j+2] for i in range(N) if 0<=i-j+2<N) for j in range(N)])
print("tri-grid  I_b:",np.round(I_b,4))
print("correlation  :",np.round(ref,4))
print("numpy 'same' correlate:",np.round(np.correlate(x,w,'same'),4))
