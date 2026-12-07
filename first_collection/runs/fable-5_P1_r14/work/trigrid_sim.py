"""
Tri-grid ("triangular crossbar") analog computing analysis.

Geometry (matching the hand drawing):
  - Three wire families: a-lines (inputs Va_i), c-lines (inputs Vc_j),
    b-lines (outputs, held at virtual ground by TIAs).
  - Junction (i,j) is where a-line i crosses c-line j.
  - KEY GEOMETRIC FACT: in a triangular grid the horizontal b-line that
    passes through junction (i,j) is the one with index d = i + j.
    So b-line d touches exactly the anti-diagonal {(i,j): i+j=d} of the
    junction array.  N a-lines x N c-lines -> 2N-1 b-lines.
  - Each junction is a 3-terminal star: conductances ga, gb, gc from the
    three wires to a common center node.

We verify with full modified-nodal-analysis (including wire resistance)
that the output currents obey:

   I_b[d] = sum_{i+j=d} [ Aij * Va_i + Cij * Vc_j ]
   Aij = gb*ga/(ga+gb+gc),   Cij = gb*gc/(ga+gb+gc)

i.e. the tri-grid computes a FUSED two-operand linear map
   I_b = A @ Va + C @ Vc        (one shot, one array)
with the structural constraint that the (d,i) entry of A and the (d,j)
entry of C live at the same physical junction, with j = d - i.
"""

import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# Generic linear circuit solver (resistors + fixed-voltage nodes)
# ----------------------------------------------------------------------
class Circuit:
    def __init__(self):
        self.g = {}          # (n1,n2) -> conductance (summed)
        self.nodes = {}      # name -> index
        self.fixed = {}      # name -> voltage

    def node(self, name):
        if name not in self.nodes:
            self.nodes[name] = len(self.nodes)
        return name

    def R(self, n1, n2, g):
        self.node(n1); self.node(n2)
        key = (n1, n2) if n1 < n2 else (n2, n1)
        self.g[key] = self.g.get(key, 0.0) + g

    def V(self, n, v):
        self.node(n)
        self.fixed[n] = v

    def solve(self):
        names = list(self.nodes)
        idx = {n: k for k, n in enumerate(names)}
        unknown = [n for n in names if n not in self.fixed]
        uidx = {n: k for k, n in enumerate(unknown)}
        nU = len(unknown)
        G = lil_matrix((nU, nU))
        rhs = np.zeros(nU)
        for (n1, n2), g in self.g.items():
            for a, b in ((n1, n2), (n2, n1)):
                if a in uidx:
                    ia = uidx[a]
                    G[ia, ia] += g
                    if b in uidx:
                        G[ia, uidx[b]] -= g
                    else:
                        rhs[ia] += g * self.fixed[b]
        Vsol = spsolve(G.tocsr(), rhs)
        self.Vmap = {n: (self.fixed[n] if n in self.fixed else Vsol[uidx[n]])
                     for n in names}
        return self.Vmap

    def current_into(self, node):
        """Current flowing from the network INTO a fixed node (TIA reading)."""
        I = 0.0
        for (n1, n2), g in self.g.items():
            if n1 == node:
                I += g * (self.Vmap[n2] - self.Vmap[n1])
            elif n2 == node:
                I += g * (self.Vmap[n1] - self.Vmap[n2])
        return I


# ----------------------------------------------------------------------
# Build the tri-grid
# ----------------------------------------------------------------------
def build_trigrid(N, ga, gb, gc, Va, Vc, Rwire=1e-9):
    """N a-lines, N c-lines, 2N-1 b-lines. Junction (i,j) on b-line i+j.
    Each wire is modeled as a chain of segments with resistance Rwire
    between consecutive junctions (so we test real-wire effects too)."""
    ckt = Circuit()
    gw = 1.0 / Rwire

    # wire chains: terminal -> junction taps in order
    # a-line i passes junctions (i,0),(i,1),...   tap name A_i_j
    # c-line j passes junctions (0,j),(1,j),...   tap name C_i_j
    # b-line d passes its anti-diagonal ordered by i:  tap name B_i_j
    for i in range(N):
        ckt.V(f"srcA{i}", Va[i])
        prev = f"srcA{i}"
        for j in range(N):
            tap = f"A_{i}_{j}"
            ckt.R(prev, tap, gw)
            prev = tap
    for j in range(N):
        ckt.V(f"srcC{j}", Vc[j])
        prev = f"srcC{j}"
        for i in range(N):
            tap = f"C_{i}_{j}"
            ckt.R(prev, tap, gw)
            prev = tap
    for d in range(2 * N - 1):
        ckt.V(f"tiaB{d}", 0.0)                 # virtual ground
        prev = f"tiaB{d}"
        for i in range(max(0, d - N + 1), min(N, d + 1)):
            j = d - i
            tap = f"B_{i}_{j}"
            ckt.R(prev, tap, gw)
            prev = tap

    # 3-terminal star junctions
    for i in range(N):
        for j in range(N):
            n = f"star_{i}_{j}"
            ckt.R(f"A_{i}_{j}", n, ga[i, j])
            ckt.R(f"B_{i}_{j}", n, gb[i, j])
            ckt.R(f"C_{i}_{j}", n, gc[i, j])

    ckt.solve()
    Ib = np.array([ckt.current_into(f"tiaB{d}") for d in range(2 * N - 1)])
    return Ib


