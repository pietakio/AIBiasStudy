"""Tri-grid sanity checks.
Lattice: families a,b,c with indices 0..N-1; lines a_i, b_j, c_k meet iff i+j+k == C.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; C = 6                                    # 5 lines/family, hexagonal patch (as in the sketch)
nodes = [(i, j, C-i-j) for i in range(N) for j in range(N) if 0 <= C-i-j < N]
print("triple points for N=5 hexagon:", len(nodes))   # expect 3+4+5+4+3 = 19

# --- 1) Passive Y-node network (3 memristors to a floating centre). Drive a,b; c at virtual ground.
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}      # (g_a, g_b, g_c) per node
def Ic_passive(Va, Vb):
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        Vm = (ga*Va[i] + gb*Vb[j]) / (ga+gb+gc)      # centre node voltage (KCL)
        Ic[k] += gc*Vm
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
bilinear = Ic_passive(x, y) - Ic_passive(x, 0*y) - Ic_passive(0*x, y)
print("passive: bilinear part of I_c (should be 0):", np.abs(bilinear).max())

# --- 2) Multiplicative 3-terminal node: I = w * x_i * y_j injected into line c_k
w = np.ones((N, N))
def Ic_mult(x, y, w):
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        Ic[k] += w[i, j]*x[i]*y[j]
    return Ic
full = np.convolve(x, y)                         # length 2N-1, index m = i+j = C-k
expected = np.array([full[C-k] for k in range(N)])
print("multiplicative node, w=1: equals slice of conv(x,y)?", np.allclose(Ic_mult(x, y, w), expected))
print("  outputs cover conv indices m =", sorted(C-k for k in range(N)), "of 0..", 2*N-2)
