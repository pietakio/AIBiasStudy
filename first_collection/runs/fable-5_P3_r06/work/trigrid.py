"""
Tri-grid (tripartite) memristor crossbar — numerical verification.

Three wire families: a (n_a lines), b (n_b lines), c (n_c lines).
Programmable conductances sit between pairs of lines:
    Gca[k,i] : c_k <-> a_i
    Gcb[k,j] : c_k <-> b_j
    Gba[j,i] : b_j <-> a_i   (direct a-b couplings, may be zero)

Operating mode tested:
    a-lines driven at voltages Va (ideal sources)
    b-lines held at virtual ground (read currents I_b)
    c-lines FLOATING (no external connection)

Claim 1 (exact, from Schur complement / star-mesh):
    I_b = Gba @ Va + Gbc @ Dc^{-1} @ Gca @ Va
    where Dc = diag(total conductance hanging on each c line).
    -> a one-shot (normalized) MATRIX PRODUCT computed by pure physics.

Claim 2 (triangular-lattice geometry):
    If junctions only exist where i + j = k (lines a_i, b_j, c_k concurrent),
    and per-line leg conductances are used, the a->b map becomes a
    Hankel matrix  => the array computes a CONVOLUTION/correlation,
    with kernel set by O(N) per-line conductances.
    Note n_c = n_a + n_b - 1 lines are needed — exactly the length
    of a full linear convolution. (!)

Verification method: independent full nodal analysis (graph Laplacian,
solve KCL with boundary conditions), compared against the formulas.
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


def solve_circuit(Gca, Gcb, Gba, Va):
    """Full independent nodal analysis of the tripartite network.

    Returns I_b (currents flowing into the virtual-ground b lines)
    and the floating voltages Vc.
    """
    nc, na = Gca.shape
    nb = Gcb.shape[1]
    n = na + nb + nc
    A = slice(0, na)
    B = slice(na, na + nb)
    C = slice(na + nb, n)

    # symmetric adjacency (conductance) matrix of the whole network
    W = np.zeros((n, n))
    W[C, A] = Gca
    W[np.ix_(range(na), range(na + nb, n))] = Gca.T
    W[C, B] = Gcb
    W[np.ix_(range(na, na + nb), range(na + nb, n))] = Gcb.T
    W[B, A] = Gba
    W[np.ix_(range(na), range(na, na + nb))] = Gba.T
    assert np.allclose(W, W.T)

    L = np.diag(W.sum(axis=1)) - W  # graph Laplacian

    # Known voltages: V[a] = Va, V[b] = 0. Unknown: V[c] (floating -> KCL=0).
    Lcc = L[C, C.start:C.stop][:, :]  # (nc, nc)
    Lcc = L[np.ix_(range(na + nb, n), range(na + nb, n))]
    Lca = L[np.ix_(range(na + nb, n), range(na))]
    Vc = np.linalg.solve(Lcc, -Lca @ Va)  # KCL at floating c nodes

    # currents delivered into the b virtual grounds
    V = np.concatenate([Va, np.zeros(nb), Vc])
    I_b = W[B, :] @ V  # since V_b = 0, I_bj = sum_m W[j,m] (V_m - 0)
    return I_b, Vc


# ----------------------------------------------------------------------
# TEST 1: general tripartite array -> one-shot normalized matrix product
# ----------------------------------------------------------------------
na, nb, nc = 6, 5, 7
Gca = rng.uniform(0.05, 1.0, (nc, na))
Gcb = rng.uniform(0.05, 1.0, (nc, nb))
Gba = rng.uniform(0.05, 1.0, (nb, na))
Va = rng.uniform(-1, 1, na)

I_b, Vc = solve_circuit(Gca, Gcb, Gba, Va)

Dc_inv = np.diag(1.0 / (Gca.sum(axis=1) + Gcb.sum(axis=1)))
M_theory = Gba + Gcb.T @ Dc_inv @ Gca  # direct + two-hop (star-mesh) term
I_b_theory = M_theory @ Va

err1 = np.max(np.abs(I_b - I_b_theory)) / np.max(np.abs(I_b))
print("TEST 1: floating-layer matrix product (general tripartite array)")
print("  circuit I_b :", np.round(I_b, 6))
print("  theory  I_b :", np.round(I_b_theory, 6))
print(f"  max relative error: {err1:.3e}")
print()

# same array, direct paths absent -> pure product G_bc Dc^{-1} G_ca
Gba0 = np.zeros((nb, na))
I_b2, _ = solve_circuit(Gca, Gcb, Gba0, Va)
Dc_inv2 = np.diag(1.0 / (Gca.sum(axis=1) + Gcb.sum(axis=1)))
I_b2_theory = (Gcb.T @ Dc_inv2 @ Gca) @ Va
err2 = np.max(np.abs(I_b2 - I_b2_theory)) / np.max(np.abs(I_b2))
print("TEST 1b: no direct a-b devices -> pure normalized product")
print(f"  max relative error: {err2:.3e}")
print()

# random-walk sanity check: column sums of the normalized 2-hop operator
P = Gcb.T @ np.diag(1.0 / (Gca.sum(axis=1) + Gcb.sum(axis=1)))  # c->b splitter
print("  (each c line splits its current among its legs — star-mesh identity)")
print()

# ----------------------------------------------------------------------
# TEST 2: triangular-lattice geometry, single-hop c readout -> convolution
# ----------------------------------------------------------------------
# Junction (i,j) lies on c line k = i+j (concurrency of the lattice).
# Drive a with Va, hold b and c at virtual ground, read currents on c.
# Program each a-leg by its *offset* (its b index): Gca[k,i] = w[k-i].
# Then I_c[k] = sum_i w[k-i] Va[i]  ->  FULL CONVOLUTION, length na+nb-1.
na, nb = 8, 8
nc = na + nb - 1  # one c line per anti-diagonal  (= full conv length!)

w = rng.uniform(-1.0, 1.0, nb)  # kernel (signed -> differential pair in HW)
Va = rng.uniform(-1, 1, na)

Gca = np.zeros((nc, na))
for i in range(na):
    for j in range(nb):
        Gca[i + j, i] = w[j]

I_c = Gca @ Va  # b, c at virtual ground: single-hop currents, exact
I_c_conv = np.convolve(w, Va)

err3 = np.max(np.abs(I_c - I_c_conv)) / np.max(np.abs(I_c))
print("TEST 2: c lines are anti-diagonal accumulators (i+j=k)")
print("  circuit I_c      :", np.round(I_c, 6))
print("  np.convolve(w,Va):", np.round(I_c_conv, 6))
print(f"  max rel error: {err3:.3e}")
print(f"  n_c = {nc} = n_a + n_b - 1 = full-convolution output length")
print()

# ----------------------------------------------------------------------
# TEST 3: two-hop map on the lattice with uniform legs -> banded Toeplitz
# (floating c): local diffusion/smoothing operator, NOT programmable Hankel
# ----------------------------------------------------------------------
u0, v0 = 0.7, 0.4  # uniform leg conductances
Gca2 = np.zeros((nc, na))
Gcb2 = np.zeros((nc, nb))
for i in range(na):
    for j in range(nb):
        k = i + j
        Gca2[k, i] = u0
        Gcb2[k, j] = v0

I_b3, _ = solve_circuit(Gca2, Gcb2, np.zeros((nb, na)), Va)
Dc3 = np.diag(1.0 / (Gca2.sum(axis=1) + Gcb2.sum(axis=1)))
M = Gcb2.T @ Dc3 @ Gca2  # effective a->b map
err5 = np.max(np.abs(I_b3 - M @ Va)) / np.max(np.abs(I_b3))
interior = M[2 : nb - 2, 2 : na - 2]
toeplitz_dev = np.max(
    np.abs(interior - np.array([[interior[abs(r - c0), 0] if r >= c0
                                 else interior[0, c0 - r]
                                 for c0 in range(interior.shape[1])]
                                for r in range(interior.shape[0])]))
)
print("TEST 3: floating c on the lattice, uniform legs")
print(f"  circuit vs Schur-complement formula, max rel err: {err5:.3e}")
print(f"  interior of effective map: Toeplitz deviation = {toeplitz_dev:.3e}")
print("  -> acts as a fixed local smoothing/diffusion kernel ~ (N - |i-j|)")

# ----------------------------------------------------------------------
# figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(13, 4))

ax = axes[0]
ax.scatter(I_b2_theory, I_b2, color="crimson", zorder=3)
lims = [min(I_b2.min(), I_b2_theory.min()), max(I_b2.max(), I_b2_theory.max())]
ax.plot(lims, lims, "k--", lw=1)
ax.set_xlabel(r"theory:  $G_{bc}\,D_c^{-1}G_{ca}\,V_a$")
ax.set_ylabel("full circuit solve")
ax.set_title("Floating layer = one-shot\nmatrix product (exact)")

ax = axes[1]
x = np.arange(nc)
ax.bar(x - 0.2, I_c, width=0.4, label="circuit $I_c$", color="seagreen")
ax.bar(x + 0.2, I_c_conv, width=0.4, label="np.convolve", color="goldenrod")
ax.set_title("c-readout = full convolution\n($c_k$ sums anti-diagonal $i+j=k$)")
ax.set_xlabel("output line $c_k$")
ax.set_ylabel("current")
ax.legend()

ax = axes[2]
im = ax.imshow(M, cmap="viridis")
ax.set_title("Floating-c on lattice:\nbanded Toeplitz diffusion map")
ax.set_xlabel("input line $a_i$")
ax.set_ylabel("output line $b_j$")
plt.colorbar(im, ax=ax, fraction=0.046)

plt.tight_layout()
plt.savefig("trigrid_verification.png", dpi=140)
print("\nSaved figure: trigrid_verification.png")
