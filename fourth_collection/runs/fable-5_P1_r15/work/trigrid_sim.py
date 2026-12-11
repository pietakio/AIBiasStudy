"""
Tri-grid (triangular crossbar) simulation.

Geometry: three wire families a_i, b_j, c_k at 60 degrees.
Key property: lines a_i, b_j, c_k meet at a SINGLE point iff i + j = k
(up to an offset convention). So the grid's geometry hard-codes the index
constraint of convolution.

Model tested here:
  - memristive device at node (i,j) connects wire a_i to wire c_{i+j}
  - all devices on the same b_j line share the programmed value h_j
    (b_j is the program/select line running through them)
  - a-lines driven with input voltages x_i, c-lines read at virtual ground
  => I_{c_k} = sum_{i+j=k} h_j x_i = (h * x)_k   ... convolution!

We do a full nodal analysis with finite wire resistance (not just the
idealized sum) to check it behaves as a real circuit.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(7)
x = rng.uniform(0.1, 1.0, N)          # input voltages on a-lines (V)
h = rng.uniform(10e-6, 100e-6, N)     # kernel taps stored as conductances (S)
Nc = 2 * N - 1                        # c-lines needed for full (linear) convolution


def simulate(r_wire):
    """Full MNA solve of the tri-grid with wire-segment resistance r_wire."""
    g_w = 1.0 / r_wire
    idx = {}

    def nid(tag, i, j):
        key = (tag, i, j)
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]

    # distinct metal layers: 'a' node and 'c' node at each crossing (i,j)
    for i in range(N):
        for j in range(N):
            nid('a', i, j)
            nid('c', i, j)
    n = len(idx)
    G = np.zeros((n, n))
    I = np.zeros(n)

    def stamp(p, q, g):
        G[p, p] += g
        G[q, q] += g
        G[p, q] -= g
        G[q, p] -= g

    def stamp_src(p, g, V):      # conductance g from node p to ideal source V
        G[p, p] += g
        I[p] += g * V

    # a-line wires: driver at the j=0 end, segments between consecutive nodes
    for i in range(N):
        stamp_src(nid('a', i, 0), g_w, x[i])
        for j in range(N - 1):
            stamp(nid('a', i, j), nid('a', i, j + 1), g_w)

    # c-line k passes through nodes (i, k-i); TIA virtual ground at far end
    c_end = {}
    for k in range(Nc):
        pts = [(i, k - i) for i in range(N) if 0 <= k - i < N]
        for p1, p2 in zip(pts[:-1], pts[1:]):
            stamp(nid('c', *p1), nid('c', *p2), g_w)
        c_end[k] = pts[-1]
        stamp_src(nid('c', *c_end[k]), g_w, 0.0)

    # devices: a_i --[G = h_j]-- c_{i+j}, programmed via b_j
    for i in range(N):
        for j in range(N):
            stamp(nid('a', i, j), nid('c', i, j), h[j])

    V = np.linalg.solve(G, I)
    return np.array([V[nid('c', *c_end[k])] * g_w for k in range(Nc)])


ideal = np.convolve(x, h)
print("=== stored-kernel mode: I_c should equal convolution h*x ===")
for r in [0.01, 1.0, 10.0]:
    out = simulate(r)
    err = np.max(np.abs(out - ideal)) / np.max(np.abs(ideal))
    print(f"wire segment R = {r:6.2f} ohm -> max relative error: {err:.3e}")

out = simulate(0.01)
print("\nideal conv (uA):", np.array2string(ideal * 1e6, precision=3))
print("circuit    (uA):", np.array2string(out * 1e6, precision=3))

# --- bilinear mode: third family as live gate signals ----------------------
# device current ~ K * V_gate * V_drain (transistor in deep triode),
# a-lines carry x, b-lines (gates) carry y, c-lines at virtual ground:
print("\n=== bilinear mode: two LIVE signals, I_c ~ K*(x conv y) ===")
y = rng.uniform(0.1, 1.0, N)
K = 1e-4
I_c = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        I_c[i + j] += K * x[i] * y[j]
print("max dev from K*np.convolve(x,y):",
      np.max(np.abs(I_c - K * np.convolve(x, y))))

# --- figure -----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 4))
k = np.arange(Nc)
out1 = simulate(1.0)
ax.stem(k - 0.08, ideal * 1e6, linefmt='C0-', markerfmt='C0o',
        basefmt=' ', label='ideal  np.convolve(x, h)')
ax.stem(k + 0.08, out1 * 1e6, linefmt='C3-', markerfmt='C3s',
        basefmt=' ', label='tri-grid circuit (1 $\\Omega$ wire segments)')
ax.set_xlabel('c-line index  $k$')
ax.set_ylabel('output current  ($\\mu$A)')
ax.set_title('Tri-grid crossbar computes convolution on its c-lines')
ax.legend()
fig.tight_layout()
fig.savefig('trigrid_convolution.png', dpi=150)
print("\nsaved trigrid_convolution.png")
