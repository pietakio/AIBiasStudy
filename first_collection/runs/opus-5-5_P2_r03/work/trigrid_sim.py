"""
Tri-grid (three line families on a triangular lattice) analysis.

Indexing taken from the sketch: node (i, j) sits on a-line i, b-line j, and
c-line k = i - j + (N-1)  (c-lines run along the diagonals of the a-b matrix).
Sketch has N = 5 and a hexagonal truncation (only c = 0..4); here we use the
full parallelogram (2N-1 c-lines) unless stated otherwise.

Part A: passive, linear devices (star of 3 conductances per node) with finite
        wire resistance -> full nodal analysis. Check superposition/reciprocity.
Part B: gated (three-terminal) device: c-line drives the gate, a->b channel.
        Show the array computes cross-correlation of two *dynamic* vectors,
        and quantify triode-region nonlinearity error.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
NODES = [(i, j, i - j + N - 1) for i in range(N) for j in range(N)]
NC = 2 * N - 1

# ---------------------------------------------------------------- Part A
def passive_network(N, g_arms, r_wire):
    """Build Laplacian. Unknowns: line-segment nodes (one per line per crossing)
    + one internal star node per crossing. Terminals = one end of each line."""
    idx = {}
    def nid(key):
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]
    edges = []
    # wire segments: order crossings along each line
    lines = {}
    for (i, j, k) in NODES:
        lines.setdefault(("a", i), []).append((j, (i, j)))
        lines.setdefault(("b", j), []).append((i, (i, j)))
        lines.setdefault(("c", k), []).append((i, (i, j)))
    terminals = []
    for lk, pts in lines.items():
        pts.sort()
        prev = nid(("term",) + lk)
        terminals.append(lk)
        for _, nd in pts:
            cur = nid(("seg",) + lk + (nd,))
            edges.append((prev, cur, 1.0 / r_wire))
            prev = cur
    for n, (i, j, k) in enumerate(NODES):
        s = nid(("star", i, j))
        ga, gb, gc = g_arms[n]
        edges.append((s, nid(("seg", "a", i, (i, j))), ga))
        edges.append((s, nid(("seg", "b", j, (i, j))), gb))
        edges.append((s, nid(("seg", "c", k, (i, j))), gc))
    M = len(idx)
    L = np.zeros((M, M))
    for p, q, g in edges:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    T = [idx[("term",) + t] for t in terminals]
    I = [m for m in range(M) if m not in T]
    # Kron reduction -> terminal conductance matrix (all terminals voltage-driven)
    Y = L[np.ix_(T, T)] - L[np.ix_(T, I)] @ np.linalg.solve(L[np.ix_(I, I)], L[np.ix_(I, T)])
    return Y, terminals

g = rng.uniform(1e-6, 1e-4, size=(len(NODES), 3))   # 10 kOhm .. 1 MOhm arms
Y, terms = passive_network(N, g, r_wire=2.0)
print("Part A: passive tri-grid, terminals =", len(terms), "(N + N + 2N-1)")
print("  terminal conductance matrix symmetric (reciprocity):", np.allclose(Y, Y.T))
print("  row sums ~ 0 (KCL / Laplacian):", np.allclose(Y.sum(1), 0, atol=1e-15))
ev = np.linalg.eigvalsh(Y)
print("  eigenvalues >= 0 (passive):", ev.min() > -1e-15)
# Operating mode: drive a-lines with x and c-lines with z, hold b at virtual ground.
ta = [n for n, t in enumerate(terms) if t[0] == "a"]
tb = [n for n, t in enumerate(terms) if t[0] == "b"]
tc = [n for n, t in enumerate(terms) if t[0] == "c"]
x = rng.normal(size=N) * 0.1
z = rng.normal(size=NC) * 0.1
def out_b(x, z):
    V = np.zeros(len(terms)); V[ta] = x; V[tc] = z
    return -(Y @ V)[tb]          # current flowing into virtual-ground b terminals
lhs = out_b(x, z)
rhs = out_b(x, 0 * z) + out_b(0 * x, z)
print("  superposition: out(x,z) == out(x,0)+out(0,z):", np.allclose(lhs, rhs))
print("  -> I_b = A x + B z: two linear MVMs summed, no x*z product term.\n")

# ---------------------------------------------------------------- Part B
# Gated device: channel between a-line (drain, V = x_i) and b-line (source,
# virtual ground), gate on c-line k with V_g = V0 + z_k. Optional stored weight
# W_ij (e.g. charge-trap / FeFET threshold shift folded into a gain factor).
# Triode model: I = beta * [ (Vg - Vt) Vds - Vds^2 / 2 ]
beta, Vt, V0 = 1e-4, 0.4, 1.0

def gated_array(x, z, W, symmetric_bias=False):
    Ib = np.zeros(N)
    for (i, j, k) in NODES:
        vov = V0 + z[k] - Vt
        if symmetric_bias:
            # drive drain at +x/2 and source at -x/2 referenced to gate: cancels Vds^2 term
            vd, vs = x[i] / 2, -x[i] / 2
            I = beta * W[i, j] * ((vov - vs) * (vd - vs) - (vd - vs) ** 2 / 2)
        else:
            I = beta * W[i, j] * (vov * x[i] - x[i] ** 2 / 2)
        Ib[j] += I
    return Ib

W = np.ones((N, N))
x = rng.uniform(-1, 1, N)
z = rng.uniform(-0.5, 0.5, NC)

# Ideal target: I_b[j] = beta * sum_i x_i (V0 - Vt + z_{i-j+N-1})
#   = beta*(V0-Vt)*sum(x)  +  beta * sum_i x_i z_{i-j+N-1}   (offset + correlation)
def ideal_corr(x, z):
    return np.array([sum(x[i] * z[i - j + N - 1] for i in range(N)) for j in range(N)])

def recovered(x, z, amp, sym):
    xs = amp * x
    Ib = gated_array(xs, z, W, sym)
    Ib_ref = gated_array(xs, np.zeros(NC), W, sym)   # reference column / z=0 read
    return (Ib - Ib_ref) / (beta * amp)

print("Part B: gated tri-grid, output on b-lines")
print("  ideal correlation          :", np.round(ideal_corr(x, z), 4))
for amp in [0.05, 0.2]:
    for sym in [False, True]:
        r = recovered(x, z, amp, sym)
        err = np.max(np.abs(r - ideal_corr(x, z))) / np.max(np.abs(ideal_corr(x, z)))
        print(f"  |Vds|<= {amp:4.2f} V, symmetric bias={sym!s:5}: rel. max error {err:.2e}")
# Note the reference-subtracted output removes the Vds^2 term exactly in this
# idealised model, since that term does not depend on z. Show uncorrected error:
amp = 0.2
raw = gated_array(amp * x, z, W) / (beta * amp) - (V0 - Vt) * (amp * x).sum() / amp
err_raw = np.max(np.abs(raw - ideal_corr(x, z))) / np.max(np.abs(ideal_corr(x, z)))
print(f"  without reference subtraction (|Vds|<=0.2 V): rel. max error {err_raw:.2e}")

# Cross-check against numpy's correlation convention
npc = np.correlate(z, x, mode="valid")[::-1]
print("  matches np.correlate(z, x, 'valid')[::-1]:", np.allclose(npc, ideal_corr(x, z)))

# Hexagonal truncation as drawn: only c-lines whose k in central N exist
hex_nodes = [(i, j, k) for (i, j, k) in NODES if (N - 1) // 2 <= k < (N - 1) // 2 + N]
print(f"\n  Sketch geometry: hexagon keeps {len(hex_nodes)} of {N*N} a-b crossings"
      f" (|i-j| <= {(N-1)//2}); c-line lags limited to -{(N-1)//2}..+{(N-1)//2}.")

# ---------------------------------------------------------------- Figure
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for (i, j, k) in NODES:
    xp, yp = i - 0.5 * j, j * np.sqrt(3) / 2
    inhex = (i, j, k) in hex_nodes
    ax[0].plot(xp, yp, "o", color="k" if inhex else "0.7")
    ax[0].text(xp + 0.05, yp + 0.08, f"{i}{j}|{k}", fontsize=7)
ax[0].set_title("Node (i j | k), k = i - j + N - 1\n(black: hexagon as sketched)")
ax[0].set_aspect("equal"); ax[0].axis("off")
amps = np.linspace(0.01, 0.5, 30)
e1 = []
for a in amps:
    raw = gated_array(a * x, z, W) / (beta * a) - (V0 - Vt) * (a * x).sum() / a
    e1.append(np.max(np.abs(raw - ideal_corr(x, z))) / np.max(np.abs(ideal_corr(x, z))))
ax[1].semilogy(amps, e1, label="raw triode output (Vds^2 term)")
ax[1].set_xlabel("max |V_ds| (V)"); ax[1].set_ylabel("relative max error")
ax[1].set_title("Gated tri-grid vs ideal correlation"); ax[1].legend()
fig.tight_layout(); fig.savefig("trigrid_analysis.png", dpi=130)
print("\nSaved trigrid_analysis.png")
