"""Tri-grid resistive network: three wire families A, B, C (N lines each).
At each (a,b,c) triple point, a 'star' of 3 memristors joins the three wires
to a small internal node. We test: (1) is the output linear in the inputs?
(2) is it equivalent to a purely pairwise (2-family) network?"""
import numpy as np, sympy as sp, itertools
rng = np.random.default_rng(0)

# (1) Star with 3 two-terminal devices == delta of pairwise conductances (Y-Delta)
ga, gb, gc, Va, Vb, Vc = sp.symbols('g_a g_b g_c V_a V_b V_c', positive=True)
Vn = (ga*Va + gb*Vb + gc*Vc)/(ga+gb+gc)          # internal node (KCL)
Ic_star = sp.simplify(gc*(Vn - Vc))              # current into wire C
G_ab, G_ac, G_bc = ga*gb/(ga+gb+gc), ga*gc/(ga+gb+gc), gb*gc/(ga+gb+gc)
Ic_delta = G_ac*(Va-Vc) + G_bc*(Vb-Vc)
print("Star == pairwise delta:", sp.simplify(Ic_star - Ic_delta) == 0)

# (2) Full network: drive A and B, hold C at virtual ground, read I_C.
N = 4
triples = [t for t in itertools.product(range(N), repeat=3) if sum(t) % N == 0]  # triangular-lattice-like incidences
g = {t: rng.uniform(0.1, 1.0, 3) for t in triples}   # (g_a, g_b, g_c) per star

def read_C(VA, VB):
    IC = np.zeros(N)
    for (a, b, c), (x, y, z) in g.items():
        vn = (x*VA[a] + y*VB[b] + z*0.0)/(x+y+z)
        IC[c] += z*vn                              # current into C wire (virtual gnd)
    return IC

VA1, VA2, VB1, VB2 = (rng.normal(size=N) for _ in range(4))
# Superposition test: f(A1+A2, B1+B2) == f(A1,0)+f(A2,0)+f(0,B1)+f(0,B2)?
lhs = read_C(VA1+VA2, VB1+VB2)
rhs = read_C(VA1,0*VB1)+read_C(VA2,0*VB1)+read_C(0*VA1,VB1)+read_C(0*VA1,VB2)
print("Superposition holds (no A*B cross term):", np.allclose(lhs, rhs))
# => I_C = M_AC^T V_A + M_BC^T V_B : two ordinary matrix-vector products summed,
#    i.e. one ordinary crossbar of size (2N x N). No bilinear sum_ij T_ijk a_i b_j.
