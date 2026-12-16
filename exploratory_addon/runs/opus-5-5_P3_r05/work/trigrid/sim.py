import numpy as np
rng=np.random.default_rng(1); N=5
J=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]

# ---------- 1) PASSIVE: three memristors per junction (a-b, b-c, a-c) ----------
nodes=3*N; A=lambda i:i; B=lambda j:N+j; C=lambda k:2*N+k
L=np.zeros((nodes,nodes)); Gab=np.zeros((N,N)); Gac=np.zeros((N,N)); Gbc=np.zeros((N,N))
def add(p,q,g):
    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
for i,j,k in J:
    g1,g2,g3=rng.uniform(0.1,1,3)
    add(A(i),B(j),g1); Gab[i,j]=g1
    add(A(i),C(k),g2); Gac[i,k]=g2
    add(B(j),C(k),g3); Gbc[j,k]=g3
# Mode A: drive a, hold b and c at virtual ground -> two VMMs at once
Va=rng.uniform(0,1,N)
V=np.r_[Va,np.zeros(2*N)]; I=-(L@V)            # current INTO the grounded b,c lines
print("Mode A  I_b == Gab^T Va :",np.allclose(I[N:2*N],Gab.T@Va),
      "  I_c == Gac^T Va :",np.allclose(I[2*N:],Gac.T@Va))
# Mode B: drive a, ground b, let c FLOAT -> Kron reduction
a,b,c=range(N),range(N,2*N),range(2*N,3*N)
idx_f=list(c); idx_d=list(a)+list(b)
Lff=L[np.ix_(idx_f,idx_f)]; Lfd=L[np.ix_(idx_f,idx_d)]
Vd=np.r_[Va,np.zeros(N)]; Vc=np.linalg.solve(Lff,-Lfd@Vd)
Vfull=np.r_[Vd,Vc]; Ib=-(L@Vfull)[N:2*N]
Dc=np.diag(Gac.sum(0)+Gbc.sum(0))
Geff=Gab+Gac@np.linalg.inv(Dc)@Gbc.T
print("Mode B  floating c: I_b == (Gab + Gac Dc^-1 Gbc^T)^T Va :",np.allclose(Ib,Geff.T@Va))

# ---------- 2) GATED: memtransistor at each junction, gate on c ----------
# triode region: I_ds = W_ij * V_gate * V_ds   (drain=a, source=b at virtual ground, gate=c)
W=np.ones((N,N))
def Ib_gated(Va,Vc,W):
    out=np.zeros(N)
    for i,j,k in J: out[j]+=W[i,j]*Vc[k]*Va[i]
    return out
x=rng.normal(size=N); h=rng.normal(size=N)
y=Ib_gated(x,h,W)
# compare with explicit Toeplitz matrix-vector product
T=np.zeros((N,N))
for i,j,k in J: T[j,i]=h[k]
print("Gated: I_b == Toeplitz(h) @ x :",np.allclose(y,T@x))
print("Toeplitz matrix built from c-line voltages:\n",np.round(T,2))
# same thing as a (truncated, 'same'-size) convolution with the reversed kernel
print("== np.convolve(x, h[::-1], 'same') :",np.allclose(y,np.convolve(x,h[::-1],'same')))
# Mode C: drive a and b, read gate-diagonal sums -> correlation (bilinear readout of the c family)
yv=rng.normal(size=N)
Ic=np.zeros(N)
for i,j,k in J: Ic[k]+=x[i]*yv[j]
full=np.correlate(x,yv,'full')  # lags -(N-1)..(N-1)
print("c-family diagonal sums == cross-correlation lags -2..2 :",np.allclose(Ic,full[N-1-2:N-1+3][::-1]) or np.allclose(Ic,full[N-3:N+2]))
