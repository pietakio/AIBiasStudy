"""
Tri-grid exploration: three wire families A, B, C at 60 degrees.
In a triangular lattice, line a (family A), line b (family B) and line c (family C)
meet at a single point iff a + b + c = 0  ->  node (a, b) touches C-line c = -(a+b).
So there are ~N^2 triple-junctions (a 2D set), not N^3.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 6

# ---------- Case 1: two-terminal memristors only (Y-star at each junction) ----------
# Each junction: floating centre node tied to line a, b, c through g_a, g_b, g_c.
# C lines held at virtual ground (0 V); we read the current into each C line.
ga, gb, gc = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))

def out_star(VA, VB):
    I = np.zeros(2 * N - 1)                  # C-lines indexed by s = a+b in 0..2N-2
    for a in range(N):
        for b in range(N):
            vm = (ga[a, b] * VA[a] + gb[a, b] * VB[b]) / (ga[a, b] + gb[a, b] + gc[a, b])
            I[a + b] += gc[a, b] * vm
    return I

x, y = rng.normal(size=N), rng.normal(size=N)
bilinear_part = out_star(x, y) - out_star(x, 0 * y) - out_star(0 * x, y)
print("Case 1 (2-terminal): max |bilinear part| =", np.abs(bilinear_part).max())
print("  -> purely linear: same class of computation as an ordinary crossbar\n")

# ---------- Case 2: three-terminal memristive element at each junction ----------
# Idealised memtransistor: gate on A-line, source on B-line, drain on C-line (virtual gnd)
# I = w_ab * f(V_a) * V_b, with f ~ linear in the gate's operating window.
W = np.ones((N, N))                           # uniform weights
def out_3term(VA, VB, W):
    I = np.zeros(2 * N - 1)
    for a in range(N):
        for b in range(N):
            I[a + b] += W[a, b] * VA[a] * VB[b]
    return I

print("Case 2 (3-terminal, uniform weights) vs np.convolve:")
print("  max diff =", np.abs(out_3term(x, y, W) - np.convolve(x, y)).max())
print("  -> the triangular geometry *is* a convolution, by wiring alone\n")

# Programmable weights: z_c = x^T W_c y, where W_c lives on the anti-diagonal a+b=c
Wr = rng.uniform(0, 1, (N, N))
z = out_3term(x, y, Wr)
c = 4
Wc = np.zeros((N, N)); idx = [(a, c - a) for a in range(N) if 0 <= c - a < N]
for a, b in idx: Wc[a, b] = Wr[a, b]
print("Case 2 (programmable): z_c == x^T W_c y ?", np.isclose(z[c], x @ Wc @ y))
print(f"  parameters: {N*N} devices -> N^2, vs N^3 = {N**3} for a full bilinear tensor")
