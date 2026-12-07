"""
Tri-grid memristor array: full nodal analysis.

Geometry (matches Rachel's sketch):
  - family a: lines a_0..a_{na-1}   (the pink lines)
  - family b: lines b_0..b_{nb-1}   (the yellow horizontal lines)
  - family c: lines c_0..c_{nc-1}   (the green lines)
  - a triple node exists at (i, j) with k = i + j  (hex coordinate constraint)
  - at each node, a Y-star: conductances ga[i,j], gb[i,j], gc[i,j] from
    lines a_i, b_j, c_k into a shared center node.

Each line is 'drive' (fixed voltage), 'sense' (virtual ground, current read),
or 'float' (no external connection, zero net current).

Unknowns: all center-node voltages + voltages of floating lines.
"""
import numpy as np

def solve_trigrid(na, nb, ga, gb, gc, a_mode, b_mode, c_mode,
                  Va=None, Vb=None, Vc=None):
    """
    ga, gb, gc : (na, nb) arrays of star conductances at node (i,j)
    *_mode     : list per line: ('drive', V) or ('sense',) or ('float',)
    Returns dict with line voltages and sensed currents (into each line).
    """
    nc = na + nb - 1
    nodes = [(i, j) for i in range(na) for j in range(nb)]
    nidx = {n: t for t, n in enumerate(nodes)}
    nN = len(nodes)

    # unknown ordering: [center nodes][floating a][floating b][floating c]
    fa = [i for i, m in enumerate(a_mode) if m[0] == 'float']
    fb = [j for j, m in enumerate(b_mode) if m[0] == 'float']
    fc = [k for k, m in enumerate(c_mode) if m[0] == 'float']
    off_a = nN
    off_b = off_a + len(fa)
    off_c = off_b + len(fb)
    nU = off_c + len(fc)

    A = np.zeros((nU, nU))
    rhs = np.zeros(nU)

    def line_voltage_term(fam, idx):
        """Return ('known', V) or ('unk', column) for line voltage."""
        if fam == 'a':
            m = a_mode[idx]
            if m[0] == 'drive': return ('known', m[1])
            if m[0] == 'sense': return ('known', 0.0)
            return ('unk', off_a + fa.index(idx))
        if fam == 'b':
            m = b_mode[idx]
            if m[0] == 'drive': return ('known', m[1])
            if m[0] == 'sense': return ('known', 0.0)
            return ('unk', off_b + fb.index(idx))
        m = c_mode[idx]
        if m[0] == 'drive': return ('known', m[1])
        if m[0] == 'sense': return ('known', 0.0)
        return ('unk', off_c + fc.index(idx))

    # KCL at each center node: sum_g (V_line - Vm) * g = 0
    for (i, j) in nodes:
        t = nidx[(i, j)]
        k = i + j
        for fam, idx, g in (('a', i, ga[i, j]), ('b', j, gb[i, j]), ('c', k, gc[i, j])):
            A[t, t] += g
            kind, val = line_voltage_term(fam, idx)
            if kind == 'known':
                rhs[t] += g * val
            else:
                A[t, val] -= g

    # KCL for floating lines: net current from all attached nodes = 0
    # current into line from node = g * (Vm - V_line)
    for col, i in zip(range(off_a, off_b), fa):
        for j in range(nb):
            g = ga[i, j]
            A[col, nidx[(i, j)]] += g
            A[col, col] -= g
    for col, j in zip(range(off_b, off_c), fb):
        for i in range(na):
            g = gb[i, j]
            A[col, nidx[(i, j)]] += g
            A[col, col] -= g
    for col, k in zip(range(off_c, nU), fc):
        for i in range(na):
            j = k - i
            if 0 <= j < nb:
                g = gc[i, j]
                A[col, nidx[(i, j)]] += g
                A[col, col] -= g

    x = np.linalg.solve(A, rhs)
    Vm = {n: x[nidx[n]] for n in nodes}

    # sensed currents (into each sensed line, which sits at 0 V)
    Ia = np.zeros(na); Ib = np.zeros(nb); Ic = np.zeros(nc)
    for (i, j) in nodes:
        k = i + j
        v = Vm[(i, j)]
        Ia[i] += ga[i, j] * v
        Ib[j] += gb[i, j] * v
        Ic[k] += gc[i, j] * v
    return dict(Vm=Vm, Ia=Ia, Ib=Ib, Ic=Ic, x=x,
                fa=fa, fb=fb, fc=fc, off=(off_a, off_b, off_c))


rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# TEST 1: third family as per-crosspoint gate / divisive normalization
# Drive a with random vector, sense b, ground c.
# Prediction: I_b[j] = sum_i  (ga*gb/(ga+gb+gc))  * Va[i]
# ----------------------------------------------------------------------
na, nb = 6, 6
ga = rng.uniform(0.5, 2.0, (na, nb))
gb = rng.uniform(0.5, 2.0, (na, nb))
gc = rng.uniform(0.1, 5.0, (na, nb))
Va = rng.uniform(-1, 1, na)

a_mode = [('drive', Va[i]) for i in range(na)]
b_mode = [('sense',)] * nb
c_mode = [('drive', 0.0)] * (na + nb - 1)   # grounded

res = solve_trigrid(na, nb, ga, gb, gc, a_mode, b_mode, c_mode)
M_eff = (ga * gb / (ga + gb + gc))          # predicted effective weight matrix
Ib_pred = M_eff.T @ Va
print("TEST 1  (gated MVM, c grounded)")
print("  max |I_b sim - prediction| =", np.max(np.abs(res['Ib'] - Ib_pred)))

