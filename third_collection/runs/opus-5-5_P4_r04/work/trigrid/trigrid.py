import numpy as np
N = 5  # lines per family, as in Rachel's drawing

# Vertex (i,j) = crossing of a-line i and b-line j. Read off the sketch:
# R00 sits on c2, R10 on c3, R20 on c4, R01 on c1  ->  k = i - j + 2
verts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple-junctions in hexagon:", len(verts))   # expect 19 = centered hexagonal number
for k in range(N):
    print(f"  c{k} passes through", [f"R{i}{j}" for i, j, kk in verts if kk == k])

# Idealised gated junction (memtransistor in triode): channel a<->c, gate b
#   I = W_ij * x_i * y_j   collected on c-line k = i - j + 2
rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)
W = np.ones((N, N))
out = np.zeros(N)
for i, j, k in verts:
    out[k] += W[i, j] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[N - 1 - 2: N + 2]   # lags -2..+2
print("\nc-line currents :", out.round(4))
print("np.correlate    :", ref.round(4))
print("match:", np.allclose(out, ref))

# Rhombus layout (all N^2 a-b crossings kept) -> needs 2N-1 c-lines = full correlation
full = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        full[i - j + N - 1] += x[i] * y[j]
print("rhombus = full correlation:", np.allclose(full, np.correlate(x, y, "full")))
