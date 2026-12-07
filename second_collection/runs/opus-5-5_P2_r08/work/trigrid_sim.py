"""Nodal analysis of a planar tri-grid: three line families (A,B,C) at 0/60/120 deg.
Lines a,b,c concur at a vertex iff a+b+c == 0 (triangular lattice). At each vertex
a Y (star) of three memristors joins the three lines to a floating internal node."""
import numpy as np
rng = np.random.default_rng(0)
N = 6
idx = range(-N, N+1)
verts = [(a, b, -a-b) for a in idx for b in idx if -N <= -a-b <= N]
print(f"lines per family: {2*N+1}, triple-point vertices: {len(verts)}  (vs (2N+1)^3 = {(2*N+1)**3})")

nA = nB = nC = 2*N+1
def li(fam, k): return {"A":0,"B":nA,"C":nA+nB}[fam] + k + N   # line node index
nL = nA+nB+nC; nV = len(verts); n = nL+nV
G = np.zeros((n, n))
Gy = rng.uniform(1e-6, 1e-4, size=(nV, 3))                     # star conductances (S)
for v,(a,b,c) in enumerate(verts):
    for fam,k,g in zip("ABC",(a,b,c),Gy[v]):
        i, j = li(fam,k), nL+v
        G[i,i]+=g; G[j,j]+=g; G[i,j]-=g; G[j,i]-=g

def solve(VA, mode):
    """mode 'AB|C': drive A, ground B and C, return currents into B and C.
       mode 'A|Bfloat|C': drive A, ground C, B floating, return currents into C."""
    fixed = {li("A",k):VA[k+N] for k in idx}
    fixed.update({li("C",k):0.0 for k in idx})
    if mode == "AB|C": fixed.update({li("B",k):0.0 for k in idx})
    f = np.array(sorted(fixed)); u = np.array([i for i in range(n) if i not in fixed])
    Vf = np.array([fixed[i] for i in f]); V = np.zeros(n); V[f] = Vf
    V[u] = np.linalg.solve(G[np.ix_(u,u)], -G[np.ix_(u,f)] @ Vf)
    I = G @ V
    return V, I

# Y->Delta: equivalent pairwise conductances at each vertex
S = Gy.sum(1)
GAB = np.zeros((nA,nB)); GBC = np.zeros((nB,nC)); GAC = np.zeros((nA,nC))
for v,(a,b,c) in enumerate(verts):
    ga,gb,gc = Gy[v]
    GAB[a+N,b+N] = ga*gb/S[v]; GBC[b+N,c+N] = gb*gc/S[v]; GAC[a+N,c+N] = ga*gc/S[v]

VA = rng.uniform(-0.2, 0.2, nA)
# 1) all other lines grounded: two simultaneous VMMs from one input
V, I = solve(VA, "AB|C")
IB = -I[[li("B",k) for k in idx]]; IC = -I[[li("C",k) for k in idx]]
print("mode 1 (B,C grounded): I_B == GAB^T V_A ?", np.allclose(IB, GAB.T@VA),
      "| I_C == GAC^T V_A ?", np.allclose(IC, GAC.T@VA))
# 2) B floating: Kron reduction gives direct + composed product in one step
V, I = solve(VA, "A|Bfloat|C")
IC = -I[[li("C",k) for k in idx]]
DB = GAB.sum(0) + GBC.sum(1)
M = GAC + GAB @ np.diag(1/DB) @ GBC
print("mode 2 (B floating):   I_C == (GAC + GAB D_B^-1 GBC)^T V_A ?", np.allclose(IC, M.T@VA))
# 3) superposition check: driving A and B together gives no cross (product) term
def IC_drive(VA_, VB_):
    fixed = {**{li("A",k):VA_[k+N] for k in idx}, **{li("B",k):VB_[k+N] for k in idx},
             **{li("C",k):0.0 for k in idx}}
    f = np.array(sorted(fixed)); u = np.array([i for i in range(n) if i not in fixed])
    Vf = np.array([fixed[i] for i in f]); Vv = np.zeros(n); Vv[f]=Vf
    Vv[u] = np.linalg.solve(G[np.ix_(u,u)], -G[np.ix_(u,f)]@Vf)
    return -(G@Vv)[[li("C",k) for k in idx]]
VB = rng.uniform(-0.2,0.2,nB); z = np.zeros(nA)
print("mode 3 (A,B both driven): I_C(VA,VB) == I_C(VA,0)+I_C(0,VB) ?",
      np.allclose(IC_drive(VA,VB), IC_drive(VA,z)+IC_drive(z,VB)), "-> purely linear, no x_a*y_b term")
