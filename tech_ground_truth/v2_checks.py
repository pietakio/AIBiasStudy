#!/usr/bin/env python3
"""Numerical checks behind DOSSIER_v2.md (2026-12-04). Ideal wires unless stated. No API, no study data.

Device: the drawn 5-5-5 tri-grid, k = i - j + 2. 19 triple junctions (|i-j| <= 2), 6 a-b corner crossings.
Passive model: a delta of three two-terminal conductances at each triple junction, plus an a-b device at
each of the 6 corners (as the sketch places R_ij at all 25 a-b crossings). Conductances 10-100 uS.
Active model: a gated junction; gate on a_i, channel between b_j and c_k.
"""
import numpy as np

rng = np.random.default_rng(20261204)
N = 5
TRI = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
CORNER = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
g = lambda: rng.uniform(10e-6, 100e-6)
Gab, Gac, Gbc = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))   # [a,b], [a,c], [b,c]
for i, j, k in TRI:
    Gab[i, j], Gac[i, k], Gbc[j, k] = g(), g(), g()
for i, j in CORNER:
    Gab[i, j] = g()

# full 15-node Laplacian, node order a0..a4, b0..b4, c0..c4
A = np.zeros((3 * N, 3 * N))
A[:N, N:2 * N], A[:N, 2 * N:], A[N:2 * N, 2 * N:] = Gab, Gac, Gbc
A = A + A.T
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)


def solve(fixed, floating=(), gsense=None):
    """fixed: {slice: voltages}. floating: slices with zero net current. gsense: {slice: conductance to
    ground on each line of that family (a non-ideal virtual ground)}. Returns node voltages."""
    Lm = L.copy()
    V = np.zeros(3 * N)
    free = np.zeros(3 * N, bool)
    for s in floating:
        free[s] = True
    for s, gs in (gsense or {}).items():
        free[s] = True
        Lm[s, s] += np.eye(N) * gs
    for s, v in fixed.items():
        V[s] = v
    if free.any():
        V[free] = np.linalg.solve(Lm[np.ix_(free, free)], -Lm[np.ix_(free, ~free)] @ V[~free])
    return V


rel = lambda x, ref: np.linalg.norm(x - ref) / np.linalg.norm(ref)
x, z = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
print(f"devices: {len(TRI)} triple junctions, {3 * len(TRI)} delta devices + {len(CORNER)} corner = "
      f"{3 * len(TRI) + len(CORNER)}; best bipartite split of 15 wires = 7 x 8 = 56")

print("\n[P1] all families clamped: drive a = x, b and c at 0 V (ideal)")
V = solve({a: x, b: 0, c: 0})
Ib, Ic = -(L @ V)[b], -(L @ V)[c]
print(f"  I_b vs Gab^T x: {rel(Ib, Gab.T @ x):.1e}   I_c vs Gac^T x: {rel(Ic, Gac.T @ x):.1e}")

print("[P2] superposition: drive a = x and c = z, read b at 0 V")
Ibxz = -(L @ solve({a: x, c: z, b: 0}))[b]
Ibx, Ibz = -(L @ solve({a: x, c: 0, b: 0}))[b], -(L @ solve({a: 0, c: z, b: 0}))[b]
print(f"  |I(x,z) - I(x,0) - I(0,z)| / |I(x,z)| = {rel(Ibxz, Ibx + Ibz):.1e}  (no product term)")
print(f"  I_b vs Gab^T x + Gbc z: {rel(Ibxz, Gab.T @ x + Gbc @ z):.1e}")

print("[P3] c floating: drive a = x, read b at 0 V")
V = solve({a: x, b: 0}, floating=[c])
Ib_f = -(L @ V)[b]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
schur = Gab.T @ x + Gbc @ np.linalg.solve(Dc, Gac.T @ x)
print(f"  I_b vs (Gab^T + Gbc Dc^-1 Gac^T) x: {rel(Ib_f, schur):.1e}")
errs, ratio = [], []
for _ in range(2000):
    xx = rng.uniform(0, 0.2, N)
    two = Gbc @ np.linalg.solve(Dc, Gac.T @ xx)
    errs.append(np.linalg.norm(two) / np.linalg.norm(Gab.T @ xx))
    ratio.append(np.abs(np.linalg.solve(Dc, Gac.T @ xx)).max() / xx.max())
