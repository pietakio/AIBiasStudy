import numpy as np, itertools
rng = np.random.default_rng(1)
N = 5
# Rachel's labeling: node R_ij on a-line i, b-line j; the c-line through it is k = i - j + 2
nodes = [(i,j,i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
corners = [(i,j) for i in range(N) for j in range(N) if not 0 <= i-j+2 < N]
print("triple points:", len(nodes), " a-b-only crossings:", corners)
print("nodes per b-line:", [sum(1 for n in nodes if n[1]==j) for j in range(N)])

# ---- 1. Passive Y node (3 memristors to a floating centre) == Delta of 3 pairwise conductances
g = {n: rng.uniform(0.1,1.0,3) for n in nodes}          # (g_a, g_b, g_c) per node
Va, Vb, Vc = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
def currents_Y():
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i,j,k),(ga,gb,gc) in g.items():
        Vn = (ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)       # KCL at the centre
        Ia[i]+=ga*(Vn-Va[i]); Ib[j]+=gb*(Vn-Vb[j]); Ic[k]+=gc*(Vn-Vc[k])
    return Ia, Ib, Ic
A = np.zeros((N,N)); B = np.zeros((N,N)); C = np.zeros((N,N))   # a-b, b-c, c-a matrices
for (i,j,k),(ga,gb,gc) in g.items():
    s = ga+gb+gc; A[i,j]=ga*gb/s; B[j,k]=gb*gc/s; C[k,i]=gc*ga/s
Ib_delta = A.T@(Va) + B@Vc - (A.sum(0)+B.sum(1))*Vb
print("Y-network == three superimposed crossbars (A,B,C):", np.allclose(currents_Y()[1], Ib_delta))

# ---- 2. Gated node (memtransistor: drain/source on a,b ; gate on c):  I = g_ij * Vgate * Vds
x = rng.normal(size=N); y = rng.normal(size=N); z = rng.normal(size=N)
# (a) drive a-lines with x, gates c with z, read b-lines (virtual ground)
Ib = np.zeros(N)
for (i,j,k) in nodes: Ib[j] += x[i]*z[k]
corr = np.correlate(x, z, mode='full')[N-1-2:N-1+3]       # lags -2..2
print("read b  ->", np.round(Ib,4)); print("xcorr   ->", np.round(corr[::-1],4))
# (b) drive b-lines with y, gates z, read a-lines
Ia = np.zeros(N)
for (i,j,k) in nodes: Ia[i] += y[j]*z[k]
conv = np.convolve(y, z)[2:2+N]
print("read a  ->", np.round(Ia,4)); print("conv    ->", np.round(conv,4))
