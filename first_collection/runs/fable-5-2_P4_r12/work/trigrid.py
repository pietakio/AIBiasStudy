import numpy as np, itertools
rng = np.random.default_rng(0)
N = 5
# ---------- 1. Geometry: three line families at 60 deg, as in Rachel's sketch ----------
# b-lines horizontal: y = j*h.  a-lines slope -60deg, c-lines slope +60deg.
h = np.sqrt(3)/2            # row spacing for unit lattice constant
def a_line(i):  # passes through (i + j/2 ... ) choose so R00 at origin, a goes up-left
    # points on a_i: x = i - y/(2h)*1  -> x + y/(2h) = i   (direction (-1/2, h))
    return (1.0, 1/(2*h), i)          # A x + B y = C
def b_line(j): return (0.0, 1.0, j*h)
def c_line(k):  # direction (+1/2, h):  x - y/(2h) = k - 2
    return (1.0, -1/(2*h), k-2)
def isect(l1,l2):
    A = np.array([l1[:2], l2[:2]]); return np.linalg.solve(A, [l1[2], l2[2]])
triples=[]; ab_only=[]
for i in range(N):
    for j in range(N):
        p = isect(a_line(i), b_line(j))
        ks=[k for k in range(N) if abs(c_line(k)[0]*p[0]+c_line(k)[1]*p[1]-c_line(k)[2])<1e-9]
        (triples if ks else ab_only).append((i,j,ks[0] if ks else None,p))
print("triple points:", len(triples), " a-b-only crossings:", len(ab_only))
print("a-b-only:", [f"R{i}{j}" for i,j,_,_ in ab_only])
print("k == i-j+2 at every triple point:", all(k==i-j+2 for i,j,k,_ in triples))
print("nodes per c-line:", [sum(1 for t in triples if t[2]==k) for k in range(N)])

# ---------- 2. Multiplicative node (3-terminal device): c_k = sum W_ij a_i b_j over its diagonal
a = rng.normal(size=N); b = rng.normal(size=N)
c = np.zeros(N)
for i,j,k,_ in triples: c[k] += a[i]*b[j]
full = np.correlate(a, b, mode='full')      # lags -(N-1)..(N-1)
print("\ntri-grid c-line sums :", np.round(c,6))
print("np.correlate central :", np.round(full[N-1-2:N-1+3],6))
print("match:", np.allclose(c, full[N-1-2:N-1+3]))
# with b index reversed -> polynomial multiplication (convolution)
c2=np.zeros(N)
for i,j,k,_ in triples: c2[k]+=a[i]*b[::-1][j]
print("reversed-b = convolution central coeffs:", np.allclose(c2, np.convolve(a,b)[2:7]))
# gated-matrix view: a->c matrix M(b) is Toeplitz with symbol b
M=np.zeros((N,N))
for i,j,k,_ in triples: M[k,i]+=b[j]
print("M(b) (a->c map, kernel b on diagonals):\n", np.round(M,2))

# ---------- 3. Linear 2-terminal memristors, full tripartite network (kagome-offset version)
Gab=rng.uniform(.1,1,(N,N)); Gbc=rng.uniform(.1,1,(N,N)); Gac=rng.uniform(.1,1,(N,N))
def laplacian(Gab,Gbc,Gac,leak_b=0.0):
    n=N; L=np.zeros((3*n,3*n))
    L[:n,n:2*n]=-Gab; L[n:2*n,:n]=-Gab.T
    L[n:2*n,2*n:]=-Gbc; L[2*n:,n:2*n]=-Gbc.T
    L[:n,2*n:]=-Gac; L[2*n:,:n]=-Gac.T
    L[np.diag_indices(3*n)] = -L.sum(1)
    L[range(n,2*n),range(n,2*n)] += leak_b
    return L
def float_b(leak):
    L=laplacian(Gab,Gbc,Gac,leak); n=N
    Va=rng.normal(size=n); Vc=np.zeros(n)
    Lbb=L[n:2*n,n:2*n]
    Vb=np.linalg.solve(Lbb, -(L[n:2*n,:n]@Va + L[n:2*n,2*n:]@Vc))   # KCL at floating b nodes
    Ic=-(L[2*n:]@np.concatenate([Va,Vb,Vc]))                          # current into virtual-ground c
    return Va,Vb,Ic,np.diag(Lbb)
Va,Vb,Ic,Db=float_b(0.0)
Geff=Gac.T + Gbc.T@np.diag(1/Db)@Gab.T
print("\nfloating-b: I_c == (Gac^T + Gbc^T D_b^-1 Gab^T) V_a :", np.allclose(Ic,Geff@Va))
W=(Gab/ (Gab.sum(0)+Gbc.sum(1)))  # check V_b is weighted avg
print("V_b within [min,max] of clamped voltages (averaging):", Vb.min()>=min(Va.min(),0)-1e-12 and Vb.max()<=max(Va.max(),0)+1e-12)
for g0 in [10,100,1000]:
    Va,Vb,Ic,Db=float_b(g0)
    approx=(Gac.T + Gbc.T@Gab.T/g0)@Va
    print(f"leak g0={g0:5}: rel err vs  Gac^T + Gbc^T Gab^T / g0  = {np.linalg.norm(Ic-approx)/np.linalg.norm(Ic - Gac.T@Va):.3e}")
L=laplacian(Gab,Gbc,Gac)
print("full 3N x 3N map symmetric (reciprocity):", np.allclose(L,L.T), "| PSD:", np.linalg.eigvalsh(L).min()>-1e-9)

# ---------- 4. density: crossings per area at equal line pitch p=1
print("\ncells per pitch^2  square crossbar: 1.000 | tri-grid triple points: %.3f | kagome-offset pairwise: %.3f"%(np.sqrt(3)/2, 3*np.sqrt(3)/2))
np.save('triples.npy', np.array([(i,j,k,p[0],p[1]) for i,j,k,p in triples]))
