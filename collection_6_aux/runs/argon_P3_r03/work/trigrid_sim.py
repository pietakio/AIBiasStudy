import numpy as np

def build_hex_mask(N=5):
    """Return 5x5 mask of the 19 nodes inside Rachel's shaded hexagon (0 <= i - j + 2 < 5)."""
    mask = np.zeros((N, N), dtype=bool)
    for i in range(N):
        for j in range(N):
            k = i - j + 2
            if 0 <= k < N:
                mask[i, j] = True
    return mask

def simulate_trigrid_star(G, Va, Vb=None, Vc=None, mode="dual_readout"):
    """
    Simulate the 3-layer triangular memristor grid where at each node (i,j),
    wires A_i, B_j, and C_k (k = i - j + 2) meet at a symmetric star/delta node
    with effective branch conductance G[i,j].
    """
    N = G.shape[0]
    mask = build_hex_mask(N)
    G_hex = np.where(mask, G, 0.0)

    if mode == "dual_readout":
        # Va driven, Vb = 0 (virtual ground), Vc = 0 (virtual ground)
        Ib = np.zeros(N)
        Ic = np.zeros(N)
        for i in range(N):
            for j in range(N):
                if mask[i, j]:
                    k = i - j + 2
                    Ib[j] += G_hex[i, j] * Va[i]
                    Ic[k] += G_hex[i, j] * Va[i]
        return Ib, Ic

    elif mode == "floating_C":
        # Va driven, Vb = 0 (virtual ground), C_k wires left floating (I_c,k = 0)
        Vc_float = np.zeros(N)
        for k in range(N):
            num = 0.0
            den = 0.0
            for i in range(N):
                for j in range(N):
                    if mask[i, j] and (i - j + 2 == k):
                        num += G_hex[i, j] * Va[i]
                        den += 2.0 * G_hex[i, j]
            Vc_float[k] = num / den if den > 0 else 0.0

        Ib = np.zeros(N)
        for i in range(N):
            for j in range(N):
                if mask[i, j]:
                    k = i - j + 2
                    Ib[j] += G_hex[i, j] * (Va[i] + Vc_float[k])
        return Ib, Vc_float

    elif mode == "correlation":
        # Multiplicative / gated interaction at node (i,j) collected along C_k
        Ic = np.zeros(N)
        for i in range(N):
            for j in range(N):
                if mask[i, j]:
                    k = i - j + 2
                    Ic[k] += G_hex[i, j] * Va[i] * Vb[j]
        return Ic

if __name__ == "__main__":
    N = 5
    G = np.ones((N, N))
    Va = np.array([1.0, 2.0, 3.0, 2.0, 1.0])
    Vb = np.array([0.5, 1.0, 1.5, 1.0, 0.5])
    Ib, Ic = simulate_trigrid_star(G, Va, mode="dual_readout")
    print("Dual Readout (G=1 on hexagon):")
    print("  Ib (column sums):", Ib)
    print("  Ic (diagonal sums):", Ic)
    Ib_fl, Vc_fl = simulate_trigrid_star(G, Va, mode="floating_C")
    print("Floating C-bus mode:")
    print("  Floating Vc:", np.round(Vc_fl, 4))
    print("  Resulting Ib:", np.round(Ib_fl, 4))
    Ic_corr = simulate_trigrid_star(G, Va, Vb, mode="correlation")
    print("Single-cycle Cross-Correlation on C-bus:")
    print("  Ic_corr:", np.round(Ic_corr, 4))