# show gating: crank gc at one crosspoint -> weight dies
gc2 = gc.copy(); gc2[2, 3] = 1e4
res2 = solve_trigrid(na, nb, ga, gb, gc2, a_mode, b_mode, c_mode)
# effective weight (2,3) from finite difference wrt Va[2]
def eff_weight(gcX, i, j):
    e = np.zeros(na); e[i] = 1.0
    am = [('drive', e[t]) for t in range(na)]
    r = solve_trigrid(na, nb, ga, gb, gcX, am, b_mode, c_mode)
    return r['Ib'][j] - sum(ga[t, j]*gb[t, j]/(ga[t, j]+gb[t, j]+gcX[t, j])*e[t]
                            for t in range(na) if t != i)
print("  weight(2,3) with gc=%.2f : %.4f" % (gc[2, 3], eff_weight(gc, 2, 3)))
print("  weight(2,3) with gc=1e4  : %.6f   (gated off)" % eff_weight(gc2, 2, 3))

# ----------------------------------------------------------------------
# TEST 2: native convolution via the third family
# gc[i,j] programmed to u_i * v_j (outer-product programming),
# ga, gb are stiff access conductances. Drive all a & b at Vr, sense c.
# Prediction: I_c[k] ~ Vr * sum_{i+j=k} u_i v_j = Vr * (u * v)[k]
# ----------------------------------------------------------------------
print("\nTEST 2  (convolution read-out on family c)")
nu, nv = 8, 8
u = rng.uniform(0.2, 1.0, nu)       # conductances must be positive
v = rng.uniform(0.2, 1.0, nv)
true_conv = np.convolve(u, v)
Vr = 1.0

for G0 in [10, 100, 1000]:
    ga_ = np.full((nu, nv), float(G0))
    gb_ = np.full((nu, nv), float(G0))
    gc_ = np.outer(u, v)
    am = [('drive', Vr)] * nu
    bm = [('drive', Vr)] * nv
    cm = [('sense',)] * (nu + nv - 1)
    r = solve_trigrid(nu, nv, ga_, gb_, gc_, am, bm, cm)
    rel = np.max(np.abs(r['Ic'] / Vr - true_conv)) / np.max(true_conv)
    print(f"  access conductance G0={G0:5d}:  max relative error vs np.convolve = {rel:.2e}")

# keep the G0=1000 result for plotting
Ic_conv = r['Ic'] / Vr

# ----------------------------------------------------------------------
# TEST 3: floating third family -> lateral coupling ("retina mode")
# Input bump on a, sense b.  Compare c grounded vs c floating.
# ----------------------------------------------------------------------
print("\nTEST 3  (floating c-lines create lateral interactions)")
n = 16
# identity-like a->b coupling: node (i,j) only strongly conductive when i == j
ga_ = np.where(np.eye(n, dtype=bool), 1.0, 0.02)
gb_ = np.where(np.eye(n, dtype=bool), 1.0, 0.02)
gc_ = np.full((n, n), 0.6)
bump = np.exp(-0.5 * ((np.arange(n) - n/2) / 1.2) ** 2)   # narrow Gaussian input
am = [('drive', bump[i]) for i in range(n)]
bm = [('sense',)] * n

r_gnd = solve_trigrid(n, n, ga_, gb_, gc_, am, bm, [('drive', 0.0)] * (2*n-1))
r_flt = solve_trigrid(n, n, ga_, gb_, gc_, am, bm, [('float',)] * (2*n-1))
print("  output norm, c grounded :", np.round(np.linalg.norm(r_gnd['Ib']), 4))
print("  output norm, c floating :", np.round(np.linalg.norm(r_flt['Ib']), 4))

# ----------------------------------------------------------------------
# plots
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))

ax = axes[0]
kk = np.arange(nu + nv - 1)
ax.bar(kk - 0.18, true_conv, width=0.36, label='np.convolve(u, v)', color='#7768ae')
ax.bar(kk + 0.18, Ic_conv, width=0.36, label='tri-grid $I_c$ read-out', color='#f4a261')
ax.set_title('Native convolution on family $c$\n(one analog read step)')
ax.set_xlabel('output line $k$'); ax.set_ylabel('current (norm.)')
ax.legend(fontsize=8)

ax = axes[1]
gcs = np.linspace(0.01, 10, 200)
ax.plot(gcs, 1.0 * 1.0 / (1.0 + 1.0 + gcs), color='#2a9d8f')
ax.set_title('Per-crosspoint gating:\neffective weight vs third-wire $g_c$')
ax.set_xlabel('$g_c$ (gate conductance)'); ax.set_ylabel(r'$w_{eff}=g_a g_b/(g_a{+}g_b{+}g_c)$')

ax = axes[2]
x = np.arange(n)
ax.plot(x, bump / bump.max(), 'k:', label='input bump on $a$')
ax.plot(x, r_gnd['Ib'] / r_gnd['Ib'].max(), 'o-', color='#e76f51', label='output, $c$ grounded')
ax.plot(x, r_flt['Ib'] / r_flt['Ib'].max(), 's-', color='#264653', label='output, $c$ floating')
ax.set_title('Floating third family =\nlateral spread (retina mode)')
ax.set_xlabel('output line $j$'); ax.set_ylabel('normalized response')
ax.legend(fontsize=8)

fig.suptitle("Tri-grid memristor array — three things a 2-layer crossbar can't do", y=1.02)
fig.tight_layout()
fig.savefig('/home/rachel/AIWork/work/trigrid_results.png', dpi=140, bbox_inches='tight')
print("\nsaved trigrid_results.png")
