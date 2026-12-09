import numpy as np, itertools
n, N = 5, 6                      # 5 lines per family, nodes where i+j+k = N
nodes = [(i,j,N-i-j) for i in range(n) for j in range(n) if 0 <= N-i-j < n]
print("nodes:", len(nodes))      # should be 19 = hexagon of side 3
rng = np.random.default_rng(0)
x, y = rng.normal(size=n), rng.normal(size=n)

# multiplicative node, all weights 1: current into c-line k = sum over its nodes of x_i*y_j
z = np.zeros(n)
for i,j,k in nodes: z[k] += x[i]*y[j]
conv_same = np.convolve(x, y, 'same')          # coefficients i+j = 2..6
print("tri-grid c-lines (reversed):", np.round(z[::-1],4))
print("np.convolve(x,y,'same')    :", np.round(conv_same,4))

# with arbitrary node weights: forward + both gradients are the same tensor, rotated
w = {nd: rng.normal() for nd in nodes}
def contract(out, a, b):   # out in {0,1,2}; a,b are the other two vectors in index order
    r = np.zeros(n)
    for nd in nodes:
        others = [m for m in range(3) if m != out]
        r[nd[out]] += w[nd]*a[nd[others[0]]]*b[nd[others[1]]]
    return r
def T(x,y,z): return sum(w[nd]*x[nd[0]]*y[nd[1]]*z[nd[2]] for nd in nodes)
d = rng.normal(size=n)                          # upstream gradient on c-lines
gx = contract(0, y, d); gy = contract(1, x, d)
eps=1e-6
num_gx = np.array([(T(x+eps*np.eye(n)[i],y,d)-T(x-eps*np.eye(n)[i],y,d))/(2*eps) for i in range(n)])
print("grad wrt x via a-line readout matches autodiff:", np.allclose(gx, num_gx))
num_gw = {nd: x[nd[0]]*y[nd[1]]*d[nd[2]] for nd in nodes}
print("weight gradient at node (i,j,k) = x_i*y_j*d_k  (local three-factor rule)")
