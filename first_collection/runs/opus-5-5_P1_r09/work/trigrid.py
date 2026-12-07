import numpy as np
rng=np.random.default_rng(0); n=5
# triple points: a_i, b_j, c_k with k = i - j + 2 (matches the drawing: R02 on c0, R00 on c2, R20 on c4)
pts=[(i,j,i-j+2) for i in range(n) for j in range(n) if 0<=i-j+2<n]
print("triple points:",len(pts))
# --- 1) passive 2-terminal memristors (delta at each vertex): full nodal analysis
N=3*n; A=lambda i:i; B=lambda j:n+j; C=lambda k:2*n+k
L=np.zeros((N,N)); Gab=np.zeros((n,n)); Gbc=np.zeros((n,n)); Gac=np.zeros((n,n))
def edge(p,q,g): L[p,p]+=g;L[q,q]+=g;L[p,q]-=g;L[q,p]-=g
for i,j,k in pts:
    g1,g2,g3=rng.uniform(1,10,3)
    edge(A(i),B(j),g1);Gab[i,j]=g1; edge(B(j),C(k),g2);Gbc[j,k]=g2; edge(A(i),C(k),g3);Gac[i,k]=g3
Va=rng.normal(size=n)
# mode: drive a, b floating (I_b=0), c at virtual ground -> read I_c
a,b,c=range(0,n),range(n,2*n),range(2*n,3*n)
Vb=np.linalg.solve(L[np.ix_(b,b)],-L[np.ix_(b,a)]@Va)
Ic=-(L[np.ix_(c,a)]@Va+L[np.ix_(c,b)]@Vb)
Db=np.diag(Gab.sum(0)+Gbc.sum(1))
pred=(Gac.T+Gbc.T@np.linalg.inv(Db)@Gab.T)@Va
print("floating-middle Schur formula matches:",np.allclose(Ic,pred))
# --- 2) gated 3-terminal device at each vertex (FET in triode): I_ab = beta*(Vc - Vt)*(Va - Vb)
x=rng.normal(size=n); h=rng.uniform(0.5,1.5,n); beta,Vt=1.0,0.0
Ib=np.zeros(n)
for i,j,k in pts: Ib[j]+=beta*(h[k]-Vt)*(x[i]-0)   # b lines at virtual ground
corr=np.array([sum(x[i]*h[i-j+2] for i in range(n) if 0<=i-j+2<n) for j in range(n)])
print("gated tri-grid output == correlation of x with kernel h:",np.allclose(Ib,corr))
