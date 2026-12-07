import numpy as np

# Three line families at 60 degrees, like Rachel's sketch.
# Family a: lines perpendicular to u_a, family b: perp to u_b, family c: perp to u_c
# with u_a + u_b + u_c = 0  (the 120-degree normal trick)
th = np.deg2rad([90, 210, 330])          # three normals, 120 deg apart
U = np.stack([np.cos(th), np.sin(th)], axis=1)   # normals u_a, u_b, u_c
assert np.allclose(U.sum(axis=0), 0)

# Line (family f, index m):  u_f . r = m   (spacing 1)
# Intersect a_i with b_j, then ask which c-line passes through that point.
rng = np.random.default_rng(0)
results = []
for trial in range(2000):
    i, j = rng.integers(-10, 11, size=2)
    A = np.stack([U[0], U[1]])
    r = np.linalg.solve(A, np.array([i, j], float))   # intersection of a_i and b_j
    k = U[2] @ r                                       # c-coordinate of that point
    results.append(i + j + k)
results = np.array(results)
print("i + j + k at every a-b intersection:  min %.12f  max %.12f" % (results.min(), results.max()))
print("=> three lines a_i, b_j, c_k are concurrent  <=>  i + j + k = 0 (const).")
