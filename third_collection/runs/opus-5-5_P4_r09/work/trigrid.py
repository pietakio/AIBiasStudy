"""
Tri-grid analysis for Rachel's hexagonal three-family crossbar sketch.

Lines: a0..a4 (red, down-right), b0..b4 (yellow, horizontal), c0..c4 (green, up-right).
Node labels R_ij from the drawing use (a-index i, b-index j). Reading which green
line passes through which labelled node gives c-index k = i - j + 2.
"""
import numpy as np

N = 5
# --- 1. Reconstruct the lattice from the drawing's labels -------------------
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple-intersection nodes inside hexagon: {len(nodes)}")
rows = {j: sorted(i for i, jj, _ in nodes if jj == j) for j in range(N)}
for j in reversed(range(N)):
    print(f"  b{j}: a-indices {rows[j]}")
missing = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print(f"a-b crossings outside hexagon (no c line): {missing}")

# --- 2. Multiplicative cells: node current = w * (input1) * (input2) --------
rng = np.random.default_rng(0)
x, y, z = rng.normal(size=(3, N))  # voltages on a, b, c families

def read(out_family, w=None):
    """Current collected on each line of out_family; other two families are inputs."""
    w = w or {n: 1.0 for n in nodes}
    V = {"a": x, "b": y, "c": z}
    idx = {"a": 0, "b": 1, "c": 2}
    ins = [f for f in "abc" if f != out_family]
    out = np.zeros(N)
    for n in nodes:
        out[n[idx[out_family]]] += w[n] * V[ins[0]][n[idx[ins[0]]]] * V[ins[1]][n[idx[ins[1]]]]
    return out

full_bc = np.convolve(y, z)              # length 9
print("\nRead a-lines (b,c are inputs):")
print("  tri-grid           ", np.round(read("a"), 4))
print("  np.convolve 'same' ", np.round(np.convolve(y, z, "same"), 4))

print("Read c-lines (a,b are inputs):")
print("  tri-grid           ", np.round(read("c"), 4))
print("  correlate(x,y,'same')", np.round(np.correlate(x, y, "same"), 4))

print("Read b-lines (a,c are inputs):")
print("  tri-grid           ", np.round(read("b"), 4))
print("  correlate(x,z,'same')", np.round(np.correlate(x, z, "same"), 4))

# --- 3. Training a conv layer = the same trilinear form, three read-outs ----
# T(x,y,z) = sum over nodes x_i y_j z_k.  dT/dx = read('a'), dT/dy = read('b'), dT/dz = read('c')
T = sum(x[i] * y[j] * z[k] for i, j, k in nodes)
print(f"\nTrilinear form T = {T:.4f};  x·read('a') = {x @ read('a'):.4f}  "
      f"y·read('b') = {y @ read('b'):.4f}  z·read('c') = {z @ read('c'):.4f}")

# --- 4. Passive two-terminal version is just a linear operator --------------
# Delta of memristors at each node (a-b, b-c, c-a). Clamp all 15 lines, read all currents.
G = {pair: rng.uniform(0.1, 1, len(nodes)) for pair in ["ab", "bc", "ca"]}
L = np.zeros((3 * N, 3 * N))
off = {"a": 0, "b": N, "c": 2 * N}
for m, n in enumerate(nodes):
    lines = {"a": n[0], "b": n[1], "c": n[2]}
    for p, g in G.items():
        u, v = off[p[0]] + lines[p[0]], off[p[1]] + lines[p[1]]
        L[u, u] += g[m]; L[v, v] += g[m]; L[u, v] -= g[m]; L[v, u] -= g[m]
V = rng.normal(size=3 * N)
print(f"\nPassive tri-grid: I = L V, L is a {L.shape} symmetric Laplacian "
      f"(linear in V: {np.allclose(L @ (2 * V), 2 * (L @ V))})")

# --- 5. Realistic multiplier cell: transistor in triode ---------------------
# I_DS = beta*[(V_G - V_T) V_DS - V_DS^2/2]; gate on b, drain on a, source on c (virtual ground)
def triode_read_c(xa, yb, beta=1.0, VT=0.0):
    out = np.zeros(N)
    for i, j, k in nodes:
        out[k] += beta * ((yb[j] - VT) * xa[i] - xa[i] ** 2 / 2)
    return out
xa, yb = 0.05 * x, 0.5 * y + 1.0   # small drain signal, gate biased above threshold
# differential trick: (I(+x) - I(-x))/2 cancels the V_DS^2 term exactly
diff = (triode_read_c(xa, yb) - triode_read_c(-xa, yb)) / 2
ideal = np.correlate(xa, yb, "same")
print(f"Triode cell, differential read vs ideal correlation: max err = "
      f"{np.max(np.abs(diff - ideal)):.2e}")
