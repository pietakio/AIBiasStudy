"""Sensitivity of the boundary response to one device, vs its depth, N=13 tri-grid."""
import numpy as np
from collections import deque

rng = np.random.default_rng(1)
N = 13
nodes = [(i, j) for j in range(N) for i in range(N)]
idx = {n: k for k, n in enumerate(nodes)}
edges = []
for (i, j) in nodes:
    for (di, dj) in [(1, 0), (0, 1), (1, 1)]:
        m = (i + di, j + dj)
        if m in idx:
            edges.append((idx[(i, j)], idx[m]))
E = len(edges)
is_b = np.array([(i in (0, N-1)) or (j in (0, N-1)) for (i, j) in nodes])
B = np.where(is_b)[0]; I = np.where(~is_b)[0]

def dtn(g):
    K = np.zeros((len(nodes),)*2)
    for e, (a, b) in enumerate(edges):
        K[a, a] += g[e]; K[b, b] += g[e]; K[a, b] -= g[e]; K[b, a] -= g[e]
    return K[np.ix_(B, B)] - K[np.ix_(B, I)] @ np.linalg.solve(K[np.ix_(I, I)], K[np.ix_(I, B)])

g = rng.uniform(0.1, 1.0, E)
L0 = dtn(g)
depth = {}
dq = deque(B)
for k in B: depth[k] = 0
adj = {k: [] for k in range(len(nodes))}
for (a, b) in edges: adj[a].append(b); adj[b].append(a)
while dq:
    x = dq.popleft()
    for y in adj[x]:
        if y not in depth: depth[y] = depth[x] + 1; dq.append(y)
ed = [min(depth[a], depth[b]) for (a, b) in edges]
h = 1e-6
sens = np.empty(E)
for e in range(E):
    g2 = g.copy(); g2[e] += h
    sens[e] = np.linalg.norm(dtn(g2) - L0) / h
ds = sorted(set(ed))
ms = [np.mean(sens[[e for e in range(E) if ed[e] == d]]) for d in ds]
for d, s in zip(ds, ms):
    print(f"depth {d}: mean ||dLambda/dg||_F = {s:.3e}")
np.save('shield_depths.npy', np.array(ds)); np.save('shield_sens.npy', np.array(ms))
