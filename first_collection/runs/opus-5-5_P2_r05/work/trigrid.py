import numpy as np
rng=np.random.default_rng(0)
n=5; C=2   # triple node iff k=i-j+C in [0,n)
nodes=[(i,j,i-j+C) for i in range(n) for j in range(n) if 0<=i-j+C<n]
print("triple nodes:",len(nodes), " a-b crossings:",n*n)
for j in range(n): print(" b%d row:"%j,[ (i,k) for (i,jj,k) in nodes if jj==j])

# --- Passive case: Y of three memristors per node (internal node floating) ---
g={nd:rng.uniform(0.1,1,3) for nd in nodes}
def currents_Y(Va,Vb,Vc):
    Ia,Ib,Ic=np.zeros(n),np.zeros(n),np.zeros(n)
    for (i,j,k),(ga,gb,gc) in g.items():
        Vn=(ga*Va[i]+gb*Vb[j]+gc*Vc[k])/(ga+gb+gc)
        Ia[i]+=ga*(Va[i]-Vn); Ib[j]+=gb*(Vb[j]-Vn); Ic[k]+=gc*(Vc[k]-Vn)
    return Ia,Ib,Ic
# equivalent delta: three pairwise conductance matrices
Gab,Gbc,Gac=np.zeros((n,n)),np.zeros((n,n)),np.zeros((n,n))
for (i,j,k),(ga,gb,gc) in g.items():
    S=ga+gb+gc; Gab[i,j]=ga*gb/S; Gbc[j,k]=gb*gc/S; Gac[i,k]=ga*gc/S
Va,Vb,Vc=rng.normal(size=(3,n))
Ia,_,_=currents_Y(Va,Vb,Vc)
Ia_delta=Gab.sum(1)*Va+Gac.sum(1)*Va-Gab@Vb-Gac@Vc
print("Y vs delta max err:",np.abs(Ia-Ia_delta).max())
print("Gab sparsity pattern (banded):\n",(Gab>0).astype(int))
# linearity check: no product of Vb and Vc appears
I1=currents_Y(0*Va,Vb,0*Vc)[0]+currents_Y(0*Va,0*Vb,Vc)[0]
print("superposition err:",np.abs(currents_Y(0*Va,Vb,Vc)[0]-I1).max())

# --- Gated case: device a_i<->b_j, gate on c_k, triode I = w (Vc-Vt) (Va-Vb) ---
Vt=0.0; w=1.0
x=rng.normal(size=n); z=rng.normal(size=n)   # x on a-lines, z on c-lines, b at virtual ground
Ib=np.zeros(n)
for (i,j,k) in nodes: Ib[j]+=w*(z[k]-Vt)*(x[i]-0)
ref=np.array([sum(z[k]*x[j+k-C] for k in range(n) if 0<=j+k-C<n) for j in range(n)])
print("gated tri-grid output:",Ib.round(4))
print("1-D 'same' correlation x*z:",ref.round(4))
print("numpy check:",np.correlate(np.pad(x,C),z,'valid').round(4))
