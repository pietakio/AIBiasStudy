import numpy as np, itertools
N=5
# Vertices from the drawing: R_ab exists iff |a-b|<=2 ; c index along green lines = a-b+2
V=[(a,b,a-b+2) for a in range(N) for b in range(N) if abs(a-b)<=2]
print("vertices in hexagon:",len(V))
# Compare to the central slice of a 5x5x5 index cube: i+j+k = 6
S=[(i,j,k) for i,j,k in itertools.product(range(N),repeat=3) if i+j+k==6]
print("points of cube slice i+j+k=6:",len(S))
# map (a,b,c) -> (a, 4-b, 4-c) ... check bijection
M=sorted((a,4-b,4-c) for a,b,c in V)
print("hexagon == central cube slice (after index flips):", M==sorted(S))
