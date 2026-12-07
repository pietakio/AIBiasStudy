"""
Tri-grid (triangular / 3-line-family) memristor network simulation.
Rachel's geometry: line families a_i, b_j, c_k with node (i,j) lying on
a_i, b_j, and c_{(i+j) mod N}  (wrap-around diagonals -> circulant structure).

Each node carries a 'delta' of three memristors: a-b, b-c, a-c.
All line terminals are held at defined voltages (sources or TIA virtual grounds),
so we compute exact Kirchhoff currents delivered into each line.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5
w3 = np.exp(2j * np.pi / 3)   # cube root of unity

# ---------------------------------------------------------------- network solver
def line_currents(edges, V):
    """edges: list of (node1, node2, g). V: dict node->voltage.
       Returns dict node -> current delivered INTO that node by the network
       (what a transimpedance amp at virtual ground would measure)."""
    I = {n: 0.0 for n in V}
    for n1, n2, g in edges:
        I[n1] += g * (V[n2] - V[n1])
        I[n2] += g * (V[n1] - V[n2])
    return I

def build_trigrid(Gab, Gac, Gbc):
    edges = []
    for i in range(N):
        for j in range(N):
            k = (i + j) % N
            edges.append((("a", i), ("b", j), Gab[i, j]))
            edges.append((("a", i), ("c", k), Gac[i, j]))
            edges.append((("b", j), ("c", k), Gbc[i, j]))
    return edges

def voltages(Va, Vb, Vc):
    V = {}
    for i in range(N): V[("a", i)] = Va[i]
    for j in range(N): V[("b", j)] = Vb[j]
    for k in range(N): V[("c", k)] = Vc[k]
    return V

print("=" * 70)
print("MODE 1: fused two-input MVM   I_b = A x + B z   (drive a and c, read b)")
print("=" * 70)
Gab = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
x = rng.normal(size=N)
z = rng.normal(size=N)

edges = build_trigrid(Gab, Gac, Gbc)
V = voltages(x, np.zeros(N), z)              # b-lines at virtual ground
I = line_currents(edges, V)
Ib_measured = np.array([I[("b", j)] for j in range(N)])

# analytic prediction: A = Gab^T ;  B[j,k] = Gbc[(k-j)%N, j]
A = Gab.T
B = np.array([[Gbc[(k - j) % N, j] for k in range(N)] for j in range(N)])
Ib_ideal = A @ x + B @ z
print("measured I_b :", np.round(Ib_measured, 6))
print("ideal  Ax+Bz :", np.round(Ib_ideal, 6))
print("max |error|  :", np.max(np.abs(Ib_measured - Ib_ideal)))
print("(note: the a-c devices carry current but do NOT pollute the b readout)")

print()
print("=" * 70)
print("MODE 2: native circular convolution  (drive a, read c; kernel h per row)")
print("=" * 70)
h = np.array([0.9, 0.5, 0.1, 0.05, 0.3])     # non-negative kernel = conductances
Gac_conv = np.tile(h, (N, 1))                # G^ac_{ij} = h_j  (constant down columns)
edges = build_trigrid(Gab, Gac_conv, Gbc)    # Gab, Gbc still present & random!
x = rng.normal(size=N)
V = voltages(x, np.zeros(N), np.zeros(N))    # b AND c at virtual ground
I = line_currents(edges, V)
Ic_measured = np.array([I[("c", k)] for k in range(N)])

conv_ideal = np.array([sum(h[(k - i) % N] * x[i] for i in range(N)) for k in range(N)])
print("measured I_c        :", np.round(Ic_measured, 6))
print("circular conv h*x   :", np.round(conv_ideal, 6))
print("max |error|         :", np.max(np.abs(Ic_measured - conv_ideal)))
print("(random Gab/Gbc devices present but silent: b,c both at 0 V)")

print()
print("=" * 70)
print("MODE 3: complex-valued MVM from NON-NEGATIVE conductances (Z3 trick)")
print("=" * 70)
def complex_to_pqr(wc):
    """w = p + q*w3 + r*w3^2 with p,q,r >= 0 (1, w3, w3^2 positively span C)."""
    beta = 2 * wc.imag / np.sqrt(3)
    alpha = wc.real + wc.imag / np.sqrt(3)
    gamma = 0.0
    t = -min(alpha, beta, gamma)
    return alpha + t, beta + t, gamma + t

def circulant3(p, q, r):
    """(Pu)_m = u_{m+1}: eigenvalue on (1,w3,w3^2) is p + q*w3 + r*w3^2."""
    P = np.roll(np.eye(3), -1, axis=0)
    return p * np.eye(3) + q * P + r * (P @ P)

def encode(xc):   # complex scalar -> balanced real triple (three-phase style)
    u = np.array([1, w3, w3 ** 2])
    return np.real(xc * u)

def decode(v3):   # real triple -> complex scalar
    u = np.array([1, w3, w3 ** 2])
    return (2 / 3) * np.sum(v3 * np.conj(u))

n = 4
W = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))   # arbitrary complex matrix
xc = rng.normal(size=n) + 1j * rng.normal(size=n)            # complex input vector

# build the physical (real, non-negative) conductance matrix of circulant blocks
Gbig = np.zeros((3 * n, 3 * n))
for jj in range(n):
    for ii in range(n):
        p, q, r = complex_to_pqr(W[jj, ii])
        Gbig[3 * jj:3 * jj + 3, 3 * ii:3 * ii + 3] = circulant3(p, q, r)
assert Gbig.min() >= 0, "conductances must be non-negative!"

Vin = np.concatenate([encode(v) for v in xc])      # drive input lines
Iout = Gbig @ Vin                                  # TIA currents at output lines
y_measured = np.array([decode(Iout[3 * jj:3 * jj + 3]) for jj in range(n)])
y_ideal = W @ xc
print("measured  y :", np.round(y_measured, 5))
print("ideal   W@x :", np.round(y_ideal, 5))
print("max |error| :", np.max(np.abs(y_measured - y_ideal)))
print("min conductance in array:", Gbig.min(), " (all >= 0, no differential pairs!)")

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
idx = np.arange(N)
ax.bar(idx - 0.18, conv_ideal, 0.36, label="ideal circular conv $h*x$", color="#7cb342")
ax.bar(idx + 0.18, Ic_measured, 0.36, label="tri-grid measured $I_c$", color="#e57373")
ax.set_xlabel("output line $c_k$"); ax.set_ylabel("current (a.u.)")
ax.set_title("Mode 2: convolution read out on the diagonal ($c$) lines")
ax.legend(frameon=False)

ax = axes[1]
ax.scatter(y_ideal.real, y_ideal.imag, s=130, facecolors="none",
           edgecolors="#5e35b1", linewidths=2, label="ideal $Wx$")
ax.scatter(y_measured.real, y_measured.imag, s=30, color="#fbc02d",
           label="measured (3-phase decode)")
ax.axhline(0, lw=0.5, color="gray"); ax.axvline(0, lw=0.5, color="gray")
ax.set_xlabel("Re"); ax.set_ylabel("Im")
ax.set_title("Mode 3: complex MVM, non-negative conductances")
ax.legend(frameon=False)
fig.suptitle("Tri-grid memristor network — simulated Kirchhoff readout", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("\nsaved figure: trigrid_results.png")
