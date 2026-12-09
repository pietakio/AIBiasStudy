import numpy as np

# Tri-grid: a-rails i=0..Na-1 (inputs), c-rails k=0..Na+Nh-2 (outputs, virtual gnd)
# Junction (i,j) connects a-rail i to c-rail k=i+j, with conductance G[i,j] = h[j]
rng = np.random.default_rng(7)
Na, Nh = 5, 5
x = rng.uniform(-1, 1, Na)          # input voltages on a-rails
h = rng.uniform(0.1, 1.0, Nh)       # kernel stored as conductances (mS, say)
Nc = Na + Nh - 1

# Build full nodal (Laplacian) solve: nodes = a-rails + c-rails.
# a-rails driven (Dirichlet), c-rails held at 0 V by ideal TIAs (Dirichlet too),
# then output current = sum of branch currents into each c-rail.
Gb = np.zeros((Na, Nc))             # branch conductance a_i -- c_{i+j}
for i in range(Na):
    for j in range(Nh):
        Gb[i, i + j] += h[j]

V_a = x
V_c = np.zeros(Nc)                   # virtual ground
# Current flowing INTO c-rail k (collected by TIA):
I_c = np.array([sum(Gb[i, k] * (V_a[i] - V_c[k]) for i in range(Na)) for k in range(Nc)])

print("Kirchhoff output  I_c :", np.round(I_c, 6))
print("numpy convolve  h * x :", np.round(np.convolve(x, h), 6))
print("max |error|           :", np.max(np.abs(I_c - np.convolve(x, h))))

# Bonus: same input, b-port doing a dense MVM simultaneously
A = rng.uniform(0.1, 1.0, (Na, Na))  # a-b junction conductances
I_b = A.T @ x
print("\nSimultaneous b-port readout A^T x:", np.round(I_b, 4))
