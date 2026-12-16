import numpy as np
n = 5
# Index map read off the sketch: R_ij sits on a-line i, b-line j; c-line k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("nodes:", len(nodes))
for fam, idx in (("a",0),("b",1),("c",2)):
    print(f"devices per {fam}-line:", [sum(1 for nd in nodes if nd[idx]==m) for m in range(n)])

rng = np.random.default_rng(1)

# ---------- Model 1: passive "Y" node (3 memristors into a shared internal node) ----------
g = rng.uniform(0.1, 1.0, (len(nodes), 3))   # conductances to a-, b-, c-line
def passive(Va, Vb, Vc):
    """lines driven/held at given voltages; return currents flowing into each line"""
    V = (Va, Vb, Vc)
    I = [np.zeros(n) for _ in range(3)]
    for (nd, gg) in zip(nodes, g):
        Vline = np.array([V[f][nd[f]] for f in range(3)])
        Vn = gg @ Vline / gg.sum()                # internal node voltage (KCL)
        for f in range(3):
            I[f][nd[f]] += gg[f] * (Vn - Vline[f])
    return I
x, y = rng.normal(size=n), rng.normal(size=n)
z = np.zeros(n)
lhs = passive(x, y, z)[2]
rhs = passive(x, z, z)[2] + passive(z, y, z)[2]
print("\npassive Y: superposition error on c-currents:", np.abs(lhs - rhs).max())

# ---------- Model 2: gated node (memtransistor: a->b channel, gate on c-line) ----------
# channel conductance G = w_ij * (g0 + g1*Vc)   ;  b-lines held at virtual ground
def gated(Va, Vc, w, g0=0.0, g1=1.0):
    Ib = np.zeros(n)
    for (i, j, k), wij in zip(nodes, w):
        Ib[j] += wij * (g0 + g1 * Vc[k]) * Va[i]
    return Ib
w = np.ones(len(nodes))
Ib = gated(x, y, w)
# expected: Ib[j] = sum_i x_i * y_{i-j+2}  -> a cross-correlation of x and y
ref = np.array([sum(x[i]*y[i-j+2] for i in range(n) if 0<=i-j+2<n) for j in range(n)])
full = np.correlate(y, x, mode='full')     # length 2n-1, lags -(n-1)..(n-1)
print("\ngated, inputs on a & c, read b:")
print("  circuit :", np.round(Ib, 4))
print("  formula :", np.round(ref, 4))
print("  numpy correlate (central 5 lags):", np.round(full[n-1-2+0: n-1+3][::-1], 4))

# rotate the kaleidoscope: inputs on b & c, read a  ->  a = b + k - 2  (a sum-index => convolution)
def gated_read_a(Vb, Vc):
    Ia = np.zeros(n)
    for (i, j, k) in nodes:
        Ia[i] += Vc[k] * Vb[j]
    return Ia
Ia = gated_read_a(x, y)
conv = np.convolve(x, y)  # index m = j + k ; a = m - 2
print("\ngated, inputs on b & c, read a:")
print("  circuit :", np.round(Ia, 4))
print("  numpy convolve (central 5):", np.round(conv[2:2+n], 4))
