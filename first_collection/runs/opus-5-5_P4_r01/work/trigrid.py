import numpy as np
# Triangular lattice: b-lines horizontal (index j), a-lines slanting down-right (index i),
# c-lines slanting up-right (index k). Find where all three meet.
n=5; s=1.0; h=np.sqrt(3)/2
def a_x(i,y): return i*s - y/(2*h)*s   # a-line i: x decreases as y rises
def c_x(k,y): return (k-2)*s + y/(2*h)*s  # c-line k: x increases as y rises (offset so middle c-line hits i=j)
triples=[]
for i in range(n):
    for j in range(n):
        y=j*h
        x=a_x(i,y)
        for k in range(n):
            if abs(c_x(k,y)-x)<1e-9: triples.append((i,j,k))
print("triple points:",len(triples))
print("all satisfy k = i - j + 2:", all(k==i-j+2 for i,j,k in triples))
M=np.full((n,n),'  .  ',dtype=object)
for i,j,k in triples: M[n-1-j,i]=f"c{k}"
print("rows = b-lines (top=b4), cols = a-lines; entry = which c-line passes:\n",M)

# Simulate tri-grid with a 3-terminal multiplicative device (memtransistor in triode):
# current into b-line j from node (i,j):  W_ij * (V_c[k]) * V_a[i]
rng=np.random.default_rng(0)
x=rng.normal(size=n); z=rng.normal(size=n)
W=np.zeros((n,n))
for i,j,k in triples: W[i,j]=1.0          # uniform weights
Ib=np.zeros(n)
for i,j,k in triples: Ib[j]+=W[i,j]*z[k]*x[i]
# Compare to cross-correlation of x and z (restricted to the band)
ref=np.array([sum(x[i]*z[i-j+2] for i in range(n) if 0<=i-j+2<n) for j in range(n)])
print("b-line currents:",np.round(Ib,4))
print("correlation ref:",np.round(ref,4), "match:",np.allclose(Ib,ref))