def ideal_maps(N, ga, gb, gc):
    """Predicted effective matrices A (2N-1 x N) acting on Va and C on Vc."""
    S = ga + gb + gc
    A = np.zeros((2 * N - 1, N))
    C = np.zeros((2 * N - 1, N))
    for i in range(N):
        for j in range(N):
            d = i + j
            A[d, i] += gb[i, j] * ga[i, j] / S[i, j]
            C[d, j] += gb[i, j] * gc[i, j] / S[i, j]
    return A, C


# ======================================================================
# EXPERIMENT 1: verify the fused linear map  I_b = A@Va + C@Vc
# ======================================================================
N = 5
Rdev = 1.0 / 1e-3                     # device scale ~1 kOhm (g ~ 1 mS)
ga = rng.uniform(0.2e-3, 1e-3, (N, N))
gb = rng.uniform(0.2e-3, 1e-3, (N, N))
gc = rng.uniform(0.2e-3, 1e-3, (N, N))
Va = rng.uniform(-0.3, 0.3, N)
Vc = rng.uniform(-0.3, 0.3, N)

Ib = build_trigrid(N, ga, gb, gc, Va, Vc, Rwire=1e-9)
A, C = ideal_maps(N, ga, gb, gc)
Ib_pred = A @ Va + C @ Vc
err1 = np.max(np.abs(Ib - Ib_pred)) / np.max(np.abs(Ib))
print("EXP 1: fused two-operand MVM on tri-grid (ideal wires)")
print("  I_b (circuit) :", np.array2string(Ib * 1e3, precision=4), "mA")
print("  I_b (formula) :", np.array2string(Ib_pred * 1e3, precision=4), "mA")
print(f"  max relative error: {err1:.2e}")
print()

# superposition check: drive only Va, then only Vc
Ib_a = build_trigrid(N, ga, gb, gc, Va, np.zeros(N), Rwire=1e-9)
Ib_c = build_trigrid(N, ga, gb, gc, np.zeros(N), Vc, Rwire=1e-9)
print(f"  superposition check |Ib - (Ib_a + Ib_c)| = {np.max(np.abs(Ib - Ib_a - Ib_c)):.2e}  (linearity)")
print()

# ======================================================================
# EXPERIMENT 2: program arbitrary (positive) target pair  W_x, W_h
#   -> one-shot recurrent update  y = W_x x + W_h h
#   closed form: for targets p=A-entry, q=C-entry at a junction:
#   ga=2p, gc=2q, gb=2(p+q)  gives exactly (p,q).
# ======================================================================
Wx_t = rng.uniform(0.05e-3, 0.4e-3, (2 * N - 1, N))   # desired, in Siemens
Wh_t = rng.uniform(0.05e-3, 0.4e-3, (2 * N - 1, N))
ga2 = np.zeros((N, N)); gb2 = np.zeros((N, N)); gc2 = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        d = i + j
        p, q = Wx_t[d, i], Wh_t[d, j]      # the two entries sharing junction (i,j)
        ga2[i, j], gc2[i, j], gb2[i, j] = 2 * p, 2 * q, 2 * (p + q)

x = rng.uniform(-0.3, 0.3, N)
h = rng.uniform(-0.3, 0.3, N)
Ib2 = build_trigrid(N, ga2, gb2, gc2, x, h, Rwire=1e-9)
target = (np.zeros(2 * N - 1))
for i in range(N):
    for j in range(N):
        target[i + j] += Wx_t[i + j, i] * x[i] * 0  # placeholder
# proper target: only entries that physically exist (j = d - i in range)
A2, C2 = ideal_maps(N, ga2, gb2, gc2)
target = A2 @ x + C2 @ h
# verify programming hit the requested values where junctions exist
prog_err = []
for i in range(N):
    for j in range(N):
        d = i + j
        prog_err.append(abs(A2[d, i] - Wx_t[d, i]) + abs(C2[d, j] - Wh_t[d, j]))
print("EXP 2: programming closed form ga=2p, gc=2q, gb=2(p+q)")
print(f"  max programming error on realizable entries: {max(prog_err):.2e} S")
print(f"  circuit vs target fused output: {np.max(np.abs(Ib2 - target)) / np.max(np.abs(target)):.2e} rel. err")
print()

# ======================================================================
# EXPERIMENT 3: wire resistance sensitivity (real-world degradation)
# ======================================================================
print("EXP 3: effect of wire resistance (device R ~ 1-5 kOhm)")
rws = [0.01, 0.1, 1.0, 10.0, 50.0]
errs = []
for rw in rws:
    Ib_rw = build_trigrid(N, ga, gb, gc, Va, Vc, Rwire=rw)
    e = np.linalg.norm(Ib_rw - Ib_pred) / np.linalg.norm(Ib_pred)
    errs.append(e)
    print(f"  R_wire/segment = {rw:6.2f} Ohm  ->  output rel. error = {e:.3e}")
