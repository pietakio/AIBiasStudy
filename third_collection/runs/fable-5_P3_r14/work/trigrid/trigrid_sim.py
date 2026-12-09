"""
Tri-grid (triangular 3-family) resistive crossbar -- circuit verification.

Geometry: a-lines (i=0..N-1), b-lines (j=0..N-1), c-lines (k=i+j, k=0..2N-2).
At each lattice node (i,j) all three wires a_i, b_j, c_{i+j} meet.

Circuit model "Y-node": each node has a tiny conducting island; each of the
three wires contacts the island through its own memristive conductance
(ga, gb, gc).  We solve the full linear network (nodal analysis) with
a-lines driven by ideal sources and b-, c-lines held at virtual ground
(transimpedance readout), and compare against analytic claims.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# ---------- full nodal solve (general, no shortcuts) -------------------
def solve_trigrid(ga, gb, gc, Va, Vb_mode, Vc, N):
    """Unknowns: island voltages u_ij AND line currents implicitly.
    Lines are ideal conductors clamped to given potentials (sources / TIAs).
    Returns island voltages and the current flowing INTO each b-line."""
    # With lines clamped, islands couple only to lines -> solve exactly via
    # the Laplacian restricted to islands (still a genuine linear solve).
    nI = N * N
    A = np.zeros((nI, nI))
    rhs = np.zeros(nI)
    for i in range(N):
        for j in range(N):
            m = i * N + j
            s = ga[i, j] + gb[i, j] + gc[i, j]
            A[m, m] = s
            rhs[m] = ga[i, j] * Va[i] + gb[i, j] * Vb_mode[j] + gc[i, j] * Vc[i + j]
    u = np.linalg.solve(A, rhs)
    u = u.reshape(N, N)
    # current into b-line j (TIA at 0 V assumed when Vb_mode = 0)
    Ib = np.array([sum(gb[i, j] * (u[i, j] - Vb_mode[j]) for i in range(N))
                   for j in range(N)])
    Ic = np.array([sum(gc[i, j] * (u[i, j] - Vc[i + j])
                   for i in range(N) for j in range(N) if i + j == k)
                   for k in range(2 * N - 1)])
    return u, Ib, Ic

ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, 2 * N - 1)
zeros_b = np.zeros(N)

# ---- CLAIM 1: one input, two simultaneous outputs (fan-out mode) ------
u, Ib, Ic = solve_trigrid(ga, gb, gc, Va, zeros_b, np.zeros(2 * N - 1), N)
s = ga + gb + gc
W_ab = (ga * gb / s)          # effective weight a_i -> b_j
W_ac = (ga * gc / s)          # effective weight a_i -> c_{i+j}
Ib_pred = W_ab.T @ Va
Ic_pred = np.array([sum(W_ac[i, j] * Va[i] for i in range(N)
                    for j in range(N) if i + j == k) for k in range(2 * N - 1)])
print("CLAIM 1  (drive a, read b AND c at once):")
print("  Ib == (ga*gb/(ga+gb+gc))^T Va ?", np.allclose(Ib, Ib_pred))
print("  Ic == second MVM of same input ?", np.allclose(Ic, Ic_pred))

# ---- CLAIM 2: two inputs, one output: Ib = A@Va + B@Vc  (fan-in) ------
u2, Ib2, _ = solve_trigrid(ga, gb, gc, Va, zeros_b, Vc, N)
B = np.zeros((N, 2 * N - 1))                      # weight c_k -> b_j
for i in range(N):
    for j in range(N):
        B[j, i + j] += (gc[i, j] * gb[i, j] / s[i, j])
Ib2_pred = W_ab.T @ Va + B @ Vc
print("\nCLAIM 2  (drive a AND c, read b):")
print("  Ib == A@Va + B@Vc in a single step ?", np.allclose(Ib2, Ib2_pred))

# ---- CLAIM 3: program along c-diagonals -> hardware convolution -------
# Pairwise-device variant: a 2-terminal memristor G_ij between a_i and b_j,
# but programmed THROUGH the c-lines so every device on diagonal k=i+j
# shares one value h[k].  Then the crossbar output is a correlation.
h = rng.uniform(0.1, 1.0, 2 * N - 1)              # kernel, one tap per c-line
G = np.array([[h[i + j] for j in range(N)] for i in range(N)])
Ib3 = G.T @ Va                                     # standard crossbar readout
corr = np.correlate(h, Va, mode="valid")           # c[j] = sum_i h[i+j] Va[i]
print("\nCLAIM 3  (diagonal weight sharing = convolution engine):")
print("  crossbar output == correlate(h, Va) ?", np.allclose(Ib3, corr))

# ---- CLAIM 4: third terminal = divisive gating -----------------------
gc_sweep = np.linspace(0, 5, 200)
w_eff = (0.6 * 0.6) / (0.6 + 0.6 + gc_sweep)       # ga=gb=0.6 fixed
print("\nCLAIM 4  (gating): w_eff = ga*gb/(ga+gb+gc) -> c-line divisively")
print("  normalizes the a->b weight: w(gc=0)=%.3f  w(gc=5)=%.3f"
      % (w_eff[0], w_eff[-1]))

# ---------------------------- figure ----------------------------------
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
x = np.arange(N)
ax[0].bar(x - 0.18, Ib3, 0.36, label="tri-grid current $I_{b_j}$", color="#e8638c")
ax[0].bar(x + 0.18, corr, 0.36, label="np.correlate(h, Va)", color="#8bc34a")
ax[0].set_title("Claim 3: diagonal-programmed tri-grid\n= convolution engine")
ax[0].set_xlabel("output line $j$"); ax[0].set_ylabel("current (a.u.)")
ax[0].legend(frameon=False)
ax[1].plot(gc_sweep, w_eff, color="#e8b33a", lw=2.5)
ax[1].set_title("Claim 4: third wire divisively gates\n$w_{ab} = g_a g_b/(g_a{+}g_b{+}g_c)$")
ax[1].set_xlabel("control conductance $g_c$"); ax[1].set_ylabel("effective weight")
fig.tight_layout()
fig.savefig("trigrid_checks.png", dpi=140)
print("\nFigure saved: trigrid_checks.png")
