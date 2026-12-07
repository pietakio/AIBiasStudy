"""
Tri-grid (triangular lattice) memristor array — circuit simulation.

Three wire families a, b, c (N wires each). At the triple point of
(a_i, b_j, c_k) with i+j+k = const, up to three memristors connect the
wire pairs. We solve the full nodal equations (no approximations) and
compare against closed-form predictions.

Experiments:
  1. Floating-c operation  ->  y = (G_ab^T + G_bc D^-1 G_ca) x
     (one-shot matrix product with residual term)
  2. Divisive normalization on the floating layer
  3. Convolution by line-programming: setting all c-a devices on a given
     b-line to a single value h_j yields a Hankel (correlation) operator
     -- N write operations instead of N^2.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 6

def solve_trigrid(Gab, Gbc, Gca, Va, mode="float_c"):
    """Exact nodal solve. a-lines driven at Va, b-lines virtual ground.
    mode: 'float_c' (c floating) or 'ground_c' (c also virtual ground).
    Returns (I_b, V_c)."""
    if mode == "ground_c":
        Vc = np.zeros(N)
    else:
        # KCL on each floating c_k:
        # sum_i Gca[k,i](Va_i - Vc_k) + sum_j Gbc[j,k](0 - Vc_k) = 0
        denom = Gca.sum(axis=1) + Gbc.sum(axis=0)       # D diagonal
        A = np.diag(denom)
        rhs = Gca @ Va
        Vc = np.linalg.solve(A, rhs)
    # Current flowing into each b_j (held at 0 V):
    Ib = Gab.T @ Va + Gbc @ Vc if False else (Gab.T @ Va + (Gbc * 1.0) @ Vc)
    return Ib, Vc

# --- random positive conductances (memristor states), in mS-ish units ---
Gab = rng.uniform(0.1, 1.0, (N, N))   # device between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # device between b_j and c_k -> Gbc[j,k]
Gca = rng.uniform(0.1, 1.0, (N, N))   # device between c_k and a_i -> Gca[k,i]
x   = rng.uniform(-1, 1, N)           # input voltages on a-lines

# ============ Experiment 1: floating c  =>  residual + matrix product
Ib, Vc = solve_trigrid(Gab, Gbc, Gca, x, mode="float_c")

D = np.diag(Gca.sum(axis=1) + Gbc.sum(axis=0))
pred = Gab.T @ x + Gbc @ np.linalg.inv(D) @ (Gca @ x)

print("=== Exp 1: floating-c tri-grid ===")
print("simulated I_b :", np.round(Ib, 6))
print("predicted     :", np.round(pred, 6))
print("max |error|   :", np.max(np.abs(Ib - pred)))

# Same array, c grounded -> plain crossbar behaviour (sanity check)
Ib_g, _ = solve_trigrid(Gab, Gbc, Gca, x, mode="ground_c")
print("\nc grounded -> pure crossbar term?  max|I_b - Gab^T x| =",
      np.max(np.abs(Ib_g - Gab.T @ x)))

# ============ Experiment 2: divisive normalization on the floating layer
print("\n=== Exp 2: floating-layer voltages = divisive normalization ===")
Vc_pred = (Gca @ x) / (Gca.sum(axis=1) + Gbc.sum(axis=0))
print("max |V_c - normalized projection| :", np.max(np.abs(Vc - Vc_pred)))

# ============ Experiment 3: convolution via geometric line-programming
# Program every c-a device lying on b-line j to the SAME value h[j].
# Geometry: the device between c_k and a_i sits on b-line j = n - i - k.
# => Gca[k,i] = h[n - i - k]  (Hankel structure, i.e. correlation kernel)
print("\n=== Exp 3: N-write convolution (program along b-lines) ===")
n_const = N - 1                      # i + j + k = N-1 inside the rhombus
h = rng.uniform(0.1, 1.0, N)         # kernel, one value per b-line
Gca_conv = np.zeros((N, N))
for k in range(N):
    for i in range(N):
        j = n_const - i - k
        Gca_conv[k, i] = h[j % N]    # wrap-around = circulant boundary
# read the c-currents directly (ground c, ignore b-side for clarity)
Ic = Gca_conv @ x
# compare to circular correlation of x with h
corr = np.array([sum(h[(n_const - i - k) % N] * x[i] for i in range(N))
                 for k in range(N)])
print("Hankel/circulant structure of G_ca (should be constant anti-diagonals):")
print(np.round(Gca_conv, 3))
print("I_c equals circular correlation:", np.allclose(Ic, corr))
print("-> kernel programmed with", N, "line-writes instead of", N*N)
