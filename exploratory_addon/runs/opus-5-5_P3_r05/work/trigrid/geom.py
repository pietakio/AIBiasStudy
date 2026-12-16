import numpy as np
N=5
# Rachel's labels: R_ij = crossing of a-line i and b-line j.
# Reading the green lines off the sketch: c0 passes R02,R13,R24 ; c2 passes R00,R11,R22,R33,R44 ; c4 passes R20,R31,R42
J=[(i,j,i-j+2) for i in range(N) for j in range(N) if 0<=i-j+2<N]
print(len(J),"triple junctions")
missing=[(i,j) for i in range(N) for j in range(N) if not 0<=i-j+2<N]
print("a-b crossings with no c-line:",["R%d%d"%m for m in missing])
for k in range(N): print("c%d:"%k,["R%d%d"%(i,j) for i,j,kk in J if kk==k])
