import numpy as np
np.random.seed(0)
N = 5
# Triple points read from the sketch: (a,b) with |a-b|<=2, c = a-b+2
T = [(a, b, a-b+2) for a in range(N) for b in range(N) if abs(a-b) <= 2]
print("triple points:", len(T))

# ---------- Case A: two-terminal devices, delta (a-b, b-c, a-c) at each triple point
idx = lambda fam, i: {"a":0, "b":N, "c":2*N}[fam] + i
L = np.zeros((3*N, 3*N))
def add(i, j, g):
    L[i,i]+=g; L[j,j]+=g; L[i,j]-=g; L[j,i]-=g
for a,b,c in T:
    for (f1,i1),(f2,i2) in [(("a",a),("b",b)),(("b",b),("c",c)),(("a",a),("c",c))]:
        add(idx(f1,i1), idx(f2,i2), np.random.uniform(1e-6, 1e-4))
print("Laplacian symmetric:", np.allclose(L, L.T), "| row sums zero:", np.allclose(L.sum(1), 0))

# Floating c-lines: Kron reduction onto a,b nodes
A, C = slice(0, 2*N), slice(2*N, 3*N)
Lcc = L[C, C]
print("c-c block diagonal (c lines never touch each other):", np.allclose(Lcc, np.diag(np.diag(Lcc))))
Leff = L[A, A] - L[A, C] @ np.linalg.inv(Lcc) @ L[C, A]
Gab_direct = -L[0:N, N:2*N]
Gab_eff = -Leff[0:N, N:2*N]
print("a->b weights, direct vs with floating c (two-hop term added):")
print(np.round(Gab_direct*1e6, 1)); print(np.round(Gab_eff*1e6, 1))

# ---------- Case B: three-terminal device at each triple point
# channel between a-line and b-line, gate on c-line; b-lines at virtual ground
k, Vth = 1e-4, 0.3
x = np.random.uniform(0, 0.1, N)     # small drain-source voltages on a-lines
y = np.random.uniform(0, 1.0, N)     # gate overdrive (V_c - Vth) on c-lines
W = np.ones((N, N))                  # uniform programmed state for the check

def array_out(x, y, out="b", full_triode=False):
    I = np.zeros(N)
    for a,b,c in T:
        Vds = x[a] if out=="b" else x[b]
        Vov = y[c]
        Id = k*W[a,b]*(Vov*Vds - (0.5*Vds**2 if full_triode else 0))
        I[b if out=="b" else a] += Id
    return I

# Output on b, input on a, gate on c:  b = a - c + 2  -> correlation
Ib = array_out(x, y, "b")
ref_corr = np.array([sum(x[b+c-2]*y[c] for c in range(N) if 0 <= b+c-2 < N) for b in range(N)])
print("\nOutput on b-lines  == sum_c x[b+c-2] y[c] (correlation):", np.allclose(Ib, k*ref_corr))
# Output on a, input on b, gate on c:  a = b + c - 2 -> convolution
Ia = array_out(x, y, "a")
full = np.convolve(x, y)             # (x*y)[n], n = b + c
print("Output on a-lines  == (x*y)[a+2] (convolution):        ", np.allclose(Ia, k*full[2:2+N]))

# Error from the Vds^2/2 triode term
Ib_nl = array_out(x, y, "b", full_triode=True)
print("Relative error from Vds^2 term (Vds<=0.1 V):", np.round(np.abs(Ib_nl-Ib)/np.abs(Ib), 3))
