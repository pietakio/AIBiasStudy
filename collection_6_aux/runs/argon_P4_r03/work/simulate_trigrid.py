import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set up the geometry matching Rachel's hand-drawn diagram!
# In her drawing:
# - b_j (j=0..4) are horizontal lines from bottom (j=0) to top (j=4).
# - a_i (i=0..4) are pink lines slanting from top-left to bottom-right.
# - c_k (k=0..4) are green lines slanting from bottom-left to top-right,
#   passing through intersections where k = i - j + 2.

# Let's define 2D coordinates (x, y) for node (i, j) so that:
# - b_j is horizontal -> y = j * sqrt(3)/2
# - a_i slants down-right at -60 deg -> x increases with i, and shifts left as j increases:
#   Wait: let's check Rachel's drawing!
#   At j=0 (bottom line V_b0): R_00, R_10, R_20, R_30, R_40 go from left to right (i=0..4).
#   As j increases (going up), the a_i lines slant UP and LEFT!
#   Let's check: R_00 is at bottom, and following the pink line V_a0 up-left goes through R_01, R_02, R_03, R_04!
#   And following the green line V_c2 from bottom-left to top-right goes through R_00, R_11, R_22, R_33, R_44!
#   Let's check the angle!
#   If (i, j) has coordinates:
#   x(i, j) = i - 0.5 * j
#   y(i, j) = (np.sqrt(3) / 2.0) * j
#   Then:
#   - Constant j (b-lines): y is constant (horizontal!).
#   - Constant i (a-lines): as j increases, x decreases by 0.5*j and y increases by sqrt(3)/2*j -> angle is 120 deg (up-left, pink lines!).
#   - Constant k = i - j + 2 (c-lines): i = j + k - 2, so x = (j + k - 2) - 0.5*j = +0.5*j + (k - 2),
#     and y = sqrt(3)/2 * j -> angle is 60 deg (up-right, green lines!).
#   Every single triangle is a perfect equilateral triangle!

def node_xy(i, j):
    return (i - 0.5 * j, (np.sqrt(3) / 2.0) * j)

# Let's verify the 19 hexagonal nodes and 6 outer nodes
hex_nodes = []
outer_nodes = []
for i in range(5):
    for j in range(5):
        k = i - j + 2
        if 0 <= k <= 4:
            hex_nodes.append((i, j, k))
        else:
            outer_nodes.append((i, j, k))

print(f"Hexagon nodes: {len(hex_nodes)}, Outer parallelogram nodes: {len(outer_nodes)}")
