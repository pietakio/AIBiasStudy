import numpy as np
rng=np.random.default_rng(0)
N=5
# Device at (i,j) from your labels R_ij: a-line i, b-line j, c-line k=i-j+2 (R00,R11,R22.. share a c-line)
nodes=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple points:",len(nodes))   # 19 = the shaded hexagon

# --- 1) Passive: three-memristor star (Y) at each triple point, solved with full nodal analysis
ga,gb,gc=[{n:rng.uniform(1,10) for n in nodes} for _ in range(3)]
Va,Vb=rng.normal(size=N),rng.normal(size=N); Vc=np.zeros(N)   # c-lines held at virtual ground
Ic=np.zeros(N); Ib=np.zeros(N)
for n in nodes:
    i,j,k=n; G=ga[n]+gb[n]+gc[n]
    vm=(ga[n]*Va[i]+gb[n]*Vb[j]+gc[n]*Vc[k])/G       # internal star node
    Ic[k]+=gc[n]*(vm-Vc[k]); Ib[j]+=gb[n]*(Vb[j]-vm)
# Y-Delta equivalent: two ordinary crossbars G_ac, G_bc
Gac=np.zeros((N,N)); Gbc=np.zeros((N,N))
for n in nodes:
    i,j,k=n; G=ga[n]+gb[n]+gc[n]
    Gac[i,k]=ga[n]*gc[n]/G; Gbc[j,k]=gb[n]*gc[n]/G
print("passive star == Gac^T Va + Gbc^T Vb :",np.allclose(Ic,Gac.T@Va+Gbc.T@Vb))
print("Gac sparsity pattern (banded):\n",(Gac>0).astype(int))

# --- 2) Active: 3-terminal multiplicative cell (e.g. memtransistor in triode: gate=a, drain=b, source=c)
#        I_cell ~ w_ij * Va_i * Vb_j  -> c-line k sums cells with i-j = k-2
x,y=rng.normal(size=N),rng.normal(size=N)
w={n:1.0 for n in nodes}
Ic2=np.zeros(N)
for n in nodes: Ic2[n[2]]+=w[n]*x[n[0]]*y[n[1]]
full=np.correlate(x,y,mode='full')        # lags -(N-1)..(N-1)
print("c-line currents      :",np.round(Ic2,4))
print("np.correlate lags -2..2:",np.round(full[N-1-2:N-1+3],4))
