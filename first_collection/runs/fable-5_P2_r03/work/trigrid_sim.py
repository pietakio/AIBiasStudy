"""
Tri-grid (three-wire-family) resistive network: operating-mode analysis.

Geometry abstraction of the sketch:
  - Three families of wires: A-lines a_0..a_{n-1}, B-lines b_0..b_{n-1},
    C-lines c_0..c_{n-1} (the three directions of a triangular grid).
  - Programmable conductances (memristors) may sit at pairwise crossings:
      G_ab[i,j] between a_i and b_j
      G_bc[j,k] between b_j and c_k
      G_ac[i,k] between a_i and c_k
  - At "triple points" of a true triangular arrangement, the three lines
    through a node satisfy i + j + k = n-1.

We solve the exact nodal (Kirchhoff) equations with modified nodal analysis
and compare against closed-form predictions for each operating mode.
"""

import numpy as np

rng = np.random.default_rng(7)
n = 5
N = 3 * n   # node count: wires are equipotential rails -> one node per wire

A = lambda i: i
B = lambda j: n + j
C = lambda k: 2 * n + k


def laplacian(devices):
    L = np.zeros((N, N))
    for p, q, g in devices:
        L[p, p] += g
        L[q, q] += g
        L[p, q] -= g
        L[q, p] -= g
    return L


def solve(L, fixed):
    """fixed: dict node -> clamped potential. Returns full potential vector."""
    v = np.zeros(N)
    f_idx = sorted(fixed)
    for node, val in fixed.items():
        v[node] = val
    free = [p for p in range(N) if p not in fixed]
    if free:
        v[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, f_idx)] @ v[f_idx])
    return v


def branch_current_into(node_set_currents, devices, v, target):
    """Sum of branch currents flowing INTO node `target` from the network."""
    I = 0.0
    for p, q, g in devices:
        if p == target:
            I += g * (v[q] - v[p])
        elif q == target:
            I += g * (v[p] - v[q])
    return -(-I)  # current delivered into the clamp at `target` is -I_into...


def current_into_clamp(devices, v, target):
    """Current flowing from the network into the virtual-ground/clamp at node."""
    I = 0.0
    for p, q, g in devices:
        if p == target:
            I += g * (v[q] - v[p])
        elif q == target:
            I += g * (v[p] - v[q])
    return I


G_ab = rng.uniform(0.1, 1.0, (n, n))
G_bc = rng.uniform(0.1, 1.0, (n, n))
G_ac = rng.uniform(0.1, 1.0, (n, n))

x = rng.uniform(-1, 1, n)   # drive on A-lines
z = rng.uniform(-1, 1, n)   # drive on C-lines

dev_all = (
    [(A(i), B(j), G_ab[i, j]) for i in range(n) for j in range(n)] +
    [(B(j), C(k), G_bc[j, k]) for j in range(n) for k in range(n)] +
    [(A(i), C(k), G_ac[i, k]) for i in range(n) for k in range(n)]
)

print("=" * 72)
print("MODE 1 - dual broadcast: drive A, virtual-ground B and C, read both")
print("=" * 72)
L = laplacian(dev_all)
fixed = {A(i): x[i] for i in range(n)}
fixed.update({B(j): 0.0 for j in range(n)})
fixed.update({C(k): 0.0 for k in range(n)})
v = solve(L, fixed)
I_B = np.array([current_into_clamp(dev_all, v, B(j)) for j in range(n)])
I_C = np.array([current_into_clamp(dev_all, v, C(k)) for k in range(n)])
print("max |I_B - G_ab^T x| :", np.max(np.abs(I_B - G_ab.T @ x)))
print("max |I_C - G_ac^T x| :", np.max(np.abs(I_C - G_ac.T @ x)))

