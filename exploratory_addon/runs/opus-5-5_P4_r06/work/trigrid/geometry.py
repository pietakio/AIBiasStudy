import numpy as np, itertools
# Build Rachel's lattice from real line geometry:
# b-lines horizontal (b0 bottom), a-lines run down-right, c-lines run up-right (both indexed left->right)
h = np.sqrt(3)/2
def a_line(i):  # points p with  x + y/sqrt3 = i + const
    return lambda x,y: x + y/np.sqrt(3) - i
def c_line(k):
    return lambda x,y: x - y/np.sqrt(3) - (k-2)
nodes=[]
for i,j in itertools.product(range(5),range(5)):
    y = j*h*2/np.sqrt(3)*np.sqrt(3)/2*2/ (2/np.sqrt(3))  # = j*h*... keep simple below
for i,j in itertools.product(range(5),range(5)):
    y = j*np.sqrt(3)/2*2/np.sqrt(3)*np.sqrt(3)/2*2/np.sqrt(3)  # spacing so triple points coincide
    y = j*np.sqrt(3)/2
    x = i - y/np.sqrt(3)          # on a_i and b_j
    kf = x - y/np.sqrt(3) + 2     # which c-line passes here?
    k = round(kf)
    if abs(kf-k)<1e-9 and 0<=k<=4: nodes.append((i,j,k))
print(len(nodes),"triple junctions")
print("constraint k-i+j:", set(k-i+j for i,j,k in nodes))
for j in range(4,-1,-1):
    print(f"b{j}:", ["R%d%d(c%d)"%(i,j,k) for i,jj,k in nodes if jj==j])
