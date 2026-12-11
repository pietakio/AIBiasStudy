"""Tri-grid crossbar sanity checks, using the index convention read off Richard's sketch:
   a_i (red), b_j (yellow), c_k (green); triple point R_ij exists iff k = i - j + 2 is in 0..4."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, off = 5, 2
rng = np.random.default_rng(0)
K = np.array([[i - j + off for j in range(N)] for i in range(N)])
mask = (K >= 0) & (K < N)
print("triple points:", mask.sum(), " formula (3N^2+1)/4 =", (3*N*N+1)//4)
print("two-wire-only a-b crossings:", [(i, j) for i in range(N) for j in range(N) if not mask[i, j]])

# --- 1. multiplicative 3-terminal node: current into c_k = sum W_ij * a_i * b_j over the diagonal
a, b = rng.normal(size=N), rng.normal(size=N)
y = np.array([sum(a[i]*b[j] for i in range(N) for j in range(N) if K[i, j] == k) for k in range(N)])
print("\nbilinear readout on c wires :", np.round(y, 4))
print("np.correlate(a,b,'same')    :", np.round(np.correlate(a, b, "same"), 4))
print("np.convolve(a,b[::-1],'same'):", np.round(np.convolve(a, b[::-1], "same"), 4))

# --- 2. linear two-terminal devices on all three wire pairs, full nodal analysis
Gab = rng.uniform(0.1, 1, (N, N)) * mask          # a_i - b_j device at triple points
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        if mask[i, j]:
            Gac[i, K[i, j]] = rng.uniform(0.1, 1)
            Gbc[j, K[i, j]] = rng.uniform(0.1, 1)
L = np.zeros((3*N, 3*N))                           # weighted graph Laplacian, node order a,b,c
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        stamp(i, N+j, Gab[i, j]); stamp(i, 2*N+j, Gac[i, j]); stamp(N+i, 2*N+j, Gbc[i, j])
Va = rng.normal(size=N)

# (i) b and c both at virtual ground -> two independent MVMs
V = np.concatenate([Va, np.zeros(2*N)]); I = L @ V
print("\n(i) b,c grounded: I_b == Gab^T Va ?", np.allclose(-I[N:2*N], Gab.T @ Va),
      "| I_c == Gac^T Va ?", np.allclose(-I[2*N:], Gac.T @ Va))

# (ii) c floating (hidden layer), b grounded -> Kron reduction / Schur complement
Lcc = L[2*N:, 2*N:]; Lca = L[2*N:, :N]
Vc = np.linalg.solve(Lcc, -Lca @ Va)
V = np.concatenate([Va, np.zeros(N), Vc]); I = L @ V
D = Gac.sum(0) + Gbc.sum(0)
Geff = Gab + Gac @ np.diag(1/D) @ Gbc.T
print("(ii) c floating:  I_b == (Gab + Gac D^-1 Gbc^T)^T Va ?", np.allclose(-I[N:2*N], Geff.T @ Va),
      "| KCL on c:", np.allclose(I[2*N:], 0))

# --- 3. how good is a triode-region transistor as the multiplier? gate=a, drain=b, source=c(0V)
Vt = 0.5
for vb in (0.01, 0.05, 0.2):
    Vg = Vt + rng.uniform(0.5, 1.0, N); Vd = vb * rng.uniform(-1, 1, N)
    ideal = np.array([sum((Vg[i]-Vt)*Vd[j] for i in range(N) for j in range(N) if K[i,j]==k) for k in range(N)])
    real  = np.array([sum((Vg[i]-Vt)*Vd[j] - Vd[j]**2/2 for i in range(N) for j in range(N) if K[i,j]==k) for k in range(N)])
    print(f"triode multiplier, |Vb|<={vb:4.2f} V: rms error / rms signal = {np.sqrt(np.mean((real-ideal)**2))/np.sqrt(np.mean(ideal**2)):.3f}")

# --- figure: the sketch redrawn as a matrix
fig, ax = plt.subplots(figsize=(5.2, 5.2))
cols = plt.cm.viridis(np.linspace(0.1, 0.9, N))
for i in range(N):
    for j in range(N):
        if mask[i, j]:
            ax.add_patch(plt.Rectangle((i-.5, j-.5), 1, 1, color=cols[K[i, j]]))
            ax.text(i, j, f"R{i}{j}\nc{K[i,j]}", ha="center", va="center", color="w", fontsize=9)
        else:
            ax.add_patch(plt.Rectangle((i-.5, j-.5), 1, 1, fc="0.92", ec="0.7"))
            ax.text(i, j, f"R{i}{j}\n(a-b only)", ha="center", va="center", color="0.4", fontsize=7)
ax.set_xlim(-.5, N-.5); ax.set_ylim(-.5, N-.5); ax.set_aspect("equal")
ax.set_xticks(range(N)); ax.set_xticklabels([f"a{i}" for i in range(N)])
ax.set_yticks(range(N)); ax.set_yticklabels([f"b{j}" for j in range(N)])
ax.set_title("Tri-grid as a matrix: each c wire is one diagonal (k = i − j + 2)", fontsize=10)
fig.tight_layout(); fig.savefig("trigrid_matrix_view.png", dpi=150)