print()
print("=" * 72)
print("MODE 2 - fused multiply-add: drive A and C, read B at virtual ground")
print("        I_B = G_ab^T x + G_bc z  (two MVMs summed in one shot)")
print("=" * 72)
fixed = {A(i): x[i] for i in range(n)}
fixed.update({C(k): z[k] for k in range(n)})
fixed.update({B(j): 0.0 for j in range(n)})
v = solve(L, fixed)
I_B = np.array([current_into_clamp(dev_all, v, B(j)) for j in range(n)])
pred = G_ab.T @ x + G_bc @ z
print("max |I_B - (G_ab^T x + G_bc z)| :", np.max(np.abs(I_B - pred)))

print()
print("=" * 72)
print("MODE 3 - floating middle layer: drive A, float B, read C")
print("        one-shot two-matrix product with diagonal loading:")
print("        I_C = G_bc^T D^{-1} G_ab^T x,  D = diag(colsum G_ab + rowsum G_bc)")
print("=" * 72)
# program the direct A-C devices to 'off' (high resistance) for this mode
dev_nc = (
    [(A(i), B(j), G_ab[i, j]) for i in range(n) for j in range(n)] +
    [(B(j), C(k), G_bc[j, k]) for j in range(n) for k in range(n)]
)
L2 = laplacian(dev_nc)
fixed = {A(i): x[i] for i in range(n)}
fixed.update({C(k): 0.0 for k in range(n)})          # B-lines left floating
v = solve(L2, fixed)
I_C = np.array([current_into_clamp(dev_nc, v, C(k)) for k in range(n)])

D = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
pred = G_bc.T @ np.linalg.solve(D, G_ab.T @ x)
ideal = G_bc.T @ (G_ab.T @ x)                        # un-normalized product
print("max |I_C - G_bc^T D^-1 G_ab^T x| :", np.max(np.abs(I_C - pred)))
print("rel. deviation from ideal W2 W1 x (loading effect):",
      np.linalg.norm(I_C - ideal) / np.linalg.norm(ideal))
# compensation: fold D into the programmed second matrix
G_bc_comp = np.linalg.solve(D, G_bc * np.max(D))     # rescaled, then renormalize
dev_c = (
    [(A(i), B(j), G_ab[i, j]) for i in range(n) for j in range(n)] +
    [(B(j), C(k), G_bc_comp[j, k]) for j in range(n) for k in range(n)]
)
# note: compensation changes D itself -> must solve self-consistently; show
# instead the exact digital rescale of the measured output:
I_C_rescaled = I_C  # already equals G_bc^T D^-1 G_ab^T x
recovered = (G_bc.T @ (D @ np.linalg.solve(G_bc.T, I_C_rescaled))
             if n == n else None)
print("(normalization D is known from programmed conductances ->",
      "correctable digitally or by pre-scaling W2 <- W2 D)")

print()
print("=" * 72)
print("MODE 4 - triple-point geometry: devices only where i+j+k = n-1,")
print("        conductance depends only on the shared b-line index j")
print("        => Hankel coupling  => analog convolution with O(n) parameters")
print("=" * 72)
f = rng.uniform(0.1, 1.0, n)        # kernel, programmed per b-line 'rail'
dev_h = [(A(i), C(k), f[n - 1 - i - k])
         for i in range(n) for k in range(n) if i + k <= n - 1]
Lh = laplacian(dev_h)
fixed = {A(i): x[i] for i in range(n)}
fixed.update({C(k): 0.0 for k in range(n)})
fixed.update({B(j): 0.0 for j in range(n)})   # b-lines grounded in this mode
vh = solve(Lh, fixed)
I_Ch = np.array([current_into_clamp(dev_h, vh, C(k)) for k in range(n)])
conv = np.convolve(f, x)
pred = conv[n - 1 - np.arange(n)]   # y_k = (f * x)[n-1-k]
print("max |I_C - conv(f,x) read-out| :", np.max(np.abs(I_Ch - pred)))
print("I_C          :", np.round(I_Ch, 6))
print("np.convolve  :", np.round(pred, 6))
