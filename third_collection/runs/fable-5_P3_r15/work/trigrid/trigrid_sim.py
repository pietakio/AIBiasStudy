import numpy as np
rng = np.random.default_rng(7)
N = 5; K = 2*N - 1   # junction grid NxN, c-lines indexed k = i+j in 0..K-1

# Each junction (i,j) = a 3-leg star: conductances to lines a_i, b_j, c_{i+j}
ga, gb, gc = rng.uniform(0.2, 1.0, (3, N, N))

def solve_currents(x, y):
    """Full nodal (Kirchhoff) solve: junction center nodes are floating unknowns,
    a-lines driven at x, b-lines at y, c-lines at virtual ground."""
    I_c = np.zeros(K)
    for i in range(N):
        for j in range(N):
            # KCL at floating star center: (ga+gb+gc)Vn = ga*x_i + gb*y_j + gc*0
            Vn = (ga[i,j]*x[i] + gb[i,j]*y[j]) / (ga[i,j]+gb[i,j]+gc[i,j])
            I_c[i+j] += gc[i,j] * Vn      # current delivered into c-line k=i+j
    return I_c

x, y = rng.standard_normal(N), rng.standard_normal(N)

# (1) Linearity check: extract effective matrices by probing with unit vectors
Ma = np.column_stack([solve_currents(np.eye(N)[i], np.zeros(N)) for i in range(N)])
Mb = np.column_stack([solve_currents(np.zeros(N), np.eye(N)[j]) for j in range(N)])
print("I_c == Ma@x + Mb@y ?", np.allclose(solve_currents(x,y), Ma@x + Mb@y))
print("\nEffective matrix Ma (rows = c-lines k, cols = a-lines i):")
print(np.array2string(Ma, precision=2, suppress_small=True))

# (2) Structure check: support of Ma should be exactly the band k-i in [0, N-1]
support_ok = all((Ma[k,i]!=0) == (0 <= k-i <= N-1) for k in range(K) for i in range(N))
print("\nBanded 'convolution support' (nonzero iff j=k-i exists)?", support_ok)

# (3) ACTIVE junctions: 3-terminal gated device (memtransistor-style),
# small-signal current into c:  I = gm * Va_i * Vb_j  -> bilinear!
gm = 1.0
I_bilinear = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_bilinear[i+j] += gm * x[i] * y[j]
print("\nActive tri-grid output   :", np.round(I_bilinear, 4))
print("np.convolve(x, y)        :", np.round(np.convolve(x, y), 4))
print("Tri-grid computes x*y (convolution)?", np.allclose(I_bilinear, np.convolve(x,y)))
