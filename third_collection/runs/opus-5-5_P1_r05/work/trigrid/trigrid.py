"""Tri-grid (triangular 3-family crossbar) sanity checks.
Geometry follows the sketch: a-lines slant down-right, b-lines horizontal,
c-lines slant up-right, pitch p. a_i meets b_j at x = i*p - j*p/2, y = j*h."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; p = 1.0; h = np.sqrt(3)/2

# --- 1. Which c-line passes through each a-b crossing? ---
# c-line k (slope +60deg) satisfies x - y/sqrt(3) = const_k; place c_k so k <-> lag
verts = {}
for i in range(N):
    for j in range(N):
        x, y = i*p - j*p/2, j*h
        s = x - y/np.sqrt(3)          # invariant along a c-line
        k = int(round(s/p))           # = i - j
        verts[(i, j)] = k
print("lag k = i - j at each a-b crossing (rows b4..b0):")
for j in reversed(range(N)):
    print("  b%d:" % j, [verts[(i, j)] for i in range(N)])
hexv = [(i, j) for (i, j), k in verts.items() if abs(k) <= 2]
print("triple junctions with 5 c-lines (|i-j|<=2):", len(hexv), "(sketch shows 19)")

# --- 2. Passive memristors (Y cell: 3 conductances to a hidden node) ---
# Build full nodal Laplacian, Kron-reduce hidden nodes -> 15x15 terminal map.
cl = sorted({verts[v] for v in hexv}); kidx = {k: n for n, k in enumerate(cl)}
T = 3*N; M = len(hexv); L = np.zeros((T+M, T+M))
def add(u, v, g):
    L[u,u]+=g; L[v,v]+=g; L[u,v]-=g; L[v,u]-=g
for m, (i, j) in enumerate(hexv):
    hid = T+m
    add(i, hid, rng.uniform(.1,1)); add(N+j, hid, rng.uniform(.1,1))
    add(2*N+kidx[verts[(i,j)]], hid, rng.uniform(.1,1))
A, B, C, D = L[:T,:T], L[:T,T:], L[T:,:T], L[T:,T:]
Lt = A - B @ np.linalg.solve(D, C)       # terminal response: I = Lt V
Gab = -Lt[:N, N:2*N]
print("\nPassive: effective a-b coupling (nonzero only |i-j|<=2, banded):")
print(np.round(Gab, 3))
va, vb = rng.normal(size=N), rng.normal(size=N)
def Ic(va, vb):  # drive a and b, hold c at virtual ground, read c currents
    V = np.concatenate([va, vb, np.zeros(N)]); return (Lt @ V)[2*N:]
print("superposition holds (purely linear, no a*b terms):",
      np.allclose(Ic(va, vb), Ic(va, 0*vb) + Ic(0*va, vb)))

# --- 3. Multiplicative cell (memtransistor in triode): gate=a, drain=b, source=c
# I(b->c) = w_ij * a_i * b_j   (gate draws no current; Vt absorbed into a)
w = np.ones((N, N))
Ic_mult = np.zeros(len(cl))
for (i, j) in hexv:
    Ic_mult[kidx[verts[(i, j)]]] += w[i, j]*va[i]*vb[j]
corr = np.correlate(va, vb, mode='full')          # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
print("\nMultiplicative cell, c-line currents:", np.round(Ic_mult, 4))
print("np.correlate(a,b) at lags -2..2       :", np.round(corr[np.abs(lags)<=2], 4))
