import numpy as np
N=5; s3=np.sqrt(3)
# a-lines: slope down-right; b-lines: horizontal y=j*h; c-lines: slope up-right (60 deg lattice)
h=s3/2
def xa(i,y): return i - y/s3          # a_i passes (i,0), tilted
def xc(k,y,off): return k+off + y/s3
# find triple points: a_i ∩ b_j ∩ c_k
pts=[]
for i in range(N):
  for j in range(N):
    y=j*h; x=xa(i,y)
    for k in range(N):
      if abs(xc(k,y,-2)-x)<1e-9: pts.append((i,j,k))
print("triple points:",len(pts))
print("constraint k-(i-j) values:",set(k-(i-j) for i,j,k in pts))

# Gated (3-terminal) junction: I_b[j] = sum_i w_ij * x_i * y_k ,  k=i-j+2
rng=np.random.default_rng(0); x=rng.normal(size=N); y=rng.normal(size=N)
Ib=np.zeros(N)
for i,j,k in pts: Ib[j]+=x[i]*y[k]
full=np.correlate(y,x,'full')            # lags -(N-1)..(N-1)
lags=np.arange(-(N-1),N)
print("b-line outputs     :",np.round(Ib,4))
print("np.correlate lags +2..-2:",np.round([full[lags==L][0] for L in [2,1,0,-1,-2]],4))
# read on a-lines instead (inputs on b,c): convolution
z=rng.normal(size=N); Ia=np.zeros(N)
for i,j,k in pts: Ia[i]+=z[j]*y[k]
print("a-line outputs:",np.round(Ia,4)," conv(z,y)[i+2]:",np.round(np.convolve(z,y)[2:2+N],4))
