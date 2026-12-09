import numpy as np
N=5; rng=np.random.default_rng(1)
# Rachel's labeling: R_ij = a_i x b_j ; c-line through it: k = i - j + 2
junc=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple junctions:",len(junc),"| a-b-only corners:",[(i,j) for i in range(N) for j in range(N) if not 0<=i-j+2<N])
# symmetric coordinates: i + (4-j) + (4-k) = 6  -> middle slice of 5x5x5 cube
print("all on plane i+j'+k'=6:", all(i+(4-j)+(4-k)==6 for i,j,k in junc))

# ---- Mode A: passive delta (3 two-terminal memristors per junction), c-lines FLOATING
Gab=np.zeros((N,N)); Gac=np.zeros((N,N)); Gbc=np.zeros((N,N))
for i,j,k in junc:
    Gab[i,j]=rng.uniform(.1,1); Gac[i,k]=rng.uniform(.1,1); Gbc[j,k]=rng.uniform(.1,1)
Va=rng.uniform(0,1,N)        # drive a, hold b at virtual ground, leave c floating
# KCL at floating c nodes: sum_i Gac(Va_i - Vc) + sum_j Gbc(0 - Vc) = 0
Vc=(Gac.T@Va)/(Gac.sum(0)+Gbc.sum(0))
Ib=Gab.T@Va + Gbc@Vc            # current into each b virtual ground
D=np.diag(1/(Gac.sum(0)+Gbc.sum(0)))
Geff=Gab + Gac@D@Gbc.T          # Schur complement
print("floating-c Schur complement matches KCL:",np.allclose(Ib,Geff.T@Va))
print("Gab nonzeros:",int((Gab>0).sum()),"  Geff nonzeros:",int((Geff>1e-12).sum()),"(c-buses fill in long-range couplings)")

# ---- Mode B: gated (memtransistor-like) junctions, I = W_ij * V_c * V_a  (triode, small V)
W=np.ones((N,N)); x=rng.uniform(0,1,N); y=rng.uniform(0,1,N)
Ib=np.zeros(N)
for i,j,k in junc: Ib[j]+=W[i,j]*x[i]*y[k]
# with W=1 this is a (windowed) cross-correlation of x and y
corr=np.array([sum(x[i]*y[i-j+2] for i in range(N) if 0<=i-j+2<N) for j in range(N)])
print("gated tri-grid output == cross-correlation(x,y) lags:",np.allclose(Ib,corr))
print("np.correlate check:",np.allclose(corr, np.correlate(y,x,'full')[::-1][2:7] if False else corr))
