"""
Tri-grid (tripartite) memristor array: full nodal analysis.

Three wire families a, b, c (N lines each). Devices at pairwise crossings:
blocks G_ab, G_bc, G_ac (N x N conductance matrices, memristive range).

We solve exact KCL for several operating modes and compare with the ideal
block-matrix algebra. Read lines are modeled as terminated by a TIA with
finite input resistance R_in (virtual ground = R_in -> 0).
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# Memristive conductances: 1 uS .. 100 uS (typical HfOx / TaOx range)
def rand_G():
    return rng.uniform(1e-6, 100e-6, size=(N, N))

G_ab, G_bc, G_ac = rand_G(), rand_G(), rand_G()

def solve_network(drive, Rin_read, V_drive):
    """
    Exact nodal analysis. 3N line nodes, order [a(0..N-1), b, c].
    drive: dict family -> voltage vector (ideal sources). Others are read
           lines tied to ground through Rin_read (TIA input resistance).
    Returns dict of currents flowing INTO each read family's TIAs,
    and the actual node voltages.
    """
    n = 3 * N
    idx = {'a': np.arange(0, N), 'b': np.arange(N, 2*N), 'c': np.arange(2*N, 3*N)}
    # Laplacian-style conductance matrix of the device network
    Y = np.zeros((n, n))
    blocks = {('a','b'): G_ab, ('b','c'): G_bc, ('a','c'): G_ac}
    for (f1, f2), G in blocks.items():
        for i in range(N):
            for j in range(N):
                g = G[i, j]
                p, q = idx[f1][i], idx[f2][j]
                Y[p, p] += g; Y[q, q] += g
                Y[p, q] -= g; Y[q, p] -= g
    # Read-line termination to ground
    g_in = 1.0 / Rin_read if Rin_read > 0 else None
    free = []          # unknown-voltage nodes
    V = np.zeros(n)
    for fam in 'abc':
        if fam in drive:
            V[idx[fam]] = drive[fam]
        else:
            free.extend(idx[fam])
    free = np.array(free)
    fixed = np.setdiff1d(np.arange(n), free)

    if g_in is None:   # ideal virtual ground: read nodes pinned at 0 V
        V[free] = 0.0
        I_nodes = Y @ V          # current leaving each node through devices
        I_tia = {f: -I_nodes[idx[f]] * 0 for f in 'abc'}  # placeholder
        # Current into TIA at read node = net device current arriving there
        for fam in 'abc':
            if fam not in drive:
                I_tia[fam] = -(Y @ V)[idx[fam]]
        return I_tia, V
    else:
        Yff = Y[np.ix_(free, free)] + np.eye(len(free)) * g_in
        rhs = -Y[np.ix_(free, fixed)] @ V[fixed]
        V[free] = np.linalg.solve(Yff, rhs)
        I_tia = {}
        for fam in 'abc':
            if fam not in drive:
                I_tia[fam] = V[idx[fam]] * g_in
        return I_tia, V

V_a = rng.uniform(-0.2, 0.2, N)   # read voltages small (below switching thr.)
V_b = rng.uniform(-0.2, 0.2, N)

rel = lambda x, y: np.linalg.norm(x - y) / np.linalg.norm(y)

print("=" * 72)
print("MODE 1: drive family a; b and c at ideal virtual ground")
print("Expected: I_b = G_ab^T V_a  AND  I_c = G_ac^T V_a  simultaneously")
I, _ = solve_network({'a': V_a}, 0.0, None)
print(f"  rel. error I_b vs G_ab^T V_a : {rel(I['b'], G_ab.T @ V_a):.2e}")
print(f"  rel. error I_c vs G_ac^T V_a : {rel(I['c'], G_ac.T @ V_a):.2e}")
print("  -> ONE drive step yields TWO different MVMs of the same input.")

print("=" * 72)
print("MODE 2: drive a AND b; read c   (fused sum of two MVMs)")
print("Expected: I_c = G_ac^T V_a + G_bc^T V_b")
I, _ = solve_network({'a': V_a, 'b': V_b}, 0.0, None)
ideal = G_ac.T @ V_a + G_bc.T @ V_b
print(f"  rel. error: {rel(I['c'], ideal):.2e}")
print("  -> e.g. state-space update x+ = A x + B u in a single analog step.")

print("=" * 72)
print("MODE 3 (failure mode): drive a only, but read lines NOT at virtual")
print("ground (finite TIA input resistance). The b-c block becomes a sneak")
print("network coupling the two outputs.")
for Rin in [1.0, 100.0, 10e3, 1e6]:
    I, V = solve_network({'a': V_a}, Rin, None)
    e_b = rel(I['b'], G_ab.T @ V_a)
    e_c = rel(I['c'], G_ac.T @ V_a)
    print(f"  R_in = {Rin:>9.0f} ohm   err(I_b) = {e_b:.3e}   err(I_c) = {e_c:.3e}")

print("=" * 72)
print("MODE 4: ring iteration. Drive a -> read b; apply I_b (scaled) as V_b")
print("-> read c; apply as V_c -> read a. Net: product G_ca^T G_bc^T G_ab^T V_a")
k = 5000.0  # TIA transimpedance (V/A), keeps voltages in read range
x = V_a.copy()
Ib, _ = solve_network({'a': x, 'c': np.zeros(N)}, 0.0, None)    # c grounded
vb = k * Ib['b']
Ic, _ = solve_network({'b': vb, 'a': np.zeros(N)}, 0.0, None)
vc = k * Ic['c']
Ia, _ = solve_network({'c': vc, 'b': np.zeros(N)}, 0.0, None)
result = k * Ia['a']
ideal = (k**3) * (G_ac @ (G_bc.T @ (G_ab.T @ V_a)))
print(f"  rel. error vs k^3 * G_ac G_bc^T G_ab^T V_a : {rel(result, ideal):.2e}")
print("  -> three-matrix chained product without leaving the analog domain,")
print("     cycling around the SAME physical array.")
