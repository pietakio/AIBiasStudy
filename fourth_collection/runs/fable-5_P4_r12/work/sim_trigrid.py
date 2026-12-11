"""
Tri-grid (three-line-family) resistive network: what does it compute?

Geometry: triangular lattice. Node (i,j) is the intersection of
  a-line i  (direction e2),
  b-line j  (direction e1),
  c-line k  (direction e2 - e1),  and crucially  k = i + j.
That incidence constraint is forced by planar geometry and is the whole story.

Convention in all modes below: driven lines are ideal voltage sources,
read lines are held at virtual ground (TIA readout), so every line's
potential is pinned -> no sneak paths, currents superpose exactly.
Wires treated as ideal (same idealization as standard crossbar analyses).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # matches Richard's 5-5-5 drawing

x = rng.normal(size=N)      # signal on a-lines
h = rng.normal(size=N)      # kernel, programmed along b-lines: G[i,j] = h[j]
e = rng.normal(size=2*N-1)  # "error" signal injected on c-lines (backward pass)

print("=" * 64)
print("MODE 1 — forward: drive a-lines with x, read c-line currents")
print("  Device at node (i,j): conductance G[i,j]=h[j] between a_i, c_{i+j}")
y = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        y[i + j] += h[j] * x[i]          # physics: I_c += G * V_a
ref = np.convolve(x, h)
print(f"  I_c == convolve(x,h)?  max err = {np.abs(y-ref).max():.2e}",
      "PASS" if np.allclose(y, ref) else "FAIL")

print("=" * 64)
print("MODE 2 — backward: drive c-lines with e, read a-line currents")
Ia = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ia[i] += h[j] * e[i + j]         # same devices, roles rotated
# adjoint check: conv matrix C[k,i] = h[k-i]; backward should give C^T e
C = np.zeros((2*N - 1, N))
for i in range(N):
    for j in range(N):
        C[i + j, i] = h[j]
ref = C.T @ e                            # = correlation of e with h
print(f"  I_a == C^T e (correlation)?  max err = {np.abs(Ia-ref).max():.2e}",
      "PASS" if np.allclose(Ia, ref) else "FAIL")

print("=" * 64)
print("MODE 3 — local learning: pulse coincidence on a (ampl~x_i) and c (~e_k)")
print("  Device (i,j) sees only its own lines; update dG_ij ~ x_i * e_{i+j}")
dG = np.array([[x[i] * e[i + j] for j in range(N)] for i in range(N)])
# true gradient of L wrt kernel h_j for y=conv(x,h): dL/dh_j = sum_i x_i e_{i+j}
grad_h = np.array([sum(x[i] * e[i + j] for i in range(N)) for j in range(N)])
print(f"  sum_i dG[i,j] == dL/dh_j?  max err = "
      f"{np.abs(dG.sum(axis=0)-grad_h).max():.2e}",
      "PASS" if np.allclose(dG.sum(axis=0), grad_h) else "FAIL")

print("=" * 64)
print("MODE 4 — cyclic closure (5-5-5 like the drawing): k = (i+j) mod N")
yc = np.zeros(N)
for i in range(N):
    for j in range(N):
        yc[(i + j) % N] += h[j] * x[i]
ref = np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(h)))
print(f"  I_c == circular conv (DFT product)?  max err = "
      f"{np.abs(yc-ref).max():.2e}",
      "PASS" if np.allclose(yc, ref) else "FAIL")

print("=" * 64)
print("MODE 5 — gated/bilinear: 3-terminal device, b-line gates conductance")
print("  g(i,j) = x-independent cell * V_b[j]; drive a with x, gate b with v")
v = rng.normal(size=N)                   # live kernel as *voltages*, not states
z = np.zeros(2*N - 1)
for i in range(N):
    for j in range(N):
        z[i + j] += x[i] * v[j]          # I ~ G(V_gate) * V_a
ref = np.polymul(x, v)
print(f"  I_c == polymul(x,v)?  max err = {np.abs(z-ref).max():.2e}",
      "PASS" if np.allclose(z, ref) else "FAIL")

print("=" * 64)
print("MODE 6 — feedback/relaxation: Toeplitz solve (deconvolution)")
Ccirc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        Ccirc[(i + j) % N, i] += h[j]
y_meas = Ccirc @ x
x_rec = np.linalg.solve(Ccirc, y_meas)   # what op-amp feedback relaxes to
print(f"  recovered x from blurred y?  max err = "
      f"{np.abs(x_rec-x).max():.2e}",
      "PASS" if np.allclose(x_rec, x) else "FAIL")
print("  (condition number of this kernel's circulant:",
      f"{np.linalg.cond(Ccirc):.2f})")
