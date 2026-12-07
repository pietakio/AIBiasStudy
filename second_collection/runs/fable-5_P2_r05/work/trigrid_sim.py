"""
Tri-grid ("triangular crossbar") analysis.

Geometry: three families of parallel lines at 60 degrees:
    A-lines indexed i, B-lines indexed j, C-lines indexed k.
A triple (a_i, b_j, c_k) is concurrent at a lattice node iff  i + j + k = S.
With i,j,k in [0, N-1] and S = floor(3(N-1)/2), the node set is a hexagon.

Electrical model options at each node:
  DELTA: three two-terminal devices  G_ab (a_i<->b_j), G_bc (b_j<->c_k), G_ca (c_k<->a_i)
  STAR : three devices g_a, g_b, g_c from each line to a private center node.

Experiments:
  1) Ideal delta trigrid: drive A and C, read B at virtual ground.
     Claim: I_b = W_AB @ Va + W_CB @ Vc, with W_AB, W_CB *banded* (anti-diagonal
     support mask i+j in [S-(N-1), S]). Verified against a full nodal solver
     that includes finite wire resistance (Rw -> 0 limit).
  2) IR-drop study: error vs wire segment resistance.
  3) Convolution mode: program G_ab(i,j,k) = h[k] (constant along each C-line)
     => I_b[j] = (h * Va)[S - j]  exactly (central taps of the full convolution).
  4) Star configuration: show the third-port device g_c multiplicatively gates
     the effective A->B weight (three-way coupling, not available in a crossbar).
"""

import numpy as np

rng = np.random.default_rng(7)

N = 5
S = (3 * (N - 1)) // 2  # = 6
nodes = [(i, j, k) for i in range(N) for j in range(N) for k in range(N)
         if i + j + k == S]
print(f"N = {N} lines per family, constraint i+j+k = {S}")
print(f"node count (hexagonal region): {len(nodes)}  (crossbar would have {N*N})")

# ---------------------------------------------------------------- experiment 1
# Ideal delta trigrid, formula level
Gab = {n: rng.uniform(0.05, 1.0) for n in nodes}   # mS, say
Gbc = {n: rng.uniform(0.05, 1.0) for n in nodes}
Gca = {n: rng.uniform(0.05, 1.0) for n in nodes}
Va = rng.normal(size=N)
Vc = rng.normal(size=N)

W_AB = np.zeros((N, N))   # output j, input i
W_CB = np.zeros((N, N))   # output j, input k
for (i, j, k) in nodes:
    W_AB[j, i] = Gab[(i, j, k)]
    W_CB[j, k] = Gbc[(i, j, k)]

Ib_pred = W_AB @ Va + W_CB @ Vc

print("\n[1] support mask of W_AB (1 = programmable device exists):")
print((W_AB > 0).astype(int))

# Full nodal solver with wire resistance.
# Vertices: one terminal per (line, node) incidence, plus each line has a
# driven end. Lines are chains of wire segments with conductance gw.
def solve_trigrid_delta(gw, Va, Vc, Gab, Gbc, Gca):
    # order nodes along each line by position; positions: P = i*u + k*v
    u = np.array([1.0, 0.0]); v = np.array([0.5, np.sqrt(3) / 2])
    pos = {n: n[0] * u + n[2] * v for n in nodes}
    terms = {}   # (family, line_index, node) -> unknown index
    idx = 0
    for n in nodes:
        for fam in "abc":
            terms[(fam, n)] = idx; idx += 1
    nv = idx
    G = np.zeros((nv, nv)); rhs = np.zeros(nv)

    def stamp(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g

    def stamp_src(p, g, V):   # conductance g to an ideal source at V
        G[p, p] += g; rhs[p] += g * V

    # devices (delta) at each node
    for n in nodes:
        stamp(terms[("a", n)], terms[("b", n)], Gab[n])
        stamp(terms[("b", n)], terms[("c", n)], Gbc[n])
        stamp(terms[("c", n)], terms[("a", n)], Gca[n])

    # wire chains per line; driven end attaches to first node in sort order
    lines = {("a", i): sorted([n for n in nodes if n[0] == i], key=lambda n: pos[n][1])
             for i in range(N)}
    lines.update({("b", j): sorted([n for n in nodes if n[1] == j], key=lambda n: pos[n][0])
                  for j in range(N)})
    lines.update({("c", k): sorted([n for n in nodes if n[2] == k], key=lambda n: pos[n][0])
                  for k in range(N)})
    b_end = {}
    for (fam, li), chain in lines.items():
        for p, q in zip(chain, chain[1:]):
            stamp(terms[(fam, p)], terms[(fam, q)], gw)
        head = terms[(fam, chain[0])]
        if fam == "a":
            stamp_src(head, gw, Va[li])
        elif fam == "c":
            stamp_src(head, gw, Vc[li])
        else:
            stamp_src(head, gw, 0.0)          # TIA virtual ground
            b_end[li] = (head, chain[0])
    Vsol = np.linalg.solve(G, rhs)
    Ib = np.array([gw * (Vsol[b_end[j][0]] - 0.0) * -1.0 for j in range(N)])
    # current INTO the TIA = gw*(V_head - 0) flowing from head to source node
    Ib = np.array([gw * Vsol[b_end[j][0]] for j in range(N)])
    return Ib

Ib_circuit = solve_trigrid_delta(1e6, Va, Vc, Gab, Gbc, Gca)  # ~ideal wires
err = np.max(np.abs(Ib_circuit - Ib_pred)) / np.max(np.abs(Ib_pred))
print(f"\n[1] ideal-wire nodal solve vs  I_b = W_AB Va + W_CB Vc :"
      f"  max rel err = {err:.2e}")

# ---------------------------------------------------------------- experiment 2
print("\n[2] IR drop: relative readout error vs wire segment conductance gw")
for gw in [1e6, 1e4, 1e3, 1e2, 3e1]:
    Ibw = solve_trigrid_delta(gw, Va, Vc, Gab, Gbc, Gca)
    e = np.max(np.abs(Ibw - Ib_pred)) / np.max(np.abs(Ib_pred))
    print(f"    gw/G_dev ~ {gw:>9.0f} : max rel err = {e:8.2e}")

# ---------------------------------------------------------------- experiment 3
h = np.array([0.5, -1.0, 2.0, 1.0, -0.5])        # kernel, one tap per C-line
Gab_h = {(i, j, k): h[k] for (i, j, k) in nodes}  # constant along each C-line
Gz = {n: 0.0 for n in nodes}
x = rng.normal(size=N)
Ib_conv = np.zeros(N)
for (i, j, k) in nodes:
    Ib_conv[j] += Gab_h[(i, j, k)] * x[i]
full = np.convolve(h, x)                          # length 2N-1
central = full[S - (N - 1): S + 1][::-1]          # taps m = S-j, j = 0..N-1
print("\n[3] convolution mode (G_ab = h[k], read B):")
print("    I_b           :", np.round(Ib_conv, 6))
print("    conv(h,x) taps:", np.round(central, 6))
print("    match:", np.allclose(Ib_conv, central))

# ---------------------------------------------------------------- experiment 4
print("\n[4] star node: effective A->B weight  w = g_a g_b / (g_a+g_b+g_c)")
ga, gb = 1.0, 1.0
for gc in [0.0, 0.5, 1.0, 2.0, 5.0]:
    w = ga * gb / (ga + gb + gc)
    print(f"    g_c = {gc:3.1f}  ->  w_AB = {w:.3f}"
          f"   ({100*w/(ga*gb/(ga+gb)):5.1f}% of g_c=0 value)")
print("    -> the C-port device multiplicatively gates the A->B channel.")
