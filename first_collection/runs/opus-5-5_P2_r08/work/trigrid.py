import numpy as np
rng = np.random.default_rng(0)
N = 5; off = 2                      # 5 lines per family; c index k = i - j + 2 (read off the sketch)
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple-intersection nodes:", len(nodes))
M = np.zeros((N, N), int)
for i, j, k in nodes: M[j, i] = 1
print("a-b support (rows b_j, cols a_i):\n", M)

# --- Star device at each node: g_a, g_b, g_c to a floating centre. Full nodal analysis.
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}
W = 3 * N                            # wire indices: a 0..4, b 5..9, c 10..14
Nt = W + len(nodes)
def solve(Va, Vc):
    # b lines held at virtual ground (0 V); a and c driven; centres floating
    Gm = np.zeros((Nt, Nt))
    for m, (i, j, k) in enumerate(nodes):
        ctr = W + m
        for wire, gg in zip((i, N + j, 2 * N + k), g[(i, j, k)]):
            Gm[wire, wire] += gg; Gm[ctr, ctr] += gg
            Gm[wire, ctr] -= gg; Gm[ctr, wire] -= gg
    V = np.zeros(Nt); fixed = np.zeros(Nt, bool)
    V[:N] = Va; V[2*N:3*N] = Vc; fixed[:W] = True; V[N:2*N] = 0
    free = ~fixed
    V[free] = np.linalg.solve(Gm[np.ix_(free, free)], -Gm[np.ix_(free, fixed)] @ V[fixed])
    I = Gm @ V
    return -I[N:2*N]                 # current delivered into each b line

# delta-equivalent prediction: I_b = G_ab Va + G_cb Vc
Gab = np.zeros((N, N)); Gcb = np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in g.items():
    s = ga + gb + gc
    Gab[j, i] += ga * gb / s; Gcb[j, k] += gc * gb / s
Va, Vc = rng.normal(size=N), rng.normal(size=N)
print("max |nodal - delta-equivalent MVM|:", np.abs(solve(Va, Vc) - (Gab @ Va + Gcb @ Vc)).max())
print("superposition error:", np.abs(solve(2*Va, Vc) + solve(Va, -Vc) - solve(3*Va, 0*Vc) ).max())

# --- Gated (3-terminal) device: I_ab = G_ij * (beta*V_c) * V_a  -> bilinear
G = np.ones((N, N))
x, y = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in nodes: Ib[j] += G[j, i] * x[i] * y[k]
ref = [sum(x[i] * y[i - j + off] for i in range(N) if 0 <= i - j + off < N) for j in range(N)]
print("gated tri-grid output  :", np.round(Ib, 4))
print("cross-correlation lags :", np.round(ref, 4))
print("np.correlate(y,x) lags :", np.round(np.correlate(y, x, 'full')[N-1-off:N-1+off+1][::-1], 4))

# --- device counts vs wires
for n in range(2, 7):
    L = 2*n - 1; V_ = 3*n*(n-1) + 1; Wt = 3*L
    print(f"side {n}: wires {Wt}, nodes {V_}, delta devices {3*V_}, best crossbar w/ same wires {(Wt//2)*(Wt-Wt//2)}")
