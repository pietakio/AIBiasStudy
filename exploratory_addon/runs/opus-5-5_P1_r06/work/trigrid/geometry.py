# Index structure of the tri-grid as drawn: R_ij sits at a_i ∩ b_j.
# Reading the green lines off the picture:
#   c0 passes R02,R13,R24 ; c1: R01,R12,R23,R34 ; c2: R00,R11,...,R44 ; c3: R10,R21,R32,R43 ; c4: R20,R31,R42
# => triple point iff k = i - j + 2
N = 5
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
pairs_ab = [(i, j) for i in range(N) for j in range(N) if not (0 <= i - j + 2 < N)]
print("triple nodes:", len(triple))
print("a-b crossings with no c line (outside hexagon):", pairs_ab)
print("total pairwise crossings in the plane: 3*N^2 =", 3 * N * N,
      "| covered by triple nodes:", 3 * len(triple), "| two-line only:", 3 * N * N - 3 * len(triple))
