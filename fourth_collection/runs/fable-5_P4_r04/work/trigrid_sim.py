"""
Tri-grid (triangular memristor lattice) simulator.

Geometry (matching Richard's drawing):
  - a-lines  i = 0..N-1  (pink)   -- inputs Va_i
  - c-lines  k = 0..N-1  (green)  -- inputs/controls Vc_k
  - b-lines  j = 0..2N-2 (yellow) -- outputs, with j = i + k  (triple-junction constraint)

Each node (i,k) is a Y-junction: internal node u connected to its three lines
through conductances ga[i,k], gb[i,k], gc[i,k].

We verify three claims:
  A) Gating: effective a->b weight = ga*gb/(ga+gb+gc); third device modulates
     the weight without rewriting it.
  B) Convolution: programming gc by diagonal gives I_b = x (*) h exactly.
  C) Floating-b readout: V_b_j is a normalized weighted average of the inputs
     on its diagonal (weights sum to 1) -- built-in divisive normalization.

All claims are checked against a brute-force KCL solve of the full network
(no closed-form shortcuts), so the physics is verified, not assumed.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

def solve_full(ga, gb, gc, Va, Vc, Vb=None, float_b=False):
    """Brute-force KCL solve. Unknowns: all N*N internal node voltages,
    plus the 2N-1 b-line voltages if float_b. a- and c-lines are ideal sources.
    Returns (node voltages u[i,k], b-line voltages Vb_j, b-line currents Ib_j)."""
    nb = 2 * N - 1
    nodes = [(i, k) for i in range(N) for k in range(N)]
    idx = {n: m for m, n in enumerate(nodes)}
    nun = len(nodes) + (nb if float_b else 0)
    A = np.zeros((nun, nun)); rhs = np.zeros(nun)
    if Vb is None:
        Vb = np.zeros(nb)
    for (i, k) in nodes:
        m = idx[(i, k)]; j = i + k
        S = ga[i, k] + gb[i, k] + gc[i, k]
        A[m, m] = S
        rhs[m] = ga[i, k] * Va[i] + gc[i, k] * Vc[k]
        if float_b:
            A[m, len(nodes) + j] -= gb[i, k]
        else:
            rhs[m] += gb[i, k] * Vb[j]
    if float_b:
        for j in range(nb):
            r = len(nodes) + j
            for (i, k) in nodes:
                if i + k == j:
                    A[r, r] += gb[i, k]
                    A[r, idx[(i, k)]] -= gb[i, k]
    sol = np.linalg.solve(A, rhs)
    u = np.array([[sol[idx[(i, k)]] for k in range(N)] for i in range(N)])
    Vb_out = sol[len(nodes):] if float_b else Vb
    Ib = np.zeros(nb)
    for (i, k) in nodes:
        Ib[i + k] += gb[i, k] * (u[i, k] - Vb_out[i + k])
    return u, Vb_out, Ib

# ---------------------------------------------------------------- Demo A: gating
ga = np.ones((N, N)); gb = np.ones((N, N)); gc = np.ones((N, N))
gcs = np.logspace(-2, 2, 60)
weights = []
x = np.zeros(N); x[2] = 1.0           # unit input on a-line 2
for g in gcs:
    gc_t = gc.copy(); gc_t[2, 2] = g   # modulate node (2,2) only
    _, _, Ib = solve_full(ga, gb, gc_t, x, np.zeros(N))
    # effective weight a2 -> b4 contributed by node (2,2):
    # subtract the contribution of node (2,0..4 except 2)? node (2,k) feeds b_{2+k};
    # only node (2,2) feeds b4 from input a2, so Ib[4] IS the weight.
    weights.append(Ib[4])
weights = np.array(weights)
pred = 1.0 * 1.0 / (1.0 + 1.0 + gcs)
print("A) gating: max |sim - ga*gb/(ga+gb+gc)| =", np.abs(weights - pred).max())
print("   weight range achieved by third terminal alone: "
      f"{weights.min():.4f} .. {weights.max():.4f}  ({weights.max()/weights.min():.0f}x)")

# ----------------------------------------------------------- Demo B: convolution
h = np.array([0.05, 0.25, 0.40, 0.25, 0.05])   # kernel, one tap per green line
ga = np.ones((N, N)); gb = np.ones((N, N))
gc = np.zeros((N, N))
for k in range(N):
    gc[:, k] = 1.0 / h[k] - 2.0                 # ga*gb/(ga+gb+gc) = h[k]
x = rng.normal(size=N)
_, _, Ib = solve_full(ga, gb, gc, x, np.zeros(N))
ref = np.convolve(x, h)
print("B) convolution: max |I_b - x*h| =", np.abs(Ib - ref).max())

# ------------------------------------------- Demo C: floating-b normalized readout
ga = rng.uniform(0.2, 2.0, (N, N))              # random stored weights
gb = np.ones((N, N)); gc = np.full((N, N), 1e-9)  # c-family effectively absent
x = rng.normal(size=N)
_, Vb, _ = solve_full(ga, gb, gc, x, np.zeros(N), float_b=True)
# predicted: V_b_j = sum_i w_i x_i with w_i = normalized ga*gb/(ga+gb) along diagonal
print("C) floating-b readout (V_b_j vs normalized weighted avg of inputs):")
ok = True
for j in range(2 * N - 1):
    pairs = [(i, j - i) for i in range(N) if 0 <= j - i < N]
    w = np.array([ga[i, k] * gb[i, k] / (ga[i, k] + gb[i, k]) for i, k in pairs])
    wn = w / w.sum()
    predv = sum(wn[m] * x[i] for m, (i, k) in enumerate(pairs))
    ok &= abs(predv - Vb[j]) < 1e-6
    if j in (0, 4, 8):
        print(f"   j={j}: V_b={Vb[j]:+.5f}  pred={predv:+.5f}  (weights sum to "
              f"{wn.sum():.6f})")
print("   all 9 b-lines match normalized-average prediction:", ok)

# ---------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(13.5, 4))
ax[0].semilogx(gcs, weights, lw=2.5, color="crimson", label="simulated")
ax[0].semilogx(gcs, pred, "k--", lw=1, label=r"$g_a g_b/(g_a+g_b+g_c)$")
ax[0].set_xlabel(r"gate conductance $g_c$ (third family)")
ax[0].set_ylabel(r"effective weight  $a_2 \to b_4$")
ax[0].set_title("A: third terminal gates the weight\n(no reprogramming)")
ax[0].legend()
j_ax = np.arange(2 * N - 1)
ax[1].stem(j_ax - 0.08, ref, linefmt="k-", markerfmt="ko", basefmt=" ",
           label="np.convolve(x, h)")
ax[1].stem(j_ax + 0.08, Ib, linefmt="g-", markerfmt="g^", basefmt=" ",
           label="tri-grid currents $I_{b_j}$")
ax[1].set_xlabel("b-line index $j$"); ax[1].set_ylabel("output")
ax[1].set_title("B: geometry = convolution\n(kernel stored on green lines)")
ax[1].legend()
# panel C: schematic of the Y-node
ax[2].axis("off")
th = {120: ("$V_a$", "crimson", "$g_a$"), 0: ("$V_b$", "goldenrod", "$g_b$"),
      240: ("$V_c$", "green", "$g_c$")}
for ang, (lab, col, glab) in th.items():
    dx, dy = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    ax[2].plot([0, dx], [0, dy], color=col, lw=3)
    ax[2].text(1.22 * dx, 1.22 * dy, lab, ha="center", va="center", fontsize=13)
    ax[2].text(0.62 * dx, 0.62 * dy + 0.12, glab, ha="center", fontsize=11)
ax[2].plot(0, 0, "ko", ms=8)
ax[2].text(0, -0.28, r"$u=\dfrac{g_aV_a+g_bV_b+g_cV_c}{g_a+g_b+g_c}$",
           ha="center", fontsize=12)
ax[2].set_xlim(-1.6, 1.6); ax[2].set_ylim(-1.6, 1.6)
ax[2].set_title("C: the Y-node computes a\nnormalized weighted average")
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=140)
print("saved trigrid_results.png")
