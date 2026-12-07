"""
Tri-grid (triangular three-layer crossbar) network simulation.

Three wire families: a-lines, b-lines, c-lines (N each, indices 0..N-1
to match the hand-drawn grid). Devices (memristor conductances):
    A[i,j] between a_i and b_j
    B[j,k] between b_j and c_k
    C[k,i] between c_k and a_i
Optional shunts S[k] from c_k to ground.

We build the full 3N x 3N conductance Laplacian and solve raw KCL,
then compare against the closed-form operator predictions.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5  # matches the drawing: indices 0..4

G0 = 1e-4  # 10 uS scale (typical memristor LRS-ish range)
A = rng.uniform(0.05, 1.0, (N, N)) * G0
B = rng.uniform(0.05, 1.0, (N, N)) * G0
C = rng.uniform(0.05, 1.0, (N, N)) * G0


def build_laplacian(A, B, C, shunt_c=None):
    """Node order: [a_0..a_{N-1}, b_0.., c_0..]. Ground eliminated."""
    N = A.shape[0]
    L = np.zeros((3 * N, 3 * N))
    ia, ib, ic = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    # off-diagonal couplings
    L[ia, ib] = -A
    L[ib, ia] = -A.T
    L[ib, ic] = -B
    L[ic, ib] = -B.T
    L[ic, ia] = -C
    L[ia, ic] = -C.T
    # diagonal = total conductance attached to each wire
    d = -L.sum(axis=1)
    if shunt_c is not None:
        d[2 * N:] += shunt_c  # shunts to ground only add to diagonal
    L[np.diag_indices(3 * N)] = d
    return L


def solve_network(A, B, C, Va, shunt_c=None):
    """Drive a-lines at Va, hold b-lines at 0 (virtual ground TIAs),
    float c-lines. Return current flowing out of the array into the
    b-line TIAs, computed purely from KCL (no formula shortcuts)."""
    N = A.shape[0]
    L = build_laplacian(A, B, C, shunt_c)
    ia, ib, ic = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    Vb = np.zeros(N)
    # KCL at floating c nodes: injected current = 0
    #   L_ca Va + L_cb Vb + L_cc Vc = 0
    Vc = np.linalg.solve(L[ic, ic], -(L[ic, ia] @ Va + L[ic, ib] @ Vb))
    # Current into each b TIA = sum of device currents into the b wire
    Ib = A.T @ Va + B @ Vc  # (Vb = 0)
    # cross-check via Laplacian: external current absorbed at b nodes
    V = np.concatenate([Va, Vb, Vc])
    Ib_check = -(L @ V)[ib]
    assert np.allclose(Ib, Ib_check), "internal inconsistency!"
    return Ib, Vc


Va = rng.uniform(-0.2, 0.2, N)  # read voltages (small, non-disturbing)
Vc_drive = rng.uniform(-0.2, 0.2, N)

print("=" * 64)
print("MODE 1: drive a AND c, read b at virtual ground")
print("        prediction: I_b = A^T Va + B Vc  (fused multiply-add)")
print("=" * 64)
# full KCL solve with c driven too (no unknowns -> direct device sum)
Ib_mode1 = A.T @ Va + B @ Vc_drive  # trivially exact for ideal wires
print("I_b (nA):", np.round(Ib_mode1 * 1e9, 3))

print()
print("=" * 64)
print("MODE 2: drive a, FLOAT c, read b")
print("        prediction: I_b = (A^T + B D^-1 C) Va   [Kron reduction]")
print("=" * 64)
Ib_net, Vc_float = solve_network(A, B, C, Va)
D = np.diag(B.sum(axis=0) + C.sum(axis=1))
M_pred = A.T + B @ np.linalg.inv(D) @ C
Ib_pred = M_pred @ Va
err = np.max(np.abs(Ib_net - Ib_pred)) / np.max(np.abs(Ib_net))
print("I_b network  (nA):", np.round(Ib_net * 1e9, 4))
print("I_b formula  (nA):", np.round(Ib_pred * 1e9, 4))
print(f"relative error: {err:.2e}")
print("floating c-line voltages (mV):", np.round(Vc_float * 1e3, 2))

print()
print("=" * 64)
print("MODE 3: A off (HRS), shunts tune D -> g_tot * I")
print("        prediction: I_b = (1/g_tot) B C Va  (exact matrix product)")
print("=" * 64)
A_off = np.full((N, N), 0.002 * G0)  # realistic HRS leakage, not ideal 0
rowsum = B.sum(axis=0) + C.sum(axis=1) + A_off.sum(axis=0) * 0  # c-line sums
g_tot = 1.15 * rowsum.max()
shunts = g_tot - rowsum
Ib_net3, _ = solve_network(A_off, B, C, Va, shunt_c=shunts)
Ib_ideal3 = (B @ C) @ Va / g_tot
err3 = np.max(np.abs(Ib_net3 - Ib_ideal3)) / np.max(np.abs(Ib_ideal3))
print("I_b network      (nA):", np.round(Ib_net3 * 1e9, 4))
print("(1/g) B C Va     (nA):", np.round(Ib_ideal3 * 1e9, 4))
print(f"relative error (dominated by HRS leakage): {err3:.2e}")

# Extract the full effective matrix by driving unit vectors, compare to BC/g
M_net = np.zeros((N, N))
for i in range(N):
    e = np.zeros(N)
    e[i] = 1.0
    M_net[:, i], _ = solve_network(A_off, B, C, e, shunt_c=shunts)
M_target = (B @ C) / g_tot
print()
print("Extracted effective matrix vs target  (max |rel err| =",
      f"{np.max(np.abs(M_net - M_target)) / M_target.max():.2e})")

# --- figure ---------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
items = [(M_target * 1e6, "target  $BC/g_{tot}$  ($\\mu$S)"),
         (M_net * 1e6, "tri-grid (floating c-layer) ($\\mu$S)"),
         ((M_net - M_target) * 1e6, "difference ($\\mu$S)")]
for ax, (M, title) in zip(axes, items):
    im = ax.imshow(M, cmap="viridis" if "diff" not in title else "RdBu_r")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("a-line index")
    ax.set_ylabel("b-line index")
    fig.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle("One-shot analog matrix product on the tri-grid (N=5)", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_matrix_product.png", dpi=150, bbox_inches="tight")
print("\nsaved figure: trigrid_matrix_product.png")

# --- sensitivity teaser: variability amplification in product mode ---
print()
print("Variability check: 5% lognormal device noise on B and C")
trials = 200
errs_prod, errs_single = [], []
for _ in range(trials):
    nB = B * rng.lognormal(0, 0.05, (N, N))
    nC = C * rng.lognormal(0, 0.05, (N, N))
    Ib_n, _ = solve_network(A_off, nB, nC, Va, shunt_c=shunts)
    errs_prod.append(np.linalg.norm(Ib_n - Ib_net3) / np.linalg.norm(Ib_net3))
    errs_single.append(np.linalg.norm((nB - B) @ Va) / np.linalg.norm(B @ Va))
print(f"  median output error, product mode : {np.median(errs_prod)*100:.2f}%")
print(f"  median output error, single MVM   : {np.median(errs_single)*100:.2f}%")
