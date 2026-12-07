import numpy as np
rng = np.random.default_rng(0)
N = 5
# In a triangular line arrangement, all three families pass through every node.
# Following the sketch: moving up a green c-line, both a and b increase -> c = a - b + const.
def c_of(a, b): return a - b + (N - 1)          # c index runs 0..2N-2 (diagonals)

# ---- Model 1: plain two-terminal memristors (a Y of 3 conductances per node) ----
# Full nodal analysis incl. wire-segment resistance, inputs on a-lines, b & c lines held at 0 V (TIAs).
def solve_Y(Va, G, r_wire=1e-3):
    # unknowns: star-centre voltage of every node; a-line, b-line, c-line voltages at each node
    idx = {}
    def node(k):
        if k not in idx: idx[k] = len(idx)
        return idx[k]
    edges = []  # (n1, n2, conductance); n = ('fixed', V) for sources
    for a in range(N):
        for b in range(N):
            s = node(('s', a, b))
            for fam, k in (('a', a), ('b', b), ('c', c_of(a, b))):
                edges.append((s, node((fam, a, b)), G[fam][a, b]))
    gw = 1 / r_wire
    for a in range(N):           # a-line: driven at the b=N-1 end, runs through b
        for b in range(N - 1): edges.append((node(('a', a, b)), node(('a', a, b + 1)), gw))
        edges.append((node(('a', a, N - 1)), ('V', Va[a]), gw))
    for b in range(N):           # b-line: TIA virtual ground at the a=N-1 end
        for a in range(N - 1): edges.append((node(('b', a, b)), node(('b', a + 1, b)), gw))
        edges.append((node(('b', N - 1, b)), ('V', 0.0), gw))
    for c in range(2 * N - 1):   # c-line: chain through the nodes on its diagonal, grounded at the end
        pts = sorted((a, b) for a in range(N) for b in range(N) if c_of(a, b) == c)
        for p, q in zip(pts, pts[1:]): edges.append((node(('c',) + p), node(('c',) + q), gw))
        edges.append((node(('c',) + pts[0]), ('V', 0.0), gw))
    M = len(idx); L = np.zeros((M, M)); rhs = np.zeros(M); outI = {}
    for n1, n2, g in edges:
        if isinstance(n2, tuple):            # connection to a fixed source
            L[n1, n1] += g; rhs[n1] += g * n2[1]
        else:
            L[n1, n1] += g; L[n2, n2] += g; L[n1, n2] -= g; L[n2, n1] -= g
    V = np.linalg.solve(L, rhs)
    Ib = np.array([V[idx[('b', N - 1, b)]] * gw for b in range(N)])
    return Ib

G = {f: rng.uniform(1e-5, 1e-4, (N, N)) for f in 'abc'}
x, y = rng.uniform(0, .2, N), rng.uniform(0, .2, N)
lin_err = np.abs(solve_Y(x + y, G) - solve_Y(x, G) - solve_Y(y, G)).max()
print(f"Model 1 (passive memristors): superposition error = {lin_err:.2e} A  -> output is purely LINEAR in inputs")

# ---- Model 2: three-terminal gated memristor (memtransistor-like) ----
# c-line voltage gates the a->b conductance: I_ab = w_ab * k*(Vc - Vth) * Va  (linear/triode regime)
k, Vth = 1.0, 0.0
w = np.ones((N, N))                       # uniform weights first
yc = rng.uniform(0, 1, 2 * N - 1)        # signal placed on the c-lines
Ib = np.array([sum(w[a, b] * k * (yc[c_of(a, b)] - Vth) * x[a] for a in range(N)) for b in range(N)])
# compare with a plain cross-correlation of x and y
ref = np.array([sum(x[a] * yc[a - b + N - 1] for a in range(N)) for b in range(N)])
print("Model 2 (gated nodes, uniform w): b-line currents     =", np.round(Ib, 4))
print("                                  correlation x (*) y =", np.round(ref, 4))
