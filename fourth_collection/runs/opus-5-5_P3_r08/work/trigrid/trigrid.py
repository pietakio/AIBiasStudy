import numpy as np
rng = np.random.default_rng(0)

def nodes(n, S):
    """Triangular-lattice nodes: lines a_i, b_j, c_k (0..n-1) all meet where i+j+k=S."""
    return [(i, j, S-i-j) for i in range(n) for j in range(n) if 0 <= S-i-j < n]

n = 5
for S, name in [(n-1+(n-1)//2, "hexagon-ish"), ]:
    pass
hexS = (3*(n-1))//2          # centred slice of the cube -> hexagon
P = nodes(n, hexS)
print(f"n={n} lines per family, S={hexS}: {len(P)} triple-junctions (vs n^3={n**3} for a 'true' 3-tensor)")

# ---------- Model 1: passive Y-junction memristors (three resistors to a floating centre) ----------
Ga, Gb, Gc = (rng.uniform(1e-5, 1e-4, len(P)) for _ in range(3))
def passive(Va, Vb=None, Vc=None):
    Vb = np.zeros(n) if Vb is None else Vb; Vc = np.zeros(n) if Vc is None else Vc
    Ib, Ic = np.zeros(n), np.zeros(n)
    for p, (i, j, k) in enumerate(P):
        Vn = (Ga[p]*Va[i] + Gb[p]*Vb[j] + Gc[p]*Vc[k]) / (Ga[p]+Gb[p]+Gc[p])
        Ib[j] += Gb[p]*(Vn - Vb[j]); Ic[k] += Gc[p]*(Vn - Vc[k])
    return Ib, Ic
x1, x2 = rng.normal(size=n), rng.normal(size=n)
lin = np.allclose(np.r_[passive(x1+x2)], np.r_[passive(x1)] + np.r_[passive(x2)])
print("Passive Y-grid obeys superposition (purely linear):", lin)

# ---------- Model 2: multiplicative junction (transistor-like: I = w * Va * Vb, into c) ----------
def mult(Va, Vb, w):
    Ic = np.zeros(n)
    for p, (i, j, k) in enumerate(P):
        Ic[k] += w[p]*Va[i]*Vb[j]
    return Ic
x, h = rng.normal(size=n), rng.normal(size=n)
Ic = mult(x, h, np.ones(len(P)))
full = np.convolve(x, h)                  # length 2n-1
k = np.arange(n); want = full[hexS - k]   # c_k collects i+j = S-k
print("Uniform-weight hex grid  ==  middle ('same'-mode) slice of convolution:", np.allclose(Ic, want))
print("  i.e. c-line outputs cover conv indices", sorted(hexS-k))

# Full symmetry: trilinear form sum x_i y_j z_k over i+j+k=S -- read out ANY family
def readout(fam, u, v):
    out = np.zeros(n)
    for (i, j, k) in P:
        idx = (i, j, k); others = [idx[f] for f in range(3) if f != fam]
        out[idx[fam]] += u[others[0]]*v[others[1]]
    return out
y, z = rng.normal(size=n), rng.normal(size=n)
T = sum(x[i]*y[j]*z[k] for i, j, k in P)
print("Same trilinear scalar from all three rotations:",
      np.allclose([readout(0, y, z) @ x, readout(1, x, z) @ y, readout(2, x, y) @ z], T))