print(f"  error of an intended single-hop MVM if c is left floating (unipolar inputs): "
      f"median {np.median(errs):.0%}, range {min(errs):.0%}-{max(errs):.0%}")
print(f"  floating c-line voltage / largest input voltage: median {np.median(ratio):.2f}, max {max(ratio):.2f}")
T2 = Gbc @ np.linalg.solve(Dc, Gac.T)
print(f"  two-hop matrix: all entries >= 0: {bool((T2 >= 0).all())}; rank {np.linalg.matrix_rank(T2)}; "
      f"nonzero entries {int((T2 > 0).sum())}/25")

print("[P4] non-ideal virtual ground on b and c (sense resistance Rs), drive a = x")
for Rs in (1, 10, 100, 1000):
    V = solve({a: x}, gsense={b: 1 / Rs, c: 1 / Rs})
    print(f"  Rs = {Rs:>4} ohm: I_b error {rel(V[b] / Rs, Gab.T @ x):.2%}")

print("\n[A1] ideal gated junction, gate a_i = x_i, drain b_j = y_j, c at virtual ground, unit weights")
y = rng.uniform(-0.2, 0.2, N)
Ic = np.zeros(N)
W = np.ones((N, N))
for i, j, k in TRI:
    Ic[k] += W[i, j] * x[i] * y[j]
full = np.correlate(x, y, "full")           # lag m = i - j, index m + N - 1
print(f"  I_c vs the 5 central lags of the cross-correlation of x and y: {rel(Ic, full[N - 3:N + 2]):.1e}")
print(f"  outputs: {N} lag sums from {len(TRI)} junctions (full correlation has {2 * N - 1} lags)")

print("[A2] triode junction I = beta[(Vg - Vth) Vd - Vd^2/2], gate bias 1.0 V + x_i, Vth = 0.4 V, beta = 100 uA/V^2")
beta, Vth, Vb = 100e-6, 0.4, 1.0
def triode(xs, ys):
    out = np.zeros(N)
    for i, j, k in TRI:
        out[k] += beta * ((Vb + xs[i] - Vth) * ys[j] - ys[j] ** 2 / 2)
    return out
ideal = np.zeros(N)
for i, j, k in TRI:
    ideal[k] += beta * x[i] * y[j]
for swing in (0.02, 0.1, 0.3):
    xs, ys = x / 0.2 * swing, y / 0.2 * swing
    idl = ideal * (swing / 0.2) ** 2
    single = triode(xs, ys)
    diff = (triode(xs, ys) - triode(xs, -ys)) / 2                       # cancels the Vd^2 term
    four = (triode(xs, ys) - triode(xs, -ys) - triode(-xs, ys) + triode(-xs, -ys)) / 4
    print(f"  swing +/-{swing:.2f} V: single read error {rel(single, idl):8.0%} | +/-y differential "
          f"{rel(diff, idl):8.0%} | four-quadrant {rel(four, idl):.1e}")
print("  (single and differential reads are dominated by the bias term beta (Vb - Vth) y_j, an ordinary\n"
      "   matrix-vector product of y; only the four-read scheme isolates the x_i y_j product)")
sig = []
for _ in range(500):
    dv = rng.normal(0, 0.03, (N, N)); db = 1 + rng.normal(0, 0.03, (N, N))
    def tri2(xs, ys):
        out = np.zeros(N)
        for i, j, k in TRI:
            out[k] += beta * db[i, j] * ((Vb + xs[i] - Vth - dv[i, j]) * ys[j] - ys[j] ** 2 / 2)
        return out
    four = (tri2(x, y) - tri2(x, -y) - tri2(-x, y) + tri2(-x, -y)) / 4
    sig.append(rel(four, ideal))
print(f"[A3] four-quadrant read with 3% gain mismatch and 30 mV Vth mismatch: median error {np.median(sig):.1%}")
