"""
Tri-grid (triangular) memristor network — circuit-level analysis.

Geometry (tri-coordinates, matching Dr. Vance's sketch):
  - Na a-lines (indices i), Nb b-lines (indices j), c-lines indexed s = i + j.
  - Triple intersection: a_i, b_j, c_s meet at one node iff s = i + j.
    (This is the concurrency condition of a triangular grid; in the sketch
     the 5 c-lines cover the central anti-diagonals of the 5x5 rhombus.)
  - Node model "Y-junction": each of the three wires connects to a common
    internal node u_ij through its own memristive conductance
    ga[i,j], gb[i,j], gc[i,j]  (3 devices per node).

Electrical scenarios tested:
  1. a,c driven, b at virtual ground  -> exact nodal solution vs. analytic
     effective-weight formula  W_ab = ga*gb/(ga+gb+gc), W_cb = gc*gb/(...).
  2. Gating: sweep gc and watch the a->b coupling get divisively modulated.
  3. Convolution: ground a, drive c, read b, program devices uniformly
     along each a-line -> c->b map should be Toeplitz (pure correlation).
  4. Floating c-lines: c-line potentials become free unknowns -> lateral
     coupling (diffusion) along the third lattice direction.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
Na, Nb = 5, 5
Ns = Na + Nb - 1  # c-lines, s = i+j in 0..8

def solve_grid(ga, gb, gc, Va, Vc=None, b_mode="virtual_ground", c_mode="driven"):
    """
    Full nodal analysis. Unknowns: internal node potentials u_ij
    (+ c-line potentials if floating). a-lines ideally driven at Va[i].
    b-lines at 0 V (virtual ground, read currents).
    Returns Ib[j] (current into each b-line) and node potentials.
    """
    nU = Na * Nb
    idxU = lambda i, j: i * Nb + j
    nX = nU + (Ns if c_mode == "floating" else 0)
    A = np.zeros((nX, nX)); rhs = np.zeros(nX)

    for i in range(Na):
        for j in range(Nb):
            s = i + j
            k = idxU(i, j)
            gsum = ga[i, j] + gb[i, j] + gc[i, j]
            A[k, k] = gsum
            rhs[k] += ga[i, j] * Va[i]          # a-line drive
            # b-line at 0 V contributes nothing to rhs
            if c_mode == "driven":
                rhs[k] += gc[i, j] * Vc[s]
            else:                                # floating c-line potential p_s
                A[k, nU + s] -= gc[i, j]

    if c_mode == "floating":
        # KCL on each floating c-line: sum of currents from its nodes = 0
        for s in range(Ns):
            row = nU + s
            for i in range(Na):
                j = s - i
                if 0 <= j < Nb:
                    A[row, nU + s] += gc[i, j]
                    A[row, idxU(i, j)] -= gc[i, j]

    x = np.linalg.solve(A, rhs)
    u = x[:nU].reshape(Na, Nb)
    Ib = np.array([sum(gb[i, j] * u[i, j] for i in range(Na)) for j in range(Nb)])
    return Ib, u

# ---------- Test 1: analytic effective weights vs full solve -------------
ga = rng.uniform(0.1, 1.0, (Na, Nb))
gb = rng.uniform(0.1, 1.0, (Na, Nb))
gc = rng.uniform(0.1, 1.0, (Na, Nb))
Va = rng.uniform(-1, 1, Na)
Vc = rng.uniform(-1, 1, Ns)

Ib, _ = solve_grid(ga, gb, gc, Va, Vc)

W_ab = ga * gb / (ga + gb + gc)                      # (i,j)
Ib_analytic = W_ab.T @ Va
for i in range(Na):
    for j in range(Nb):
        Ib_analytic[j] += (gc[i, j] * gb[i, j] / (ga + gb + gc)[i, j]) * Vc[i + j]
print("Test 1  max |simulated - analytic| =", np.max(np.abs(Ib - Ib_analytic)))

# Superposition check (linearity in inputs, fixed conductances)
Ib_a, _ = solve_grid(ga, gb, gc, Va, 0 * Vc)
Ib_c, _ = solve_grid(ga, gb, gc, 0 * Va, Vc)
print("Test 1b superposition residual     =", np.max(np.abs(Ib - (Ib_a + Ib_c))))

# ---------- Test 2: divisive gating by the third layer -------------------
gcs = np.linspace(0.01, 5, 60)
Weff = []
for g in gcs:
    gc2 = np.full((Na, Nb), g)
    Ib2, _ = solve_grid(np.full((Na, Nb), .5), np.full((Na, Nb), .5), gc2,
                        np.eye(Na)[2], np.zeros(Ns))     # impulse on a_2
    Weff.append(Ib2[3])                                  # coupling a2 -> b3
Weff = np.array(Weff)
Weff_analytic = .5 * .5 / (.5 + .5 + gcs)
print("Test 2  gating curve max error     =", np.max(np.abs(Weff - Weff_analytic)))

# ---------- Test 3: geometric convolution (weights uniform per a-line) ---
kernel = np.array([0.1, 0.5, 1.0, 0.5, 0.1])             # programmed along a-lines
gag = np.full((Na, Nb), 1e-9)                            # a-devices ~off
gbg = np.full((Na, Nb), 1.0)
gcg = np.tile(kernel[:, None], (1, Nb))                  # gc depends only on i
x = rng.uniform(-1, 1, Ns)                               # signal on c-lines
Ib3, _ = solve_grid(gag, gbg, gcg, np.zeros(Na), x)
w_eff = kernel * 1.0 / (1e-9 + 1.0 + kernel)             # per-i effective weight
y_ref = np.array([sum(w_eff[i] * x[j + i] for i in range(Na)) for j in range(Nb)])
print("Test 3  convolution residual       =", np.max(np.abs(Ib3 - y_ref)))

# effective c->b matrix (should be Toeplitz)
M = np.zeros((Nb, Ns))
for s in range(Ns):
    e = np.zeros(Ns); e[s] = 1.0
    M[:, s], _ = solve_grid(gag, gbg, gcg, np.zeros(Na), e)

# ---------- Test 4: floating c-lines -> lateral diffusion ----------------
gflat = np.full((Na, Nb), 1.0)
Ib_f, _ = solve_grid(gflat, gflat, gflat, np.eye(Na)[2], c_mode="floating")
Ib_d, _ = solve_grid(gflat, gflat, gflat, np.eye(Na)[2], np.zeros(Ns))
print("Test 4  impulse response, c grounded:", np.round(Ib_d, 4))
print("Test 4  impulse response, c floating:", np.round(Ib_f, 4))

# ---------- Figure --------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
im = ax[0].imshow(M, cmap="viridis", aspect="auto")
ax[0].set_title("c→b effective matrix\n(geometry-enforced Toeplitz)")
ax[0].set_xlabel("c-line s"); ax[0].set_ylabel("b-line j")
plt.colorbar(im, ax=ax[0])

ax[1].plot(gcs, Weff_analytic, "k-", label=r"$g_a g_b/(g_a+g_b+g_c)$")
ax[1].plot(gcs[::4], Weff[::4], "ro", label="full Kirchhoff solve")
ax[1].set_title("Divisive gating of a→b weight\nby third-layer conductance")
ax[1].set_xlabel(r"$g_c$ (S)"); ax[1].set_ylabel(r"$W_{eff}$ (S)"); ax[1].legend()

ax[2].plot(range(Nb), Ib_d, "s-", label="c-lines grounded")
ax[2].plot(range(Nb), Ib_f, "o-", label="c-lines floating")
ax[2].set_title("b-line response to impulse on $a_2$")
ax[2].set_xlabel("b-line j"); ax[2].set_ylabel(r"$I_b$ (A)"); ax[2].legend()

plt.tight_layout()
plt.savefig("trigrid_analysis.png", dpi=150)
print("Figure saved: trigrid_analysis.png")
