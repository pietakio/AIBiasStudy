import numpy as np
nodes=[(i,j,i-j+2) for i in range(5) for j in range(5) if 0<=i-j+2<=4]
rng=np.random.default_rng(0)
a,b,c = rng.normal(size=(3,5))
g = {n:1.0 for n in nodes}            # uniform junction gain

# Multiplicative junction: trilinear form T = sum g * a_i b_j c_k over the lattice
# Reading each family = gradient of T wrt that family
Ia=np.zeros(5); Ib=np.zeros(5); Ic=np.zeros(5)
for (i,j,k) in nodes:
    Ia[i]+=g[(i,j,k)]*b[j]*c[k]; Ib[j]+=g[(i,j,k)]*a[i]*c[k]; Ic[k]+=g[(i,j,k)]*a[i]*b[j]
# constraint i = j + k - 2  -> read a = convolution of b and c
full=np.convolve(b,c)        # index j+k
print("read a  :",np.round(Ia,4)); print("conv b*c:",np.round(full[2:7],4))
# read b: j = i - k + 2 -> correlation of a with c
corr=[sum(a[i]*c[i-j+2] for i in range(5) if 0<=i-j+2<=4) for j in range(5)]
print("read b  :",np.round(Ib,4)); print("corr a,c:",np.round(corr,4))

# Linear case: any linear passive 3-terminal junction == Delta of 3 conductances.
# Holding c at virtual ground, driving a,b: Ic = A a + B b  (just two banded MVMs summed)
A=np.zeros((5,5)); 
for (i,j,k) in nodes: A[k,i]=1
print("a->c coupling pattern (banded):\n",A.astype(int))
