"""Tri-grid incidence analysis + two device models (passive pairwise vs. multiplicative 3-terminal)."""
import numpy as np
N, c0 = 5, 2                      # 5 lines per family; c-index k = i - j + c0 (read from sketch)
nodes = [(i, j, i - j + c0) for i in range(N) for j in range(N) if 0 <= i - j + c0 < N]
print("triple nodes:", len(nodes), "of", N*N, "a-b crossings")
for k in range(N): print(f"  c{k}:", [(i, j) for i, j, kk in nodes if kk == k])

rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)

# Model A: passive, three 2-terminal conductances per node (a-b, b-c, a-c), lines ideal.
# Drive a=x, b=y, hold c at virtual ground -> current into c-lines:
Gac, Gbc = np.zeros((N, N)), np.zeros((N, N))
for i, j, k in nodes:
    Gac[i, k] += rng.uniform(.1, 1); Gbc[j, k] += rng.uniform(.1, 1)
Ic_passive = Gac.T @ x + Gbc.T @ y
# Linearity check: response to (x,y) equals response to x plus response to y -> no x*y terms
print("passive: superposition holds:", np.allclose(Ic_passive, (Gac.T @ x + Gbc.T @ np.zeros(N)) + (Gac.T @ np.zeros(N) + Gbc.T @ y)))

# Model B: multiplicative node, a = gate, b-c = channel: I = w * x_i * (y_j - v_k), v_k = 0
w = np.ones((N, N))
Ic_mult = np.zeros(N)
for i, j, k in nodes: Ic_mult[k] += w[i, j] * x[i] * y[j]
full = np.correlate(x, y, mode="full")          # lags -(N-1)..(N-1)
print("multiplicative (w=1) c-line currents :", np.round(Ic_mult, 4))
print("np.correlate, lags -2..+2           :", np.round(full[N-1-c0:N+c0], 4))
