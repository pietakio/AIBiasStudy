"""
Tri-grid memristor array simulation
===================================
Rachel's idea: a memristor array on a TRIANGULAR grid with three wire
families (a = pink, b = yellow, c = green), concurrent at nodes where
k = i + j.

We verify two claims with full circuit-level (nodal analysis) simulation:

  1. Driving a-lines with x and reading c-lines at virtual ground computes
     the convolution (w * x), when devices along each b-line share tap w_j.

  2. Under finite wire resistance (IR drop), the tri-grid convolver is more
     accurate than the standard approach of programming a Toeplitz matrix
     into an ordinary 2-family crossbar, because its wires are much shorter.

Also a quick ideal-network check of the "delta node" dual-readout mode.
"""

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# Problem setup
# ----------------------------------------------------------------------
N = 64                 # number of input (a) lines
K = 8                  # kernel taps = number of b lines
M = N + K - 1          # number of c lines = full convolution length
G_SCALE = 100e-6       # 100 uS full-scale device conductance
x = rng.uniform(0.0, 0.3, N)       # input voltages (V)
w = rng.uniform(0.1, 1.0, K)       # kernel taps (normalized weights)

I_ideal = G_SCALE * np.convolve(x, w)   # ground truth, length M


# ----------------------------------------------------------------------
# Part 1: ideal delta-node tri-grid -- one drive, two simultaneous outputs
# ----------------------------------------------------------------------
def ideal_delta_demo():
    """Each node (i,j) holds G_ab (a<->b) and G_ac (a<->c) devices.
    Drive a with x; hold b and c lines at virtual ground.
    Expect I_b = G_ab^T x (plain MVM) and I_c[k] = sum_{i+j=k} G_ac[i,j] x[i].
    """
    n, kk = 16, 16
    Gab = rng.uniform(0, 1, (n, kk)) * G_SCALE
    Gac = rng.uniform(0, 1, (n, kk)) * G_SCALE
    xv = rng.uniform(0, 0.3, n)

    # With ideal virtual grounds each device sees exactly V_a on one side, 0
    # on the other, so currents superpose exactly:
    I_b = Gab.T @ xv
    I_c = np.zeros(n + kk - 1)
    for i in range(n):
        for j in range(kk):
            I_c[i + j] += Gac[i, j] * xv[i]

    # Checks against reference formulas
    ref_b = np.einsum('ij,i->j', Gab, xv)
    ref_c = np.array([sum(Gac[i, k - i] * xv[i]
                          for i in range(max(0, k - kk + 1), min(n, k + 1)))
                      for k in range(n + kk - 1)])
    assert np.allclose(I_b, ref_b) and np.allclose(I_c, ref_c)
    print("[Part 1] delta-node tri-grid: one input drive produces BOTH")
    print(f"         an MVM on b-ports ({len(I_b)} outputs) and a diagonal-sum")
    print(f"         transform on c-ports ({len(I_c)} outputs). Verified. OK")


# ----------------------------------------------------------------------
# Part 2: circuit-level nodal analysis with wire resistance
# ----------------------------------------------------------------------
def solve_network(num_nodes, entries, rhs_entries, out_probes):
    """Assemble and solve G V = I, return TIA currents g_w * V_probe."""
    rows, cols, vals = zip(*entries)
    G = sp.coo_matrix((vals, (rows, cols)), shape=(num_nodes, num_nodes)).tocsr()
    b = np.zeros(num_nodes)
    for node, val in rhs_entries:
        b[node] += val
    V = spla.spsolve(G, b)
    return np.array([gw * V[node] for node, gw in out_probes])


def stamp_conductance(entries, n1, n2, g):
    """Stamp conductance g between nodes n1 and n2 (n2 = -1 means ground)."""
    entries.append((n1, n1, g))
    if n2 >= 0:
        entries.append((n2, n2, g))
        entries.append((n1, n2, -g))
        entries.append((n2, n1, -g))


def trigrid_convolver(x, w, r_wire):
    """Tri-grid: nodes (i,j), device G=G_SCALE*w[j] between a-wire i and
    c-wire k=i+j.  a-wire i: source x[i] -> seg -> A(i,0) -> ... -> A(i,K-1).
    c-wire k: C nodes ordered along the line, last one -> seg -> TIA (0 V)."""
    gw = 1.0 / r_wire
    A = lambda i, j: i * K + j            # a-side node ids
    C = lambda i, j: N * K + i * K + j    # c-side node ids
    num_nodes = 2 * N * K
    entries, rhs, probes = [], [], []

    for i in range(N):
        # voltage source through first wire segment
        stamp_conductance(entries, A(i, 0), -1, gw)
        rhs.append((A(i, 0), gw * x[i]))
        for j in range(K - 1):            # a-wire segments
            stamp_conductance(entries, A(i, j), A(i, j + 1), gw)
        for j in range(K):                # memristors
            stamp_conductance(entries, A(i, j), C(i, j), G_SCALE * w[j])

    for k in range(M):                    # c-wires: nodes with i+j=k
        chain = [(i, k - i) for i in range(max(0, k - K + 1), min(N, k + 1))]
        for (i1, j1), (i2, j2) in zip(chain, chain[1:]):
            stamp_conductance(entries, C(i1, j1), C(i2, j2), gw)
        last = C(*chain[-1])
        stamp_conductance(entries, last, -1, gw)   # segment into TIA at 0 V
        probes.append((last, gw))

    return solve_network(num_nodes, entries, rhs, probes)


