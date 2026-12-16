import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5; off = (N-1)//2
# Rachel's hexagon: node R_ij sits on a_i, b_j, and c_k with k = i - j + 2
nodes = [(i,j,i-j+off) for i in range(N) for j in range(N) if 0 <= i-j+off < N]
print("number of triple junctions:", len(nodes))   # expect 19 = 3+4+5+4+3

# each junction = 3 terminal resistive element -> star (Y) with arms ga, gb, gc
# lines: a0..a4 -> 0..4, b -> 5..9, c -> 10..14 ; star centres -> 15..
nL = 3*N; nC = len(nodes); n = nL + nC
L = np.zeros((n,n))
def edge(p,q,g):
    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
arms = rng.uniform(0.2,1.0,(nC,3))
for m,(i,j,k) in enumerate(nodes):
    ctr = nL+m
    edge(i,ctr,arms[m,0]); edge(N+j,ctr,arms[m,1]); edge(2*N+k,ctr,arms[m,2])
# eliminate star centres (Kron reduction) -> effective 15x15 line Laplacian
Lll, Llc, Lcc = L[:nL,:nL], L[:nL,nL:], L[nL:,nL:]
Y = Lll - Llc @ np.linalg.solve(Lcc, Llc.T)
Gab, Gac, Gbc = -Y[:N,N:2*N], -Y[:N,2*N:], -Y[N:2*N,2*N:]
np.set_printoptions(precision=2, suppress=True)
print("G_ab (a rows, b cols):\n", Gab); print("G_ac:\n", Gac); print("G_bc:\n", Gbc)
# Y-Delta check for first node
ga,gb,gc = arms[0]; s=ga+gb+gc; i,j,k = nodes[0]
print("Y-Delta check:", Gab[i,j], ga*gb/s)

# --- Mode 1: drive a with x, hold b and c at virtual ground -> two MVMs at once
x = rng.uniform(-1,1,N)
V = np.zeros(nL); V[:N] = x
I = -(Y @ V)       # current flowing INTO the grounded lines
print("I_b =", I[N:2*N], " vs Gab^T x =", Gab.T@x)
print("I_c =", I[2*N:], " vs Gac^T x =", Gac.T@x)

# --- Mode 2: float the c-lines (zero net current), b grounded
# solve for floating c voltages, then b currents
idx_fix = list(range(2*N)); idx_flt = list(range(2*N,3*N))
Vf = np.zeros(2*N); Vf[:N] = x
Vc = -np.linalg.solve(Y[np.ix_(idx_flt,idx_flt)], Y[np.ix_(idx_flt,idx_fix)] @ Vf)
Vall = np.concatenate([Vf,Vc]); Ib_float = -(Y@Vall)[N:2*N]
Dc = np.diag(Y[2*N:,2*N:])
pred = Gab.T@x + Gbc @ ((Gac.T@x)/Dc)       # skip path + normalized 2-layer path
print("floating-c I_b =", Ib_float, "\n  predicted     =", pred)
print("floating c-line voltages =", Vc, "(weighted averages of neighbours)")

# --- Mode 3: multiplicative junctions on full parallelogram, k = i + j
x = rng.uniform(0,1,N); y = rng.uniform(0,1,N)
Ic = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        Ic[i+j] += 1.0 * x[i]*y[j]     # node current ~ g * Va * Vb (gated device)
print("bilinear c-currents:", Ic, "\nnp.convolve:        ", np.convolve(x,y))

fig,ax = plt.subplots(1,3,figsize=(11,3.6))
for a_,M,t in zip(ax,[Gab,Gac,Gbc],["G_ab  (|i-j|≤2: banded)","G_ac  (banded)","G_bc  (anti-banded)"]):
    a_.imshow(M>1e-12,cmap="Purples"); a_.set_title(t)
plt.tight_layout(); plt.savefig("trigrid_coupling_structure.png",dpi=130)