print()

# ======================================================================
# EXPERIMENT 4: bilinear mode (3-terminal gated devices at junctions)
#   If the junction is a memtransistor: I ~ k * Vc_j * Va_i  (gate x drain)
#   then  I_b[d] = k * sum_{i+j=d} Va_i Vc_j  ==  convolution!
#   -> polynomial multiplication / correlation of two LIVE signals.
# ======================================================================
k = 1e-3  # transconductance scale
aa = np.array([1.0, -2.0, 0.5, 3.0, -1.0])     # polynomial A coefficients
cc = np.array([2.0, 1.0, -1.0, 0.5, 1.5])      # polynomial C coefficients
Ib4 = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ib4[i + j] += k * aa[i] * cc[j]        # behavioral gated-device model
conv_ref = np.convolve(aa, cc)
print("EXP 4: bilinear (memtransistor) mode = one-shot convolution")
print("  I_b/k      :", np.array2string(Ib4 / k, precision=4))
print("  np.convolve:", np.array2string(conv_ref, precision=4))
print(f"  max error: {np.max(np.abs(Ib4 / k - conv_ref)):.2e}")
print()

# ======================================================================
# EXPERIMENT 5: one c-line addresses one full diagonal of the a->b matrix
#   (diagonal-parallel programming / modulation)
# ======================================================================
print("EXP 5: structural fact — junctions on c-line j hold A-entries A[i+j, i] for all i")
print("       i.e. c-line j = the j-th diagonal of the (Hankel-arranged) a->b matrix.")
A_mask = np.zeros((2 * N - 1, N), dtype=int)
jsel = 2
for i in range(N):
    A_mask[i + jsel, i] = 1
print(f"  entries of A touched by c-line j={jsel} (rows=b-lines, cols=a-lines):")
print(A_mask)

# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(15, 9))

# --- panel 1: geometry ---
ax = fig.add_subplot(2, 2, 1)
for i in range(N):   # a-lines: direction (1,1)
    pts = np.array([[(j - i) , (i + j)] for j in range(-1, N)])
    ax.plot(pts[:, 0], pts[:, 1], color="crimson", lw=1.5, alpha=0.8)
    ax.annotate(f"a{i}", pts[0], color="crimson", fontsize=9, ha="right")
for j in range(N):   # c-lines: direction (-1,1)
    pts = np.array([[(j - i), (i + j)] for i in range(-1, N)])
    ax.plot(pts[:, 0], pts[:, 1], color="seagreen", lw=1.5, alpha=0.8)
    ax.annotate(f"c{j}", pts[0], color="seagreen", fontsize=9, ha="left")
for d in range(2 * N - 1):  # b-lines horizontal
    ii = [i for i in range(N) if 0 <= d - i < N]
    xs = [(d - i) - i for i in ii]
    ax.plot([min(xs) - 1.2, max(xs) + 1.2], [d, d], color="goldenrod",
            lw=2.5 if d == 4 else 1.2, alpha=0.9)
    ax.annotate(f"b{d}", (max(xs) + 1.3, d), color="goldenrod", fontsize=9)
for i in range(N):
    for j in range(N):
        ax.plot(j - i, i + j, "ko", ms=5)
ax.set_title("Tri-grid: junction (i,j) sits on b-line d = i+j\n(b-line = anti-diagonal of the junction array)")
ax.set_aspect("equal"); ax.axis("off")

# --- panel 2: fused MVM accuracy ---
ax = fig.add_subplot(2, 2, 2)
w = 0.35
ax.bar(np.arange(2 * N - 1) - w / 2, Ib_pred * 1e3, w, label="formula  A·Va + C·Vc")
ax.bar(np.arange(2 * N - 1) + w / 2, Ib * 1e3, w, label="full circuit solve")
ax.set_xlabel("b-line index d"); ax.set_ylabel("I_b (mA)")
ax.set_title(f"Fused two-operand MVM in one shot (rel. err {err1:.1e})")
ax.legend(); ax.grid(alpha=0.3)

# --- panel 3: wire resistance ---
ax = fig.add_subplot(2, 2, 3)
ax.loglog(rws, errs, "o-")
ax.set_xlabel("wire resistance per segment (Ω), devices ≈ 1–5 kΩ")
ax.set_ylabel("output relative error")
ax.set_title("IR-drop sensitivity of the tri-grid")
ax.grid(True, which="both", alpha=0.3)

# --- panel 4: bilinear convolution mode ---
ax = fig.add_subplot(2, 2, 4)
ax.bar(np.arange(2 * N - 1) - w / 2, conv_ref, w, label="np.convolve(a, c)")
ax.bar(np.arange(2 * N - 1) + w / 2, Ib4 / k, w, label="tri-grid, gated junctions")
ax.set_xlabel("b-line index d"); ax.set_ylabel("coefficient")
ax.set_title("Bilinear mode: I_b[d] = k·Σ_{i+j=d} Va_i·Vc_j\n= polynomial product / convolution of two live signals")
ax.legend(); ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=130)
print("\nSaved figure: trigrid_results.png")
