"""
Tri-grid memristor network simulation.
Three families of wires: a_i (i=0..N-1), b_j (j=0..N-1), c_k (k=0..2N-2).
Lattice node (i,j) lies on lines a_i, b_j, c_{i+j}  (the triangular-grid concurrency).
At each node we allow three pairwise memristors:
    gab[i,j] between a_i and b_j
    gac[i,j] between a_i and c_{i+j}
    gbc[i,j] between b_j and c_{i+j}
Each wire family is modeled as an ideal equipotential rail (standard crossbar idealization).
"""
import numpy as np
rng = np.random.default_rng(42)

N = 5
K = 2 * N - 1  # number of c-lines

def solve_network(gab, gac, gbc, Va=None, Vb=None, Vc=None):
    """
    Full nodal analysis. Va/Vb/Vc: arrays of fixed voltages, or None entries = floating.
    Pass e.g. Vb=np.zeros(N) for virtual ground. Entries of arrays may be np.nan = floating.
    Returns (Va_sol, Vb_sol, Vc_sol, Ia, Ib, Ic) where I = current flowing INTO each rail
    from the network's sources (i.e., what a transimpedance amp on that rail would read),
    defined only for rails at fixed potential (NaN elsewhere).
    """
    # node ordering: a:0..N-1, b:N..2N-1, c:2N..2N+K-1
    nA, nB = N, N
    ntot = nA + nB + K
    G = np.zeros((ntot, ntot))
    def add(p, q, g):
        G[p, p] += g; G[q, q] += g
        G[p, q] -= g; G[q, p] -= g
    for i in range(N):
        for j in range(N):
            k = i + j
            add(i, nA + j, gab[i, j])
            add(i, nA + nB + k, gac[i, j])
            add(nA + j, nA + nB + k, gbc[i, j])

    Vfix = np.full(ntot, np.nan)
    for arr, off in ((Va, 0), (Vb, nA), (Vc, nA + nB)):
        if arr is not None:
            Vfix[off:off + len(arr)] = arr
    fixed = ~np.isnan(Vfix)
    free = ~fixed
    V = Vfix.copy()
    if free.any():
        # G_ff V_f = -G_fc V_c
        V[free] = np.linalg.solve(G[np.ix_(free, free)],
                                  -G[np.ix_(free, fixed)] @ Vfix[fixed])
    I = G @ V  # current injected by source at each fixed node
    Ia, Ib, Ic = I[:nA].copy(), I[nA:nA+nB].copy(), I[nA+nB:].copy()
    for arr, Iarr in ((Va, Ia), (Vb, Ib), (Vc, Ic)):
        pass
    return V[:nA], V[nA:nA+nB], V[nA+nB:], Ia, Ib, Ic

# random positive conductances (memristor states), in units of, say, 100 uS
gab = rng.uniform(0.1, 1.0, (N, N))
gac = rng.uniform(0.1, 1.0, (N, N))
gbc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)   # input voltages on a-lines

print("=" * 70)
print("EXPERIMENT 1: tripartite MVM mode (b and c virtually grounded)")
print("=" * 70)
_, _, _, Ia, Ib, Ic = solve_network(gab, gac, gbc, Va=x, Vb=np.zeros(N), Vc=np.zeros(K))
# predictions
Ib_pred = gab.T @ x                      # ordinary crossbar MVM on the b-lines
Ic_pred = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_pred[i + j] += gac[i, j] * x[i]   # "anti-diagonal sum" MVM on c-lines
print("Ib (measured):  ", np.round(-Ib, 4))
print("Ib = Gab^T x :  ", np.round(Ib_pred, 4))
print("match:", np.allclose(-Ib, Ib_pred))
print("Ic (measured):  ", np.round(-Ic, 4))
print("Ic predicted :  ", np.round(Ic_pred, 4))
print("match:", np.allclose(-Ic, Ic_pred))

print()
print("=" * 70)
print("EXPERIMENT 2: floating c-layer  ->  one-shot matrix-product (Schur)")
print("=" * 70)
_, _, Vc_sol, Ia, Ib, Ic = solve_network(gab, gac, gbc, Va=x, Vb=np.zeros(N), Vc=None)
# Build the block matrices
A = gab.T                                   # (N x N): a -> b direct
B = np.zeros((K, N))                        # (K x N): a -> c
C = np.zeros((N, K))                        # (N x K): c -> b
for i in range(N):
    for j in range(N):
        k = i + j
        B[k, i] += gac[i, j]
        C[j, k] += gbc[i, j]
D = np.diag(B.sum(axis=1) + C.sum(axis=0))  # total conductance hanging on each c-line
Ib_pred = (A + C @ np.linalg.inv(D) @ B) @ x
print("Ib (measured)             :", np.round(-Ib, 4))
print("(A + C D^-1 B) x (predict):", np.round(Ib_pred, 4))
print("match:", np.allclose(-Ib, Ib_pred))
print()
print("-> the floating third layer multiplies two programmed matrices IN THE WIRES.")
print("   A crossbar computes  y = A x.  The tri-grid computes  y = (A + C D^-1 B) x")
print("   in a single resistive settling step. Set gab ~ 0 and you get a pure")
print("   normalized two-layer product  y = C D^-1 B x.")

print()
print("=" * 70)
print("EXPERIMENT 3: convolution hardwired by geometry (k = i + j)")
print("=" * 70)
h = rng.uniform(0.1, 1.0, N)                # a kernel, stored along b-lines
gac_conv = np.tile(h, (N, 1))               # gac[i,j] = h[j]  (constant along each b-line)
zeros = np.zeros((N, N)) + 1e-12
_, _, _, Ia, Ib, Ic = solve_network(zeros, gac_conv, zeros, Va=x,
                                    Vb=np.zeros(N), Vc=np.zeros(K))
print("Ic (measured)   :", np.round(-Ic, 4))
print("np.convolve(x,h):", np.round(np.convolve(x, h), 4))
print("match:", np.allclose(-Ic, np.convolve(x, h), atol=1e-8))
print()
print("-> currents on the c-lines are literally the convolution x * h, because")
print("   line c_k collects exactly the nodes with i + j = k.")
