import numpy as np
rng = np.random.default_rng(0)
N, c0 = 5, 2                     # 5 lines per family; offset so k = i - j + 2

# Triple points: a_i, b_j, c_k concurrent where k = i - j + c0 and 0<=k<N
nodes = [(i, j, i - j + c0) for i in range(N) for j in range(N) if 0 <= i - j + c0 < N]
print("triple-junctions:", len(nodes))        # sketch's shaded hexagon
print("a-b crossings without a c-line:", sorted(set((i,j) for i in range(N) for j in range(N)) - {(i,j) for i,j,_ in nodes}))

# Model: gated 3-terminal device, a-b channel, c = gate, linearized: g = w*(g0 + beta*Vc)
x = rng.normal(size=N)   # V_a inputs
y = rng.normal(size=N)   # V_c (gate) inputs
z = rng.normal(size=N)
W = np.ones((N, N))      # uniform weights first

def readout_b(x, y, W, beta=1.0, g0=0.0):
    I = np.zeros(N)
    for i, j, k in nodes:
        I[j] += W[i, j] * (g0 + beta * y[k]) * x[i]
    return I

# Bilinear part with uniform weights = cross-correlation of x and y (lag j - c0, truncated by the window)
I_b = readout_b(x, y, W)
ref = np.array([sum(x[i]*y[i-j+c0] for i in range(N) if 0 <= i-j+c0 < N) for j in range(N)])
print("b-readout == windowed cross-correlation:", np.allclose(I_b, ref))

# Rotate roles: sense a, inputs on b and c -> sum over j+k = i + c0 -> convolution
I_a = np.zeros(N)
for i, j, k in nodes:
    I_a[i] += z[j] * y[k]
full = np.convolve(z, y)                        # index j+k
print("a-readout == convolution slice:", np.allclose(I_a, full[c0:c0+N]))

# Tensor view: T_ijk = W_ij * delta(k - i + j - c0): N^2-ish support in an N^3 tensor
T = np.zeros((N, N, N))
for i, j, k in nodes: T[i, j, k] = rng.normal()
print("tensor nonzeros / N^3 =", int((T != 0).sum()), "/", N**3)
# Hexagon size scaling for N = 2m+1: 3m(m+1)+1 ~ 3N^2/4
for N_ in (5, 33, 129):
    m = (N_-1)//2; print(f"N={N_}: junctions={3*m*(m+1)+1}, 3N^2/4={3*N_**2/4:.0f}, N^2={N_**2}")
