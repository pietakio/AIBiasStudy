import numpy as np, itertools
N=5
# Rachel's labels: site R_ab, green line c = a - b + 2  (R00,R11,R22,R33,R44 share one c-line)
sites=[(a,b,a-b+2) for a in range(N) for b in range(N) if 0<=a-b+2<N]
print("triple-junction sites:",len(sites))
print("corner (a-b only) sites:",[(a,b) for a in range(N) for b in range(N) if not 0<=a-b+2<N])
# cube-coordinate check: relabel b' = 4-b  -> a + b' + (4-c)... show a constant sum
print("a+(4-b)+(4-c) constant?",{a+(N-1-b)+(N-1-c) for a,b,c in sites})

rng=np.random.default_rng(0)
x=rng.random(N); y=rng.random(N)
# 1T1R-style cell: a=bitline (voltage x_a), b=wordline (gate / pulse-width y_b), c=source line (charge out)
G=np.ones((N,N))
Q=np.zeros(N)
for a,b,c in sites: Q[c]+=G[a,b]*x[a]*y[b]
# full cross-correlation of x and y, lags a-b = -2..2
corr={k:sum(x[a]*y[a-k] for a in range(N) if 0<=a-k<N) for k in range(-2,3)}
print("tri-grid charge  :",np.round(Q,4))
print("x⋆y lags -2..2   :",np.round([corr[k] for k in range(-2,3)],4))

# Passive version: 2-terminal memristors on all 3 pairs at each junction; float the c-lines
nodes={('a',i):i for i in range(N)}; nodes.update({('b',i):N+i for i in range(N)}); nodes.update({('c',i):2*N+i for i in range(N)})
L=np.zeros((3*N,3*N))
def add(p,q,g):
    i,j=nodes[p],nodes[q]; L[i,i]+=g;L[j,j]+=g;L[i,j]-=g;L[j,i]-=g
for a,b,c in sites:
    g=rng.uniform(0.1,1,3); add(('a',a),('b',b),g[0]); add(('b',b),('c',c),g[1]); add(('a',a),('c',c),g[2])
A=list(range(2*N)); C=list(range(2*N,3*N))
Leff=L[np.ix_(A,A)]-L[np.ix_(A,C)]@np.linalg.solve(L[np.ix_(C,C)],L[np.ix_(C,A)])
print("Kron-reduced a/b block (floating c) is dense?  nonzeros in a-a block:",np.count_nonzero(np.abs(Leff[:N,:N])>1e-12),"of",N*N)
