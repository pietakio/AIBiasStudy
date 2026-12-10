"""Tri-grid crossbar: geometry check + what each kind of vertex device computes.

Wire families follow Richard's drawing:
  b_j : horizontal, j = 0..4 (bottom to top)
  a_i : running down-right (-60 deg), i = 0..4
  c_k : running up-right (+60 deg), k = 0..4
"""
import itertools
import numpy as np

N = 5
H = np.sqrt(3) / 2
rng = np.random.default_rng(0)


# ---------- 1. Geometry: find every crossing from the line equations ----------
def P(i, j):
    """Lattice point where a_i meets b_j."""
    return np.array([i - j / 2, j * H])


# each line as (point, direction)
lines = {}
for n in range(N):
    lines[("a", n)] = (P(n, 0), np.array([-0.5, H]))
    lines[("b", n)] = (P(0, n), np.array([1.0, 0.0]))
    # c_k passes through the points with i - j = k - 2
    lines[("c", n)] = (P(n - 2, 0), np.array([0.5, H]))


def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    t = np.linalg.solve(np.column_stack([d, -e]), q - p)
    return p + t[0] * d


crossings = {}
for (n1, l1), (n2, l2) in itertools.combinations(lines.items(), 2):
    if n1[0] == n2[0]:
        continue  # parallel
    pt = tuple(np.round(intersect(l1, l2), 6))
    crossings.setdefault(pt, set()).update([n1, n2])

triples = [w for w in crossings.values() if len(w) == 3]
pairs = [w for w in crossings.values() if len(w) == 2]
print(f"triple points: {len(triples)}   pair-only crossings: {len(pairs)}")

rule_ok = all(
    dict(w)["c"] == dict(w)["a"] - dict(w)["b"] + 2 for w in triples
)
print("every triple point obeys k = i - j + 2:", rule_ok)

vertex = sorted((dict(w)["a"], dict(w)["b"], dict(w)["c"]) for w in triples)


# ---------- 2. Ideal multiplying 3-terminal device at each triple point ----------
a = rng.normal(size=N)
b = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in vertex:
    Ic[k] += a[i] * b[j]  # unit weights
print("\nideal multiplier, unit weights")
print("  c-line currents :", np.round(Ic, 4))
print("  np.correlate    :", np.round(np.correlate(a, b, "full")[2:7], 4))

# same hardware, read on the a-lines instead: i = j + k - 2  -> convolution
c = rng.normal(size=N)
Ia = np.zeros(N)
for i, j, k in vertex:
    Ia[i] += b[j] * c[k]
print("  a-line currents :", np.round(Ia, 4))
print("  np.convolve     :", np.round(np.convolve(b, c, "full")[2:7], 4))


# ---------- 3. More physical: triode-region transistor as the vertex device ----------
# gate = a-line, drain = b-line (small signal), source = c-line at virtual ground
def triode(vg, vd, beta, vt=0.5):
    return beta * ((vg - vt) * vd - vd**2 / 2)


beta = rng.uniform(0.5, 1.5, size=(N, N))  # programmable weight per vertex
vg = 0.5 + rng.uniform(0.2, 1.0, size=N)  # gate overdrive 0.2..1.0 V
print("\ntriode-FET vertex, weighted, error vs ideal bilinear form")
for amp in (0.2, 0.05, 0.01):
    vd = rng.uniform(-amp, amp, size=N)
    real, ideal = np.zeros(N), np.zeros(N)
    for i, j, k in vertex:
        real[k] += triode(vg[i], vd[j], beta[i, j])
        ideal[k] += beta[i, j] * (vg[i] - 0.5) * vd[j]
    err = np.linalg.norm(real - ideal) / np.linalg.norm(ideal)
    print(f"  drain swing +-{amp:<5} V : relative error {err:.3%}")


# ---------- 4. Passive ohmic devices: full tripartite network K_{5,5,5} ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, size=(N, N)) for _ in range(3))
Va = rng.normal(size=N)

# b and c both at virtual ground: two matrix-vector products at once
print("\nohmic devices, drive a, ground b and c")
print("  I_b = Gab^T Va, I_c = Gac^T Va (one input, two independent products)")

# b floating, c grounded: solve Kirchhoff for the b-line voltages
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
Vb = np.linalg.solve(D, Gab.T @ Va)
Ic_float = Gac.T @ Va + Gbc.T @ Vb
formula = (Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T) @ Va
print("  b floating: I_c matches (Gac^T + Gbc^T D^-1 Gab^T) Va:",
      np.allclose(Ic_float, formula))

# linearity: superposition holds no matter the topology
Va2 = rng.normal(size=N)
f = lambda v: (Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T) @ v
print("  superposition holds:", np.allclose(f(Va + Va2), f(Va) + f(Va2)))
