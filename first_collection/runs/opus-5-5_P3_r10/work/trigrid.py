import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Rachel's lattice: a-line i, b-line j meet c-line k only if k = i - j + 2
verts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(verts), "of", N*N, "a-b crossings")

# ---------- Case 1: linear 2-terminal memristors (a-b, b-c, c-a at each vertex) ----------
G = {p: rng.uniform(0.1, 1, len(verts)) for p in ("ab", "bc", "ca")}
def currents_linear(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for n, (i, j, k) in enumerate(verts):
        for (p, (u, U, Iu), (v, V, Iv)) in [("ab", (i, Va, Ia), (j, Vb, Ib)),
                                            ("bc", (j, Vb, Ib), (k, Vc, Ic)),
                                            ("ca", (k, Vc, Ic), (i, Va, Ia))]:
            cur = G[p][n] * (U[u] - V[v]); Iu[u] -= cur; Iv[v] += cur
    return Ia, Ib, Ic
# test for any multiplicative (bilinear) interaction between a-inputs and b-inputs at c outputs
x, y, dx, dy, z0 = rng.normal(size=(5, N))
f = lambda X, Y: currents_linear(X, Y, np.zeros(N))[2]
mixed = f(x+dx, y+dy) - f(x+dx, y) - f(x, y+dy) + f(x, y)
print("linear cells: max mixed (bilinear) term =", np.abs(mixed).max())

# ---------- Case 2: 3-terminal gated cells (memtransistor-like) ----------
# device between a_i and b_j, conductance tuned by gate line c_k: g = g0 + alpha*Vc
def read_gated(x, z, g0, alpha, Nn, vlist):
    I = np.zeros(Nn)                     # b-lines held at virtual ground
    for n, (i, j, k) in enumerate(vlist):
        I[j] += (g0[n] + alpha[n] * z[k]) * x[i]
    return I
g0 = np.full(len(verts), 0.5); alpha = np.ones(len(verts))
x, z = rng.normal(size=(2, N))
out = read_gated(x, z, g0, alpha, N, verts) - read_gated(x, 0*z, g0, alpha, N, verts)  # subtract the z=0 baseline
ref = np.array([sum(x[i]*z[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
print("gated hexagon output :", np.round(out, 4)); print("direct correlation   :", np.round(ref, 4))

# ---------- Case 3: wrap-around ("toroidal") version -> full cyclic convolution ----------
M = 8
tv = [(i, j, (i - j) % M) for i in range(M) for j in range(M)]       # every crossing is a triple point
x, z = rng.normal(size=(2, M))
ideal = read_gated(x, z, np.zeros(M*M), np.ones(M*M), M, tv)
fft = np.real(np.fft.ifft(np.conj(np.fft.fft(z)) * np.fft.fft(x)))   # sum_i x_i z_{i-j}
fft = np.array([sum(x[i]*z[(i-j) % M] for i in range(M)) for j in range(M)])
noisy = read_gated(x, z, np.zeros(M*M), 1 + 0.05*rng.normal(size=M*M), M, tv)  # 5% device mismatch
print("torus vs exact cyclic correlation, max err:", np.abs(ideal - fft).max())
print("with 5% device spread, rel err:", np.linalg.norm(noisy - fft)/np.linalg.norm(fft))

# ---------- Figure ----------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
s3 = np.sqrt(3)/2
P = lambda i, j: (i - 0.5*j, s3*j)        # a-lines lean like in the sketch
A = ax[0]
for i in range(N): A.plot(*zip(P(i, -0.6), P(i, N-0.4)), c="crimson", lw=2)
for j in range(N): A.plot(*zip(P(-0.6+j*0, j)[:1]+(0,), (0,)), alpha=0)  # placeholder
for j in range(N): A.plot([P(0, j)[0]-0.8, P(N-1, j)[0]+0.8], [s3*j]*2, c="gold", lw=2)
for k in range(N):
    pts = [P(i, j) for (i, j, kk) in verts if kk == k]
    pts.sort(key=lambda p: p[1]); (x0, y0), (x1, y1) = pts[0], pts[-1]
    A.plot([x0-0.3, x1+0.3], [y0-0.6, y1+0.6], c="limegreen", lw=2)
for i in range(N):
    for j in range(N):
        on = 0 <= i-j+2 < N
        A.plot(*P(i, j), "o", c="k" if on else "lightgray", ms=7)
        A.annotate(f"R{i}{j}" + (f"\nc{i-j+2}" if on else ""), P(i, j), xytext=(4, 3),
                   textcoords="offset points", fontsize=7, color="k" if on else "gray")
A.set_title("Your lattice: c-line through (a_i, b_j) is k = i - j + 2\n19 triple points (black), 6 two-way crossings (gray)")
A.set_aspect("equal"); A.axis("off")
B = ax[1]
B.plot(fft, "ko-", label="exact cyclic correlation")
B.plot(ideal, "c--s", label="tri-grid (ideal)", ms=5)
B.plot(noisy, "m:^", label="tri-grid, 5% device spread")
B.set_xlabel("b-line index j"); B.set_ylabel("output current (a.u.)")
B.set_title("Toroidal 8x8x8 tri-grid with gated cells:\ntwo *live* input vectors correlated in one read")
B.legend(); plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
