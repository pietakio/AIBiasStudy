import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N=5; rng=np.random.default_rng(0)
# Triple points: a_i ∩ b_j lies on c_k with k = i - j + 2 (read off the drawing: R00 on c2, R02 on c0, R20 on c4)
pts=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print("triple points:",len(pts)," missing a-b crossings:",[(i,j) for i in range(N) for j in range(N) if not 0<=i-j+2<N])

# ---- 1) Linear passive version: a 'star' of 3 memristors at every triple point ----
g=rng.uniform(0.2,1.0,(len(pts),3))           # arm conductances (a,b,c) per point
def read_c(x,y):
    # c lines at virtual ground; the centre node voltage of a star is a weighted average
    I=np.zeros(N)
    for (i,j,k),(ga,gb,gc) in zip(pts,g):
        vm=(ga*x[i]+gb*y[j])/(ga+gb+gc); I[k]+=gc*vm
    return I
# extract the linear maps A (a->c) and B (b->c) column by column
A=np.column_stack([read_c(np.eye(N)[i],np.zeros(N)) for i in range(N)])
B=np.column_stack([read_c(np.zeros(N),np.eye(N)[j]) for j in range(N)])
x,y=rng.normal(size=N),rng.normal(size=N)
print("superposition I_c = A x + B y holds:",np.allclose(read_c(x,y),A@x+B@y))
print("support of A (a->c):\n",(A!=0).astype(int))

# ---- 2) Multiplicative 3-terminal device (memtransistor-like): I = w * V_a * V_b into c ----
def bilinear_c(x,y,w): 
    I=np.zeros(N)
    for (i,j,k),wij in zip(pts,w): I[k]+=wij*x[i]*y[j]
    return I
w1=np.ones(len(pts))
corr=np.correlate(x,y,mode="full")[N-1-2:N-1+3]   # lags -2..+2
print("uniform weights -> c reads cross-correlation (lags -2..2):",np.allclose(bilinear_c(x,y,w1),corr))

# ---- figure: the hexagon is a banded a-b matrix whose diagonals are the c wires ----
M=np.full((N,N),np.nan)
for i,j,k in pts: M[j,i]=k
fig,ax=plt.subplots(figsize=(4.5,4.5))
ax.imshow(M,cmap="viridis",origin="lower")
for i,j,k in pts: ax.text(i,j,f"R{i}{j}\nc{k}",ha="center",va="center",fontsize=8,color="w")
for i in range(N):
    for j in range(N):
        if np.isnan(M[j,i]): ax.text(i,j,f"R{i}{j}\n(no c)",ha="center",va="center",fontsize=7,color="gray")
ax.set_xlabel("a-line index i"); ax.set_ylabel("b-line index j")
ax.set_title("Your hexagon, un-sheared:\nc-lines = matrix diagonals (k=i-j+2)")
plt.tight_layout(); plt.savefig("trigrid_unsheared.png",dpi=150)
