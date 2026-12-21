import numpy as np

# Verify the 3-axis incidence matrices for the 19-node hexagon and 25-node wrapped torus
N = 5
# Incidence matrices P_a, P_b, P_c mapping 5 wires -> 5x5 grid
# For any node (i,j), wire a is i, wire b is j, wire c is k = i - j + 2

hex_mask = np.zeros((N, N), dtype=bool)
K_idx = np.zeros((N, N), dtype=int)
for i in range(N):
    for j in range(N):
        k = i - j + 2
        K_idx[i, j] = k
        if 0 <= k < N:
            hex_mask[i, j] = True

print("K index (k = i - j + 2) across the 5x5 R_ij matrix (rows i=0..4, cols j=0..4):")
print(K_idx)
print("\nShaded Hexagon Mask (True = inside the 19-node hexagon):")
print(hex_mask.astype(int))
print("\nMod-5 Toroidal Wrap-around K index ((i - j + 2) mod 5):")
print(K_idx % N)
