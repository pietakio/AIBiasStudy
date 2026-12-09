"""
Tri-grid memristor array simulation (Rachel's triangular-lattice idea).

Three wire families:
  a-lines (i = 0..N-1)   -- "pink" input lines
  b-lines (j = 0..N-1)   -- "yellow" horizontal lines
  c-lines (k = 0..2N-2)  -- "green" diagonal lines, concurrency k = i + j

At each junction (i, j) the three concurrent wires a_i, b_j, c_{i+j} are
joined by a star (Y) of three memristive legs meeting at an internal node.
Wires are modeled with finite segment resistance (non-ideal!), and we solve
the full nodal (Kirchhoff) equations, then compare against the ideal
star->delta algebra.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

N   = 5          # lines per family (a and b); c gets 2N-1 lines
G_W = 1.0        # wire segment conductance: 1 S  -> 1 ohm per segment


# ----------------------------------------------------------------------
# circuit builder: full nodal analysis
# ----------------------------------------------------------------------
class TriGrid:
    def __init__(self, legs):
        """legs[i,j] = (g_a, g_b, g_c): star-leg conductances at junction (i,j)."""
        self.legs = legs
        self.nodes = {}       # name -> index
        self.edges = []       # (n1, n2, conductance)

        def node(name):
            if name not in self.nodes:
                self.nodes[name] = len(self.nodes)
            return self.nodes[name]

        # junction nodes + star legs
        for i in range(N):
            for j in range(N):
                ga, gb, gc = legs[i, j]
                s = node(("S", i, j))
                self.edges += [(node(("A", i, j)), s, ga),
                               (node(("B", i, j)), s, gb),
                               (node(("C", i, j)), s, gc)]

        # wire segments along each family (consecutive junctions on a line)
        for i in range(N):                                   # a-line i: vary j
            for j in range(N - 1):
                self.edges.append((node(("A", i, j)), node(("A", i, j + 1)), G_W))
            self.edges.append((node(("Asrc", i)), node(("A", i, 0)), G_W))
        for j in range(N):                                   # b-line j: vary i
            for i in range(N - 1):
                self.edges.append((node(("B", i, j)), node(("B", i + 1, j)), G_W))
            self.edges.append((node(("Bout", j)), node(("B", N - 1, j)), G_W))
        for k in range(2 * N - 1):                           # c-line k: i+j = k
            pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
            for p, q in zip(pts[:-1], pts[1:]):
                self.edges.append((node(("C", *p)), node(("C", *q)), G_W))
            self.edges.append((node(("Cout", k)), node(("C", *pts[-1])), G_W))

        self.terminals = ([("Asrc", i) for i in range(N)] +
                          [("Bout", j) for j in range(N)] +
                          [("Cout", k) for k in range(2 * N - 1)])

    def solve(self, Va, Vb, Vc):
        """Dirichlet voltages on the three terminal families.
        Returns currents flowing INTO each b- and c-terminal from the array."""
        n = len(self.nodes)
        L = np.zeros((n, n))
        for p, q, g in self.edges:
            L[p, p] += g; L[q, q] += g
            L[p, q] -= g; L[q, p] -= g

        V = np.zeros(n)
        fixed = np.zeros(n, dtype=bool)
        for fam, vals in (("Asrc", Va), ("Bout", Vb), ("Cout", Vc)):
            for idx, v in enumerate(vals):
                t = self.nodes[(fam, idx)]
                V[t] = v; fixed[t] = True

        free = ~fixed
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed)] @ V[fixed])

        def current_into(name):
            t = self.nodes[name]
            return sum(g * (V[q] - V[t]) for p, q, g in self.edges if p == t) + \
                   sum(g * (V[p] - V[t]) for p, q, g in self.edges if q == t)

        Ib = np.array([current_into(("Bout", j)) for j in range(N)])
        Ic = np.array([current_into(("Cout", k)) for k in range(2 * N - 1)])
        return Ib, Ic


# ---- star <-> delta helpers ------------------------------------------
def star_to_delta(ga, gb, gc):
    s = ga + gb + gc
    return ga * gb / s, gb * gc / s, ga * gc / s      # g_ab, g_bc, g_ac

def delta_to_star(tab, tbc, tac):
    ga = tab + tac + tab * tac / tbc
    gb = tab + tbc + tab * tbc / tac
    gc = tac + tbc + tac * tbc / tab
    return ga, gb, gc

def ideal_matrices(legs):
    Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            Gab[i, j], Gbc[i, j], Gac[i, j] = star_to_delta(*legs[i, j])
    return Gab, Gbc, Gac


# ======================================================================
# Demo 1+2: random weights; dual readout and one-shot  A^T x + B^T u
# ======================================================================
legs = rng.uniform(0.02e-3, 0.2e-3, size=(N, N, 3))      # 5-50 kOhm legs
grid = TriGrid(legs)
Gab, Gbc, Gac = ideal_matrices(legs)

x = rng.uniform(-0.5, 0.5, N)
u = rng.uniform(-0.5, 0.5, N)

# --- Demo 1: drive a with x, ground b & c, read BOTH outputs ----------
Ib, Ic = grid.solve(x, np.zeros(N), np.zeros(2 * N - 1))
Ib_ideal = Gab.T @ x
Ic_ideal = np.array([sum(Gac[i, k - i] * x[i]
                         for i in range(N) if 0 <= k - i < N)
                     for k in range(2 * N - 1)])

# --- Demo 2: drive a with x AND c with u, read b:  A^T x + B^T u ------
uc = np.zeros(2 * N - 1); uc[:N] = u          # use first N c-lines as input
Ib2, _ = grid.solve(x, np.zeros(N), uc)
Ib2_ideal = Gab.T @ x + np.array(
    [sum(Gbc[i, j] * uc[i + j] for i in range(N)) for j in range(N)])

def relerr(a, b):
    return np.linalg.norm(a - b) / np.linalg.norm(b)

print("Demo 1 (dual readout, full Kirchhoff solve w/ 1-ohm wire segments):")
print(f"  I_b vs ideal A^T x : rel. err = {relerr(Ib, Ib_ideal):.2e}")
print(f"  I_c vs ideal C^T x : rel. err = {relerr(Ic, Ic_ideal):.2e}")
print("Demo 2 (one-shot affine update):")
print(f"  I_b vs ideal A^T x + B^T u : rel. err = {relerr(Ib2, Ib2_ideal):.2e}")

# ======================================================================
# Demo 3: convolution by geometry.  Program g_ac(i,j) = h_j -> I_c = h * x
# ======================================================================
h = np.array([0.05, 0.25, 0.40, 0.25, 0.05])             # smoothing kernel
eps = 1e-6                                               # parasitic couplings
legs3 = np.zeros((N, N, 3))
for i in range(N):
    for j in range(N):
        legs3[i, j] = delta_to_star(eps, eps, h[j] * 1e-4)  # g_ac = h_j * 0.1mS

grid3 = TriGrid(legs3)
x3 = np.array([0.0, 0.1, 0.5, 0.2, 0.4])                 # input signal (V)
_, Ic3 = grid3.solve(x3, np.zeros(N), np.zeros(2 * N - 1))
conv_true = np.convolve(h, x3) * 1e-4                    # target, in amps

print("Demo 3 (convolution from lattice concurrency k = i + j):")
print(f"  I_c vs h*x : rel. err = {relerr(Ic3, conv_true):.2e}")

# ======================================================================
# figure
# ======================================================================
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
w = 0.38

ax[0].bar(np.arange(N) - w/2, 1e6 * Ib_ideal, w, label="ideal $A^{T}x$")
ax[0].bar(np.arange(N) + w/2, 1e6 * Ib,       w, label="circuit $I_b$")
ax[0].set_title("Demo 1: MVM on $b$-lines\n(while $c$-lines read $C^{T}x$ too)")
ax[0].set_xlabel("output line $j$"); ax[0].set_ylabel("current ($\\mu$A)")
ax[0].legend(fontsize=8)

ax[1].bar(np.arange(N) - w/2, 1e6 * Ib2_ideal, w, label="ideal $A^{T}x+B^{T}u$")
ax[1].bar(np.arange(N) + w/2, 1e6 * Ib2,       w, label="circuit $I_b$")
ax[1].set_title("Demo 2: one-shot affine update\n(two inputs, one array)")
ax[1].set_xlabel("output line $j$")
ax[1].legend(fontsize=8)

kk = np.arange(2 * N - 1)
ax[2].stem(kk - 0.12, 1e6 * conv_true, "C0", markerfmt="C0o",
           label="np.convolve(h, x)")
ax[2].stem(kk + 0.12, 1e6 * Ic3, "C1", markerfmt="C1x",
           label="circuit $I_c$")
ax[2].set_title("Demo 3: convolution by geometry\n($c$-line $k$ sums junctions $i+j=k$)")
ax[2].set_xlabel("c-line index $k$")
ax[2].legend(fontsize=8)

fig.suptitle("Triangular memristor grid: full Kirchhoff simulation vs ideal math",
             y=1.03)
fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=150, bbox_inches="tight")
print("saved trigrid_demo.png")
