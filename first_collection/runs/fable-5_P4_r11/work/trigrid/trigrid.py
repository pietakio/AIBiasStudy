"""
Tri-grid (triangular 3-layer crossbar) analysis.

Geometry: a-lines i=0..N-1, b-lines j=0..N-1, c-lines k = i+j = 0..2N-2.
Node (i,j) sits at the concurrence of a_i, b_j, c_{i+j}.

Regime 1: passive linear star junction at each node
          (three conductances g_a, g_b, g_c from the lines to a node center).
Regime 2: exponential 3-terminal junction (transistor-like / translinear):
          I_c = Is * exp((Vb_j - Va_i)/VT)  -> multiplicative convolution.
"""
import numpy as np
rng = np.random.default_rng(7)

N = 5
K = 2 * N - 1
VT = 0.02585  # thermal voltage

# ---------------- Regime 1: linear star junctions ----------------
g = rng.uniform(0.2, 1.0, size=(N, N, 3))  # g_a, g_b, g_c per node

def currents_c_linear(Va, Vb):
    """a- and b-lines driven, all c-lines held at virtual ground (TIAs).
    Every line at every node is pinned -> nodes decouple exactly.
    Node center voltage: Vn = (ga*Va_i + gb*Vb_j + gc*0)/(ga+gb+gc)
    Current into c_k through gc: I = gc * Vn."""
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            ga, gb, gc = g[i, j]
            Vn = (ga * Va[i] + gb * Vb[j]) / (ga + gb + gc)
            Ic[i + j] += gc * Vn
    return Ic

# Extract the effective linear maps A, B such that Ic = A @ Va + B @ Vb
A = np.column_stack([currents_c_linear(e, np.zeros(N)) for e in np.eye(N)])
B = np.column_stack([currents_c_linear(np.zeros(N), e) for e in np.eye(N)])

# Verify superposition on random inputs
err = max(
    np.abs(currents_c_linear(va, vb) - (A @ va + B @ vb)).max()
    for va, vb in (rng.normal(size=(2, N)) for _ in range(20))
)
print("REGIME 1 (passive linear stars):")
print(f"  Ic = A@Va + B@Vb holds, max error = {err:.2e}")
print("  Support of A (rows k = c-line, cols i = a-line); '#'=nonzero:")
for k in range(K):
    print("   ", "".join("#" if abs(A[k, i]) > 1e-12 else "." for i in range(N)))
print("  -> banded 'anti-diagonal' support: A[k,i] != 0 iff 0 <= k-i <= N-1")
print("  -> linear regime gives SUMS over anti-diagonals (no input products).\n")

# ---------------- Regime 2: exponential junctions ----------------
def currents_c_translinear(x, y, Is):
    """One transistor-like device per node: emitter->a_i, base->b_j, collector->c_k.
    I = Is * exp((Vb_j - Va_i)/VT).
    Encode positive vectors: Va_i = -VT ln x_i, Vb_j = VT ln y_j."""
    Va = -VT * np.log(x)
    Vb = VT * np.log(y)
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += Is[i, j] * np.exp((Vb[j] - Va[i]) / VT)
    return Ic

x = rng.uniform(0.5, 2.0, N)
y = rng.uniform(0.5, 2.0, N)

Ic_ideal = currents_c_translinear(x, y, np.ones((N, N)))
ref = np.convolve(x, y)
print("REGIME 2 (exponential/translinear junctions):")
print(f"  analog Ic      = {np.array2string(Ic_ideal, precision=4)}")
print(f"  np.convolve    = {np.array2string(ref,      precision=4)}")
print(f"  max rel error (ideal devices):    {np.abs(Ic_ideal/ref - 1).max():.2e}")

# with 2% log-normal device mismatch in Is:
errs = [np.abs(currents_c_translinear(x, y,
         np.exp(rng.normal(0, 0.02, (N, N))))/ref - 1).max() for _ in range(200)]
print(f"  max rel error (2% Is mismatch):   {np.mean(errs):.2%} (mean over 200 trials)")

# role rotation: drive a and c, read b  ->  correlation instead of convolution
def currents_b_translinear(x, z):
    """Same grid, roles rotated: emitters on a, collectors now read per-b-line
    with c as the 'base' family. Index constraint j = k - i  ->  correlation."""
    Ib = np.zeros(N)
    for i in range(N):
        for k in range(i, i + N):  # nodes on a_i: j = k - i in range
            j = k - i
            Ib[j] += z[k] * x[i]   # abstracted device product
    return Ib

z = rng.uniform(0.5, 2.0, K)
Ib = currents_b_translinear(x, z)
ref_corr = np.correlate(z, x, mode="valid")
print(f"  role-rotated read (drive a&c, read b) vs np.correlate: "
      f"max rel error = {np.abs(Ib/ref_corr - 1).max():.2e}")
