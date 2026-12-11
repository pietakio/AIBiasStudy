"""
Tri-grid (triangular memristor lattice) nodal-analysis simulator.

Geometry (matching the sketch):
  - N 'a' lines (inputs, one diagonal direction)
  - N 'b' lines (horizontal)
  - N 'c' lines (other diagonal direction)
  - Junctions at (i,j) for i,j in 0..N-1 (a_i crosses b_j).
    The c-line through junction (i,j) is k = i - j + (N//2), if 0<=k<N.
    (Each c_k threads one diagonal of the a-b rhombus -- the incidence constraint.)
  - STAR junction: memristors g_a, g_b, g_c from each wire to a floating
    center node at every junction.

We solve full Kirchhoff nodal equations (no approximations) and compare
against the star-delta prediction  g_eff(a->b) = ga*gb/(ga+gb+gc).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = N // 2

def c_index(i, j):
    k = i - j + OFF
    return k if 0 <= k < N else None

class TriGrid:
    def __init__(self, ga, gb, gc):
        # ga, gb, gc: NxN arrays of arm conductances at each junction (i,j)
        self.ga, self.gb, self.gc = ga.copy(), gb.copy(), gc.copy()
        # node numbering: a:0..N-1, b:N..2N-1, c:2N..3N-1, centers: 3N..3N+N^2-1
        self.na = lambda i: i
        self.nb = lambda j: N + j
        self.nc = lambda k: 2 * N + k
        self.nu = lambda i, j: 3 * N + i * N + j
        self.ntot = 3 * N + N * N

    def laplacian(self):
        L = np.zeros((self.ntot, self.ntot))
        def add(p, q, g):
            L[p, p] += g; L[q, q] += g
            L[p, q] -= g; L[q, p] -= g
        for i in range(N):
            for j in range(N):
                u = self.nu(i, j)
                add(self.na(i), u, self.ga[i, j])
                add(self.nb(j), u, self.gb[i, j])
                k = c_index(i, j)
                if k is not None and self.gc[i, j] > 0:
                    add(self.nc(k), u, self.gc[i, j])
        return L

    def solve(self, fixed):
        """fixed: dict node_index -> voltage. Returns (V, I_into_fixed_nodes)."""
        L = self.laplacian()
        V = np.zeros(self.ntot)
        fidx = np.array(sorted(fixed.keys()))
        uidx = np.array([n for n in range(self.ntot) if n not in fixed])
        V[fidx] = [fixed[n] for n in fidx]
        if len(uidx):
            A = L[np.ix_(uidx, uidx)]
            rhs = -L[np.ix_(uidx, fidx)] @ V[fidx]
            V[uidx] = np.linalg.solve(A, rhs)
        I = L @ V          # current INJECTED by source at each node
        return V, I

    def mvm_two_outputs(self, x):
        """Drive a-lines with x, hold b and c at virtual ground (TIA inputs).
        Returns currents flowing INTO the b and c read-out amplifiers."""
        fixed = {self.na(i): x[i] for i in range(N)}
        fixed.update({self.nb(j): 0.0 for j in range(N)})
        fixed.update({self.nc(k): 0.0 for k in range(N)})
        V, I = self.solve(fixed)
        Ib = np.array([-I[self.nb(j)] for j in range(N)])
        Ic = np.array([-I[self.nc(k)] for k in range(N)])
        return Ib, Ic

    def mvm_floating_c(self, x):
        """Drive a-lines, ground b-lines, leave c-lines FLOATING."""
        fixed = {self.na(i): x[i] for i in range(N)}
        fixed.update({self.nb(j): 0.0 for j in range(N)})
        V, I = self.solve(fixed)
        return np.array([-I[self.nb(j)] for j in range(N)])

    def effective_matrix(self, floating_c=False):
        """A_eff[j,i] = dI_b,j / dV_a,i  (probe with unit vectors)."""
        A = np.zeros((N, N))
        for i in range(N):
            e = np.zeros(N); e[i] = 1.0
            A[:, i] = (self.mvm_floating_c(e) if floating_c
                       else self.mvm_two_outputs(e)[0])
        return A

rng = np.random.default_rng(7)

# ---------- Test 1: verify star-delta prediction (b, c grounded) ----------
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
grid = TriGrid(ga, gb, gc)
A_sim = grid.effective_matrix()

A_pred = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        gck = gc[i, j] if c_index(i, j) is not None else 0.0
        A_pred[j, i] = ga[i, j] * gb[i, j] / (ga[i, j] + gb[i, j] + gck)
err = np.max(np.abs(A_sim - A_pred))
print(f"Test 1  star-delta prediction g_eff = ga*gb/(ga+gb+gc)")
print(f"        max |simulated - predicted| = {err:.3e}  (should be ~0)")

# Two simultaneous outputs: Ib = A x and Ic = C x from the SAME input pass
x = rng.uniform(-1, 1, N)
Ib, Ic = grid.mvm_two_outputs(x)
C_pred = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = c_index(i, j)
        if k is not None:
            C_pred[k, i] += ga[i, j] * gc[i, j] / (ga[i, j] + gb[i, j] + gc[i, j])
print(f"Test 1b two MVMs in one pass: |Ib - A@x| = {np.max(np.abs(Ib - A_pred@x)):.2e}, "
      f"|Ic - C@x| = {np.max(np.abs(Ic - C_pred@x)):.2e}")

# ---------- Test 2: divisive gating of one diagonal by its c-line ----------
ga1 = np.ones((N, N)); gb1 = np.ones((N, N))
sweep = np.logspace(-2, 2, 40)
coupling = []
for g in sweep:
    gcs = np.full((N, N), 1e-9)          # other c arms ~open
    for i in range(N):                    # load arm value g on diagonal k=OFF (i==j)
        gcs[i, i] = g
    A = TriGrid(ga1, gb1, gcs).effective_matrix()
    coupling.append(A[0, 0])              # junction (0,0) sits on that diagonal
coupling = np.array(coupling)
theory = 1.0 / (2.0 + sweep)
print(f"Test 2  gating curve max deviation from 1/(2+gc): "
      f"{np.max(np.abs(coupling - theory)):.3e}")

# ---------- Test 3: floating c-lines => lateral spread along a diagonal ----------
grid3 = TriGrid(np.ones((N, N)), np.ones((N, N)), np.ones((N, N)))
e2 = np.zeros(N); e2[2] = 1.0           # one-hot input on a_2
Ib_grounded, _ = grid3.mvm_two_outputs(e2)
Ib_floating = grid3.mvm_floating_c(e2)
print("Test 3  one-hot input on a_2:")
print("        Ib (c grounded):", np.round(Ib_grounded, 4))
print("        Ib (c floating):", np.round(Ib_floating, 4))

# ---------- Plots ----------
fig, axes = plt.subplots(1, 3, figsize=(14, 4))

ax = axes[0]
ax.loglog(sweep, coupling, 'o', ms=4, label='full KCL simulation')
ax.loglog(sweep, theory, '-', label=r'theory $\frac{g_a g_b}{g_a+g_b+g_c}$')
ax.set_xlabel(r'gate conductance $g_c$'); ax.set_ylabel(r'effective $a\to b$ coupling')
ax.set_title('Third wire divisively gates the junction')
ax.legend(); ax.grid(alpha=0.3, which='both')

ax = axes[1]
gcs = np.full((N, N), 1e-9)
for i in range(N):
    k = c_index(i, i - 1)                # boost diagonal k = OFF+1
A_base = TriGrid(ga1, gb1, np.full((N, N), 1e-9)).effective_matrix()
gcs2 = np.full((N, N), 1e-9)
for i in range(N):
    for j in range(N):
        if i - j == 1:
            gcs2[i, j] = 20.0            # strongly gate one off-diagonal
A_gated = TriGrid(ga1, gb1, gcs2).effective_matrix()
im = ax.imshow(A_gated, cmap='viridis', vmin=0, vmax=0.55)
ax.set_title('One $c$ line suppresses one whole diagonal\nof the $a\\to b$ matrix')
ax.set_xlabel('input $a_i$'); ax.set_ylabel('output $b_j$')
plt.colorbar(im, ax=ax, fraction=0.046)

ax = axes[2]
w = 0.35
ax.bar(np.arange(N) - w/2, Ib_grounded, w, label='c grounded (isolated)')
ax.bar(np.arange(N) + w/2, Ib_floating, w, label='c floating (diagonal pooling)')
ax.set_xlabel('output line $b_j$'); ax.set_ylabel('current')
ax.set_title('Floating $c$ lines spread a one-hot input\nalong diagonals')
ax.legend(); ax.grid(alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('trigrid_results.png', dpi=130)
print("saved trigrid_results.png")
