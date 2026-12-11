"""
Tri-grid (three-family triangular) memristor crossbar — exact nodal analysis.

Line families: a_0..a_{N-1}, b_0..b_{N-1}, c_0..c_{N-1}.
Triple-points at (i,j) with c-index k = (i+j) mod N.
Pairwise devices:  A[i,j]: a_i--b_j,   B[j,k]: b_j--c_k,   C[i,k]: a_i--c_k.
All conductances positive (passive). Lines are ideal (zero wire resistance).

Node ordering: [a_0..a_{N-1}, b_0.., c_0..] -> 3N nodes.
"""
import numpy as np

N = 5
rng = np.random.default_rng(7)

def build_laplacian(A, B, C):
    n = 3 * N
    G = np.zeros((n, n))
    def add(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
    for i in range(N):
        for j in range(N):
            k = (i + j) % N
            if A is not None: add(i,       N + j,     A[i, j])
            if B is not None: add(N + j,   2*N + k,   B[j, k])
            if C is not None: add(i,       2*N + k,   C[i, k])
    return G

def solve(G, fixed):            # fixed: {node: voltage}; others float
    n = G.shape[0]
    fix = np.array(sorted(fixed))
    free = np.array([p for p in range(n) if p not in fixed])
    V = np.zeros(n)
    V[fix] = [fixed[p] for p in fix]
    if len(free):
        V[free] = np.linalg.solve(G[np.ix_(free, free)],
                                  -G[np.ix_(free, fix)] @ V[fix])
    I_in = -(G @ V)              # current delivered BY network INTO each node
    return V, I_in

a = np.arange(0, N); b = np.arange(N, 2*N); c = np.arange(2*N, 3*N)
x = rng.uniform(-1, 1, N)       # input vector on port a
y = rng.uniform(-1, 1, N)       # input vector on port b

A = rng.uniform(0.1, 1.0, (N, N))
B = rng.uniform(0.1, 1.0, (N, N))
C = rng.uniform(0.1, 1.0, (N, N))
G = build_laplacian(A, B, C)

def fixdict(**kw):              # kw like a=x, b=0 ...
    d = {}
    for name, val in kw.items():
        idx = {'a': a, 'b': b, 'c': c}[name]
        vals = np.full(N, val) if np.isscalar(val) else val
        d.update({p: v for p, v in zip(idx, vals)})
    return d

def report(label, got, want):
    err = np.max(np.abs(got - want)) / max(1e-12, np.max(np.abs(want)))
    print(f"{label:58s} max rel err = {err:.2e}")

print("=== Mode 1: drive a=x, virtual-ground b and c  (dual output) ===")
V, I = solve(G, fixdict(a=x, b=0.0, c=0.0))
report("I_b = A^T x   (MVM #1)", I[b], A.T @ x)
report("I_c = C^T x   (MVM #2, same pass, same input)", I[c], C.T @ x)

print("\n=== Mode 2: drive a=x AND b=y, virtual-ground c (fused MAC) ===")
V, I = solve(G, fixdict(a=x, b=y, c=0.0))
report("I_c = C^T x + B^T y   (two-operand accumulate)", I[c], C.T @ x + B.T @ y)

print("\n=== Mode 3: drive a=x, FLOAT b, ground c  (one-pass 2-layer) ===")
G2 = build_laplacian(A, B, None)          # no direct a-c devices
V, I = solve(G2, fixdict(a=x, c=0.0))
D = np.diag(A.T @ np.ones(N) + B @ np.ones(N))   # row-sum normalisation
report("I_c = B^T D^-1 A^T x  (normalised matrix-matrix-vector)",
       I[c], B.T @ np.linalg.inv(D) @ A.T @ x)

print("\n=== Mode 3b: same but with a-c devices present (interference) ===")
V, I = solve(G, fixdict(a=x, c=0.0))
pred_exact = C.T @ x + B.T @ V[b]          # exact superposition
report("exact decomposition still holds", I[c], pred_exact)
clean = B.T @ np.linalg.inv(D) @ A.T @ x
print(f"   but deviation from clean 2-layer result: "
      f"{np.max(np.abs(I[c]-clean)):.3f}  (C-path interference)")

print("\n=== Sneak-path warning: Mode 1 WITHOUT clamping c ===")
V, I = solve(G, fixdict(a=x, b=0.0))       # c floats
report("I_b vs intended A^T x  (c floating -> corrupted)", I[b], A.T @ x)

print("\n=== Circulant bonus: translation-invariant weights ===")
h = rng.uniform(0.1, 1.0, N)               # one kernel, N values
Ccirc = np.array([[h[(k - i) % N] for k in range(N)] for i in range(N)])
Gc = build_laplacian(None, None, Ccirc)
V, I = solve(Gc, fixdict(a=x, b=0.0, c=0.0))
conv = np.array([sum(h[(k - i) % N] * x[i] for i in range(N)) for k in range(N)])
report("I_c = h (*) x   (cyclic convolution via a-c diagonals)", I[c], conv)

print("\n=== Reciprocity/passivity check on full 3N-port ===")
w, _ = np.linalg.eigh(G)
print(f"G symmetric: {np.allclose(G, G.T)};  eigenvalues >= 0: {w.min() >= -1e-12}"
      f"  (min eig = {w.min():.2e})")