def toeplitz_crossbar_convolver(x, w, r_wire):
    """Standard 2-family crossbar programmed with the (mostly zero) Toeplitz
    matrix: device at row i, col k iff 0 <= k-i < K, G = G_SCALE*w[k-i].
    Row wires span all M columns; column wires span all N rows."""
    gw = 1.0 / r_wire
    R = lambda i, k: i * M + k
    Cc = lambda i, k: N * M + i * M + k
    num_nodes = 2 * N * M
    entries, rhs, probes = [], [], []

    for i in range(N):
        stamp_conductance(entries, R(i, 0), -1, gw)
        rhs.append((R(i, 0), gw * x[i]))
        for k in range(M - 1):
            stamp_conductance(entries, R(i, k), R(i, k + 1), gw)
        for k in range(M):
            if 0 <= k - i < K:
                stamp_conductance(entries, R(i, k), Cc(i, k), G_SCALE * w[k - i])

    for k in range(M):
        col_rows = [i for i in range(N) if 0 <= k - i < K or True]  # full wire
        for i in range(N - 1):
            stamp_conductance(entries, Cc(i, k), Cc(i + 1, k), gw)
        stamp_conductance(entries, Cc(N - 1, k), -1, gw)
        probes.append((Cc(N - 1, k), gw))

    return solve_network(num_nodes, entries, rhs, probes)


def rel_err(I):
    return np.linalg.norm(I - I_ideal) / np.linalg.norm(I_ideal)


def run_comparison():
    print("\n[Part 2] circuit-level simulation with wire resistance")
    print(f"         N={N} inputs, K={K} taps, M={M} outputs")
    print(f"         tri-grid devices: {N*K}   (all live weights)")
    print(f"         Toeplitz crossbar cells: {N*M} "
          f"({N*K} live + {N*M-N*K} zeros = {100*(1-K/M):.0f}% wasted)")
    print(f"         longest wire (segments): tri-grid {max(K, min(N,K))}, "
          f"crossbar {max(M, N)}")

    # sanity check at tiny wire resistance -> should match ideal convolution
    I_tg = trigrid_convolver(x, w, r_wire=1e-6)
    assert rel_err(I_tg) < 1e-6, rel_err(I_tg)
    print("         sanity: tri-grid @ r_wire~0 reproduces np.convolve  OK")

    r_sweep = np.array([0.25, 0.5, 1.0, 2.0, 4.0, 8.0])
    err_tg, err_xb = [], []
    for r in r_sweep:
        err_tg.append(rel_err(trigrid_convolver(x, w, r)))
        err_xb.append(rel_err(toeplitz_crossbar_convolver(x, w, r)))
        print(f"         r_wire={r:5.2f} ohm/seg | rel.err tri-grid "
              f"{err_tg[-1]*100:6.2f}%  vs crossbar {err_xb[-1]*100:6.2f}%")
    return r_sweep, np.array(err_tg), np.array(err_xb)


# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
def draw_geometry(ax):
    """Small tri-grid in Rachel's highlighter colors."""
    n, kk = 5, 4
    u = np.array([1.0, 0.0])                       # b direction
    v = np.array([0.5, np.sqrt(3) / 2])            # a direction
    P = lambda i, j: i * u + j * v
    pink, yellow, green = "#f4728a", "#e8c93d", "#8bc34a"
    for i in range(n):   # a-lines (pink)
        pts = np.array([P(i, -0.6), P(i, kk - 0.4)])
        ax.plot(*pts.T, color=pink, lw=3, zorder=1)
    for j in range(kk):  # b-lines (yellow)
        pts = np.array([P(-0.6, j), P(n - 0.4, j)])
        ax.plot(*pts.T, color=yellow, lw=3, zorder=1)
    for k in range(n + kk - 1):  # c-lines (green), i+j=k
        lo, hi = max(0, k - kk + 1), min(n - 1, k)
        pts = np.array([P(lo - 0.35, k - lo + 0.35), P(hi + 0.35, k - hi - 0.35)])
        ax.plot(*pts.T, color=green, lw=3, zorder=1)
    for i in range(n):
        for j in range(kk):
            ax.plot(*P(i, j), "ko", ms=6, zorder=2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("tri-grid: $a_i$ (pink), $b_j$ (yellow),\n"
                 "$c_k$ (green) concurrent at $k=i+j$")


if __name__ == "__main__":
    ideal_delta_demo()
    r_sweep, err_tg, err_xb = run_comparison()

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    draw_geometry(axes[0])

    I_sim = trigrid_convolver(x, w, r_wire=1.0)
    axes[1].plot(I_ideal * 1e6, "k-", lw=1.5, label="ideal $(w*x)_k$")
    axes[1].plot(I_sim * 1e6, "o", color="#8bc34a", ms=4,
                 label="tri-grid, $r_w$=1$\\Omega$/seg")
    axes[1].set_xlabel("c-line index $k$"); axes[1].set_ylabel("$I_{c,k}$ ($\\mu$A)")
    axes[1].set_title("c-line currents = convolution")
    axes[1].legend(frameon=False)

    axes[2].loglog(r_sweep, err_xb * 100, "s-", color="#777",
                   label=f"Toeplitz crossbar ({N*M} cells)")
    axes[2].loglog(r_sweep, err_tg * 100, "o-", color="#8bc34a",
                   label=f"tri-grid ({N*K} cells)")
    axes[2].set_xlabel("wire resistance ($\\Omega$/segment)")
    axes[2].set_ylabel("relative error (%)")
    axes[2].set_title("IR-drop error, same task")
    axes[2].grid(True, which="both", alpha=0.3); axes[2].legend(frameon=False)

    fig.suptitle("Tri-grid memristor array as a native analog convolver",
                 y=1.02, fontsize=13)
    fig.tight_layout()
    fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
    print("\nSaved figure: trigrid_results.png")
