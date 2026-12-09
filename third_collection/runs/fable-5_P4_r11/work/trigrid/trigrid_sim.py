"""
Tri-grid (triangular crossbar) analysis — Rachel's three-layer memristor grid.

Geometry: three line families a_i, b_j, c_k. Concurrency condition: k = i + j.
N a-lines, N b-lines, M = 2N-1 c-lines (the diagonals of the a-b junction grid).

Case 1 (PASSIVE): at each junction (i,j,k=i+j), a resistive "star":
    V_a,i --g_a--+--g_b-- V_b,j
                 |
                g_c
                 |
               c_k  (held at virtual ground, current measured)
  Solve exact KCL and test: is the output bilinear (products of inputs) or
  merely linear (superposition holds)?

Case 2 (GATED): each junction is a three-terminal transconductance device:
  current injected into c_k is  gm * V_a,i * V_b,j  (ideal multiplier junction,
  e.g. a FET with gate on the a-line, or a gated memristor).
  Prediction: I_c = gm * conv(V_a, V_b).

Case 3 (role swap): drive a and c, read b  ->  correlation instead of conv.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
M = 2 * N - 1

# random junction conductances (memristor states), one star per junction
g_a = rng.uniform(0.5, 2.0, (N, N))
g_b = rng.uniform(0.5, 2.0, (N, N))
g_c = rng.uniform(0.5, 2.0, (N, N))

def passive_trigrid(Va, Vb):
    """Exact KCL solve: internal star node u_ij, c-lines at virtual ground."""
    Ic = np.zeros(M)
    for i in range(N):
        for j in range(N):
            k = i + j
            u = (g_a[i, j] * Va[i] + g_b[i, j] * Vb[j]) / (
                g_a[i, j] + g_b[i, j] + g_c[i, j])
            Ic[k] += g_c[i, j] * u          # current into virtual-ground c_k
    return Ic

# ---- Case 1: is the passive grid linear or bilinear? ----
Va1, Vb1 = rng.normal(size=N), rng.normal(size=N)
Va2, Vb2 = rng.normal(size=N), rng.normal(size=N)

lhs = passive_trigrid(Va1 + Va2, Vb1 + Vb2)
rhs = (passive_trigrid(Va1, Vb1) + passive_trigrid(Va2, Vb2)
       + passive_trigrid(Va1, Vb2) + passive_trigrid(Va2, Vb1)
       - 2 * passive_trigrid(np.zeros(N), np.zeros(N))
       - passive_trigrid(Va1 + Va2, np.zeros(N))
       - passive_trigrid(np.zeros(N), Vb1 + Vb2))
# Simpler, decisive test: superposition in the joint input (Va, Vb)
sup_lhs = passive_trigrid(Va1 + Va2, Vb1 + Vb2)
sup_rhs = passive_trigrid(Va1, Vb1) + passive_trigrid(Va2, Vb2)
print("Case 1 — passive star junctions:")
print("  superposition residual |f(x1+x2)-f(x1)-f(x2)| =",
      np.max(np.abs(sup_lhs - sup_rhs)))

# Extract the exact linear map it implements: I_c = A Va + B Vb
A = np.zeros((M, N)); B = np.zeros((M, N))
for i in range(N):
    e = np.zeros(N); e[i] = 1
    A[:, i] = passive_trigrid(e, np.zeros(N))
for j in range(N):
    e = np.zeros(N); e[j] = 1
    B[:, j] = passive_trigrid(np.zeros(N), e)
err = np.max(np.abs(passive_trigrid(Va1, Vb1) - (A @ Va1 + B @ Vb1)))
print("  exact linear model I_c = A·Va + B·Vb, residual =", err)
print("  support of A (nonzero pattern, rows=k, cols=i):")
print((np.abs(A) > 1e-12).astype(int))

# ---- Case 2: gated (three-terminal) junctions ----
gm = 1.0
def gated_trigrid(Va, Vb):
    Ic = np.zeros(M)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += gm * Va[i] * Vb[j]
    return Ic

x = rng.normal(size=N); h = rng.normal(size=N)
Ic = gated_trigrid(x, h)
ref = np.convolve(x, h)
print("\nCase 2 — gated junctions (I_jct = gm·Va·Vb):")
print("  max |I_c - np.convolve(x,h)| =", np.max(np.abs(Ic - ref)))

# ---- Case 3: swap roles — drive a and c, read b ----
def gated_trigrid_read_b(Va, Vc):
    Ib = np.zeros(N)
    for i in range(N):
        for j in range(N):
            Ib[j] += gm * Va[i] * Vc[i + j]
    return Ib

y = rng.normal(size=M)
Ib = gated_trigrid_read_b(x, y)
ref_corr = np.correlate(y, x, mode='valid')   # correlation, not convolution
print("\nCase 3 — same hardware, drive a&c, read b:")
print("  max |I_b - correlate(y,x)| =", np.max(np.abs(Ib - ref_corr)))

# ---- Bonus: per-junction programmable weights = position-dependent kernel ----
w = rng.uniform(0.2, 1.5, (N, N))   # memristor states on the gated junctions
def weighted_gated(Va, Vb):
    Ic = np.zeros(M)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += w[i, j] * Va[i] * Vb[j]
    return Ic
print("\nBonus — junction weights w_ij give I_ck = sum_{i+j=k} w_ij·Va_i·Vb_j")
print("  (a *programmable bilinear form* on the convolution tensor's support)")
