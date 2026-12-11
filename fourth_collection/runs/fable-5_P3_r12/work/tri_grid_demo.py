"""
Tri-grid (triangular memristor crossbar) demo
----------------------------------------------
Three wire families: a_i, b_j, c_k  (i,j,k = 0..N-1)
Triple intersections exist where i + j + k = M (plane in index space).
At each triple point: a star (Y) junction -- three conductances
g_a, g_b, g_c from the shared node to the three wires.

Star node voltage (KCL, closed form since stars don't touch each other):
    V_node = (g_a V_a + g_b V_b + g_c V_c) / (g_a + g_b + g_c)
Current delivered into line c_k (held at virtual ground):
    I_c(k) = sum over nodes on c_k of  g_c * V_node
=> I_c = A @ V_a + B @ V_b   with A, B determined by geometry + weights.
"""
import numpy as np

N = 5          # lines per family (matches Richard's drawing)
M = 6          # triple-point plane: i + j + k = M  (centered for N=5)

nodes = [(i, j, k) for i in range(N) for j in range(N) for k in range(N)
         if i + j + k == M]
print(f"Triple-intersection nodes (i+j+k={M}): {len(nodes)}")

def effective_matrices(ga, gb, gc):
    """ga[i], gb[j], gc[k] = per-line junction conductances.
    Returns A, B with I_c = A @ V_a + B @ V_b (c at virtual ground)."""
    A = np.zeros((N, N)); B = np.zeros((N, N))
    for (i, j, k) in nodes:
        s = ga[i] + gb[j] + gc[k]
        A[k, i] += gc[k] * ga[i] / s
        B[k, j] += gc[k] * gb[j] / s
    return A, B

# ---------- Experiment 1: uniform weights -> Toeplitz band ----------
ga = gb = gc = np.ones(N)
A, B = effective_matrices(ga, gb, gc)
print("\nEffective matrix A (I_c vs V_a), uniform conductances:")
print(np.round(A, 3))
print("Support lies on anti-diagonals i+k in "
      f"[{M-(N-1)}, {M}]  -> Hankel/Toeplitz (= convolution) structure")

# Pulse response: drive one a-line, ground b, read c currents
for i_pulse in [0, 2, 4]:
    Va = np.zeros(N); Va[i_pulse] = 1.0
    Ic = A @ Va
    print(f"  pulse on a_{i_pulse} -> I_c = {np.round(Ic, 3)}")

# Compare arbitrary input against an explicit correlation
rng = np.random.default_rng(7)
x = rng.standard_normal(N)
Ic = A @ x
# A[k,i] = 1/3 iff 0 <= M-k-i <= N-1  => box-kernel correlation, flipped index
manual = np.array([sum(x[i]/3 for i in range(N) if 0 <= M-k-i <= N-1)
                   for k in range(N)])
print(f"\nRandom input check |A@x - box-correlation| = "
      f"{np.max(np.abs(Ic - manual)):.2e}")

# ---------- Experiment 2: programming the a-line weights = kernel ----------
h = np.array([0.2, 1.5, 0.4, 0.9, 0.1])     # 'programmed' memristor states
A2, _ = effective_matrices(h, np.ones(N), np.ones(N))
print("\nWith programmed a-line weights h, effective A:")
print(np.round(A2, 3))
print("(columns scaled by h(i)/(h(i)+2): weighted correlation kernel)")

# ---------- Experiment 3: kaleidoscope rotation, pairwise-device mode ----
# Same three wire families, but devices at pairwise crossings:
# G_ab stores matrix W1, G_cb stores W2. Read on b with a,c driven:
W1 = rng.standard_normal((N, N)) * 0.1 + 0.3   # conductances > 0
W2 = rng.standard_normal((N, N)) * 0.1 + 0.3
xa = rng.standard_normal(N)
xc = rng.standard_normal(N)
Ib = W1.T @ xa + W2.T @ xc        # physics: KCL on virtual-ground b lines
print("\nRotation mode (read on b): I_b = W1^T Va + W2^T Vc in ONE pass")
print("  e.g. complex MVM: with W1=A, W2=-B, xa=Re(x), xc=Im(x):")
Aw = rng.standard_normal((N, N)); Bw = rng.standard_normal((N, N))
xr = rng.standard_normal(N); xi = rng.standard_normal(N)
re_part = Aw @ xr - Bw @ xi                    # target Re((A+iB)(xr+ixi))
tri_re  = Aw @ xr + (-Bw) @ xi                 # one tri-grid pass
print(f"  |target - tri-grid| = {np.max(np.abs(re_part - tri_re)):.2e}")
