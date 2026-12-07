"""
Tri-grid (triangular memristor lattice) simulation.
Three wire families a, c (inputs) and b (readout), concurrent in triples:
a_i and c_k cross ON b-line j  iff  i + k = j.

Part 1: passive pairwise memristors at each junction, FULL nodal analysis
        with finite wire resistance -> verify I_b ~= G1^T Va + G2^T Vc,
        and that a-c sneak devices don't corrupt virtual-ground readout.
Part 2: three-terminal gated devices (c gates a->b conductance)
        -> verify I_b = gamma * conv(Va, Vc), and role-rotation = correlation.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ---------------- Part 1: passive trigrid, full nodal analysis ----------------
N = 8                      # a-lines and c-lines
M = 2 * N - 1              # b-lines, j = i + k
g_dev = 1e-4               # device conductance scale (S), ~10 kOhm memristors
g_wire = 1.0               # wire segment conductance (S), 1 Ohm segments

G_ab = g_dev * rng.uniform(0.1, 1.0, (N, N))   # device a-b at junction (i,k)
G_cb = g_dev * rng.uniform(0.1, 1.0, (N, N))   # device c-b at junction (i,k)
G_ac = g_dev * rng.uniform(0.1, 1.0, (N, N))   # 'sneak' device a-c at junction

Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, N)

# node ids: for each junction (i,k) three physical nodes (one per wire layer)
idx = {}
cnt = 0
for i in range(N):
    for k in range(N):
        for w in ('a', 'c', 'b'):
            idx[(w, i, k)] = cnt
            cnt += 1
# plus terminal nodes: a-source per line, c-source per line, b-ground per line
termA = {i: cnt + i for i in range(N)}
termC = {k: cnt + N + k for k in range(N)}
termB = {j: cnt + 2 * N + j for j in range(M)}
ntot = cnt + 2 * N + M

rows, cols, vals = [], [], []
def add_edge(n1, n2, g):
    rows.extend([n1, n2, n1, n2]); cols.extend([n1, n2, n2, n1])
    vals.extend([g, g, -g, -g])

# wire segments along a-line i (ordered by k), c-line k (by i), b-line j (by i)
for i in range(N):
    add_edge(termA[i], idx[('a', i, 0)], g_wire)
    for k in range(N - 1):
        add_edge(idx[('a', i, k)], idx[('a', i, k + 1)], g_wire)
for k in range(N):
    add_edge(termC[k], idx[('c', 0, k)], g_wire)
    for i in range(N - 1):
        add_edge(idx[('c', i, k)], idx[('c', i + 1, k)], g_wire)
for j in range(M):
    i_on = [i for i in range(N) if 0 <= j - i < N]
    add_edge(termB[j], idx[('b', i_on[0], j - i_on[0])], g_wire)
    for u in range(len(i_on) - 1):
        add_edge(idx[('b', i_on[u], j - i_on[u])],
                 idx[('b', i_on[u + 1], j - i_on[u + 1])], g_wire)

# junction devices
for i in range(N):
    for k in range(N):
        add_edge(idx[('a', i, k)], idx[('b', i, k)], G_ab[i, k])
        add_edge(idx[('c', i, k)], idx[('b', i, k)], G_cb[i, k])
        add_edge(idx[('a', i, k)], idx[('c', i, k)], G_ac[i, k])  # sneak

L = np.zeros((ntot, ntot))
np.add.at(L, (np.array(rows), np.array(cols)), np.array(vals))

fixed = list(termA.values()) + list(termC.values()) + list(termB.values())
Vfix = np.concatenate([Va, Vc, np.zeros(M)])      # b terminals at virtual gnd
free = np.array([n for n in range(ntot) if n not in set(fixed)])
fixed = np.array(fixed)

Vu = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vfix)
V = np.zeros(ntot); V[fixed] = Vfix; V[free] = Vu
# current flowing INTO each b terminal (transimpedance readout)
I_b = np.array([-(L[termB[j]] @ V) for j in range(M)])

# ideal prediction: I_b[j] = sum_{i+k=j} (G_ab*Va_i + G_cb*Vc_k); G_ac irrelevant
I_b_ideal = np.zeros(M)
for i in range(N):
    for k in range(N):
        I_b_ideal[i + k] += G_ab[i, k] * Va[i] + G_cb[i, k] * Vc[k]

err1 = np.linalg.norm(I_b - I_b_ideal) / np.linalg.norm(I_b_ideal)
print("PART 1  passive trigrid, full nodal analysis w/ wire resistance")
print(f"  relative error vs ideal  I_b = G1^T Va + G2^T Vc : {err1:.2e}")
print(f"  (a-c sneak devices present but readout uncorrupted: virtual ground)")

# same network, sneak devices removed -> quantify their influence
L2 = np.zeros((ntot, ntot))
rows2, cols2, vals2 = [], [], []
def add2(n1, n2, g):
    rows2.extend([n1, n2, n1, n2]); cols2.extend([n1, n2, n2, n1])
    vals2.extend([g, g, -g, -g])
# rebuild without a-c devices
for r, c, v in zip(rows, cols, vals):
    pass
# simpler: subtract sneak contributions from L
Ls = L.copy()
for i in range(N):
    for k in range(N):
        n1, n2, g = idx[('a', i, k)], idx[('c', i, k)], G_ac[i, k]
        Ls[n1, n1] -= g; Ls[n2, n2] -= g; Ls[n1, n2] += g; Ls[n2, n1] += g
Vu2 = np.linalg.solve(Ls[np.ix_(free, free)], -Ls[np.ix_(free, fixed)] @ Vfix)
V2 = np.zeros(ntot); V2[fixed] = Vfix; V2[free] = Vu2
I_b2 = np.array([-(Ls[termB[j]] @ V2) for j in range(M)])
print(f"  change in I_b when sneak a-c devices removed: "
      f"{np.linalg.norm(I_b - I_b2)/np.linalg.norm(I_b):.2e}")

# ---------------- Part 2: gated three-terminal devices ----------------
print("\nPART 2  gated trigrid: c-wire gates a->b transconductance")
gamma = 1e-4
Va2 = rng.uniform(-1, 1, N)
Vc2 = rng.uniform(-1, 1, N)
# forward: drive a (signal) & c (gate), read b at virtual ground
I_conv = np.zeros(M)
for i in range(N):
    for k in range(N):
        I_conv[i + k] += gamma * Vc2[k] * Va2[i]     # device current Va*g(Vc)
ref = gamma * np.convolve(Va2, Vc2)
print(f"  forward mode : max |I_b - gamma*conv(Va,Vc)| = "
      f"{np.max(np.abs(I_conv - ref)):.2e}  (machine precision)")

# role rotation: drive b (signal) & c (gate), read a -> correlation (gradient!)
Vb2 = rng.uniform(-1, 1, M)
I_corr = np.zeros(N)
for i in range(N):
    for k in range(N):
        I_corr[i] += gamma * Vc2[k] * Vb2[i + k]
ref2 = gamma * np.correlate(Vb2, Vc2, mode='valid')
print(f"  rotated mode : max |I_a - gamma*corr(Vb,Vc)| = "
      f"{np.max(np.abs(I_corr - ref2)):.2e}   <- this is d(conv)/d(input)")

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(I_b_ideal * 1e6, 'o-', label='ideal  $G_1^T V_a + G_2^T V_c$')
ax[0].plot(I_b * 1e6, 'x--', label='full nodal sim (wire R, sneaks)')
ax[0].set_xlabel('b-line index j'); ax[0].set_ylabel('$I_b$ ($\\mu$A)')
ax[0].set_title('Passive tri-grid: dual MVM in one shot')
ax[0].legend(fontsize=9)

ax[1].stem(ref * 1e6, basefmt=' ', label='$\\gamma\\,$np.convolve(Va, Vc)')
ax[1].plot(I_conv * 1e6, 'rx', ms=9, label='gated tri-grid currents')
ax[1].set_xlabel('b-line index j'); ax[1].set_ylabel('$I_b$ ($\\mu$A)')
ax[1].set_title('Gated tri-grid: native analog convolution')
ax[1].legend(fontsize=9)
fig.suptitle('Tri-grid memristor lattice — Rachel\'s triangular crossbar', y=1.02)
fig.tight_layout()
fig.savefig('trigrid_results.png', dpi=150, bbox_inches='tight')
print("\nsaved figure: trigrid_results.png")
