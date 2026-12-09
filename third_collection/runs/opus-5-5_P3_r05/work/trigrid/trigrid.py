import numpy as np
L = 5  # lines per family; hexagon side n=3
# vertex (i,j) sits on a_i, b_j, c_k with k = i - j + 2 (read off the sketch: c0 passes R02,R13,R24)
verts = [(i, j, i - j + 2) for i in range(L) for j in range(L) if 0 <= i - j + 2 < L]
print("triple-junction vertices:", len(verts), "(expected (3L^2+1)/4 =", (3*L*L+1)//4, ")")

rng = np.random.default_rng(0)
x = rng.normal(size=L)   # voltages on a-lines
z = rng.normal(size=L)   # voltages on c-lines (gate)
w = rng.normal(size=L)   # voltages on b-lines (gate, config 2)

# Config 1: c = gate, a -> b. Uniform devices, I = (Vc) * Va into virtual-ground b-lines
y_b = np.zeros(L)
for i, j, k in verts: y_b[j] += z[k] * x[i]
# y_j = sum_d z[d+2] x[j+d]  -> correlation of x with kernel z, 'same' mode
ref1 = np.array([sum(z[d+2]*x[j+d] for d in range(-2, 3) if 0 <= j+d < L) for j in range(L)])
print("config1 (dynamic-kernel correlation) matches:", np.allclose(y_b, ref1))
print("  numpy check:", np.allclose(y_b, np.correlate(x, z, 'same')))

# Config 2: b = gate, a -> c. Output current on c_k = sum over diagonal of w_j x_i
y_c = np.zeros(L)
for i, j, k in verts: y_c[k] += w[j] * x[i]
ref2 = np.array([sum(x[i]*w[i-(k-2)] for i in range(L) if 0 <= i-(k-2) < L) for k in range(L)])
print("config2 (live x-vs-w cross-correlation by lag) matches:", np.allclose(y_c, ref2))
print("  numpy check:", np.allclose(y_c, np.correlate(x, w, 'same')))

# Passive check: delta junction of plain conductances is linear -> superposition holds
G = {v: rng.uniform(0.1, 1, 3) for v in verts}  # (g_ab, g_bc, g_ac)
def passive(xa, zc):
    out = np.zeros(L)
    for (i, j, k) in verts: out[j] += G[(i,j,k)][0]*xa[i] + G[(i,j,k)][1]*zc[k]
    return out
x2, z2 = rng.normal(size=L), rng.normal(size=L)
print("passive tri-grid is linear (no x*z products):",
      np.allclose(passive(x+x2, z+z2), passive(x, z) + passive(x2, z2)))

# Triode-MOSFET realism: I = k[(Vg-Vt)Vds - Vds^2/2]; differential pair cancels the Vds^2 term
def triode(vg, vds, vt=0.5): return (vg - vt)*vds - vds**2/2
vb, s = 1.0, 0.1
for name, f in [("single-ended", lambda g, d: triode(vb+s*g, s*d) - triode(vb, s*d)),
                ("differential", lambda g, d: (triode(vb+s*g, s*d) - triode(vb+s*g, -s*d))/2
                                             - (triode(vb, s*d) - triode(vb, -s*d))/2)]:
    yy = np.zeros(L)
    for i, j, k in verts: yy[j] += f(z[k], x[i])
    print(f"  triode {name} rel. error vs ideal: {np.linalg.norm(yy/s**2 - ref1)/np.linalg.norm(ref1):.2e}")
