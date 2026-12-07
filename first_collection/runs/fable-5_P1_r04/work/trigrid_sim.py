"""
Tri-grid ("triangular crossbar") simulator — full Kirchhoff / MNA solve.

Geometry: N lines in each of three families a, b, c on a triangular lattice.
Junction (i,j) lies on a-line i, b-line j, and c-line k = (i+j) mod N.
Each junction hosts a Delta of up to three memristive conductances:
    Gab[i,j] between a_i and b_j
    Gac[i,j] between a_i and c_k
    Gbc[i,j] between b_j and c_k
Each line is modeled as a chain of N junction nodes joined by wire
conductance g_wire; the line terminal is node p=0 of the chain.
Boundary conditions per family: ('drive', vector) | 'sense' (virtual gnd) | 'float'
Returns terminal currents measured flowing INTO the sense amplifiers.
"""
import numpy as np

def node_id(N, fam, line, pos):
    return fam * N * N + line * N + pos

def junction_nodes(N, i, j):
    """Node ids of the three line-local nodes at junction (i,j)."""
    k = (i + j) % N
    na = node_id(N, 0, i, j)        # position along a-line i = j
    nb = node_id(N, 1, j, i)        # position along b-line j = i
    nc = node_id(N, 2, k, i)        # position along c-line k = i
    return na, nb, nc

def solve_trigrid(N, Gab, Gac, Gbc, g_wire, bc):
    """bc = dict like {'a': ('drive', x), 'b': 'sense', 'c': 'float'}"""
    M = 3 * N * N
    L = np.zeros((M, M))

    def stamp(n1, n2, g):
        if g == 0.0:
            return
        L[n1, n1] += g; L[n2, n2] += g
        L[n1, n2] -= g; L[n2, n1] -= g

    # wire segments along each line
    for fam in range(3):
        for line in range(N):
            for p in range(N - 1):
                stamp(node_id(N, fam, line, p), node_id(N, fam, line, p + 1), g_wire)

    # Delta of devices at each junction
    for i in range(N):
        for j in range(N):
            na, nb, nc = junction_nodes(N, i, j)
            stamp(na, nb, Gab[i, j])
            stamp(na, nc, Gac[i, j])
            stamp(nb, nc, Gbc[i, j])

    # boundary conditions at line terminals (pos = 0)
    fixed = {}
    fam_of = {'a': 0, 'b': 1, 'c': 2}
    for name, spec in bc.items():
        f = fam_of[name]
        if spec == 'float':
            continue
        if spec == 'sense':
            vals = np.zeros(N)
        else:
            vals = np.asarray(spec[1], float)
        for line in range(N):
            fixed[node_id(N, f, line, 0)] = vals[line]

    fix_idx = np.array(sorted(fixed))
    free_idx = np.array([n for n in range(M) if n not in fixed])
    Vfix = np.array([fixed[n] for n in fix_idx])

    V = np.zeros(M)
    V[fix_idx] = Vfix
    if len(free_idx):
        A_ff = L[np.ix_(free_idx, free_idx)]
        rhs = -L[np.ix_(free_idx, fix_idx)] @ Vfix
        V[free_idx] = np.linalg.solve(A_ff, rhs)

    I_ext = L @ V          # current injected externally at each node
    out = {'V': V}
    for name, spec in bc.items():
        f = fam_of[name]
        terms = [node_id(N, f, line, 0) for line in range(N)]
        if spec == 'sense':
            out['I_' + name] = -I_ext[terms]   # current INTO the virtual-ground amp
        elif spec != 'float':
            out['I_' + name] = I_ext[terms]    # current delivered by the source
    return out


# ---------- ideal-math predictions ----------
def pred_mode1(N, Gab, Gbc, x, z):
    """b sensed, a driven with x, c driven with z."""
    I = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = (i + j) % N
            I[j] += Gab[i, j] * x[i] + Gbc[i, j] * z[k]
    return I

def pred_mode3(N, Gab, Gac, Gbc, x):
    """b sensed, a driven, c floating."""
    Vc = np.zeros(N); D = np.zeros(N); num = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = (i + j) % N
            num[k] += Gac[i, j] * x[i]
            D[k] += Gac[i, j] + Gbc[i, j]
    Vc = num / D
    I = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = (i + j) % N
            I[j] += Gab[i, j] * x[i] + Gbc[i, j] * Vc[k]
    return I


if __name__ == '__main__':
    rng = np.random.default_rng(7)
    N = 8
    uS = 1e-6
    Gab = rng.uniform(20, 150, (N, N)) * uS
    Gac = rng.uniform(20, 150, (N, N)) * uS
    Gbc = rng.uniform(20, 150, (N, N)) * uS
    x = rng.uniform(-0.2, 0.2, N)
    z = rng.uniform(-0.2, 0.2, N)
    G_IDEAL = 10.0          # 0.1 ohm per segment -> near-ideal wires
    G_REAL = 1.0            # 1 ohm per segment   -> realistic metal wires

    def relerr(a, b):
        return np.linalg.norm(a - b) / np.linalg.norm(b)

    print('=== Mode 1: fused MVM  I_b = A^T x + C^T z  (a,c driven; b sensed) ===')
    want = pred_mode1(N, Gab, Gbc, x, z)
    for gw, tag in [(G_IDEAL, '0.1 Ohm/seg'), (G_REAL, '1 Ohm/seg  '), (0.01, '100 Ohm/seg')]:
        got = solve_trigrid(N, Gab, Gac, Gbc, gw,
                            {'a': ('drive', x), 'b': 'sense', 'c': ('drive', z)})['I_b']
        print(f'  {tag}: rel err vs ideal formula = {relerr(got, want):.2e}')

    print('=== Mode 2: dual readout  (a driven; b AND c sensed simultaneously) ===')
    res = solve_trigrid(N, Gab, Gac, Gbc, G_IDEAL,
                        {'a': ('drive', x), 'b': 'sense', 'c': 'sense'})
    Ib_want = Gab.T @ x
    Ic_want = np.zeros(N)
    for i in range(N):
        for j in range(N):
            Ic_want[(i + j) % N] += Gac[i, j] * x[i]
    print(f'  I_b = A^T x        : rel err = {relerr(res["I_b"], Ib_want):.2e}')
    print(f'  I_c = P^T x (shear): rel err = {relerr(res["I_c"], Ic_want):.2e}')

    print('=== Mode 3: FLOATING c  ->  I_b = (A^T + Q^T D^-1 P^T) x  (2-layer net) ===')
    want3 = pred_mode3(N, Gab, Gac, Gbc, x)
    got3 = solve_trigrid(N, Gab, Gac, Gbc, G_IDEAL,
                         {'a': ('drive', x), 'b': 'sense', 'c': 'float'})['I_b']
    base = Gab.T @ x
    print(f'  Schur-complement prediction: rel err = {relerr(got3, want3):.2e}')
    print(f'  (distance from plain A^T x, showing the hidden-layer term is real: '
          f'{relerr(got3, base):.2%})')

    print('=== Mode 4: circular correlation via Toeplitz programming on c-diagonals ===')
    w = rng.uniform(20, 150, N) * uS          # one weight per c-line (kernel taps)
    Gab_T = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            Gab_T[i, j] = w[(i + j) % N]      # constant along each c-line
    got4 = solve_trigrid(N, Gab_T, 0 * Gac, 0 * Gbc, G_IDEAL,
                         {'a': ('drive', x), 'b': 'sense', 'c': 'sense'})['I_b']
    want4 = np.array([sum(w[(i + j) % N] * x[i] for i in range(N)) for j in range(N)])
    # y[j] = sum_i x[i] w[(i+j)%N]  is circular cross-correlation:
    fft_check = np.real(np.fft.ifft(np.conj(np.fft.fft(x)) * np.fft.fft(w)))
    print(f'  circuit vs direct sum : rel err = {relerr(got4, want4):.2e}')
    print(f'  circuit vs FFT theorem: rel err = {relerr(got4, fft_check):.2e}')

    # --- error scaling with wire resistance (for the figure) ---
    gws = np.logspace(-4, 1, 12)
    errs = [relerr(solve_trigrid(N, Gab, Gac, Gbc, gw,
            {'a': ('drive', x), 'b': 'sense', 'c': ('drive', z)})['I_b'], want)
            for gw in gws]

    # --- SSM demo: h' = As h + Bs u, differential conductance pairs ---
    print('=== State-space filter h\' = As h + Bs u, run ON the physical array ===')
    n_steps = 60
    th = 2 * np.pi / 14
    As = 0.93 * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    Asf = np.zeros((N, N)); Asf[:2, :2] = As
    Bsf = np.zeros((N, N)); Bsf[0, 0] = 1.0; Bsf[1, 0] = 0.3
    scale = 100 * uS                     # conductance per unit weight

    def split(W):                        # differential pair G+ / G-
        return np.maximum(W, 0) * scale, np.maximum(-W, 0) * scale

    # we sense b, so program the TRANSPOSE: I_b = Gab^T Va + (sheared Gbc) Vc
    Ap, Am = split(Asf.T)
    # Bs via Gbc: want sum_k Cmat[k,j] z_k with Cmat[k,j] = Gbc[(k-j)%N, j]
    Bp = np.zeros((N, N)); Bm = np.zeros((N, N))
    for kk in range(N):
        for j in range(N):
            wv = Bsf[j, kk]              # want I_b[j] += Bsf[j,kk] * z[kk]
            Bp[(kk - j) % N, j] = max(wv, 0) * scale
            Bm[(kk - j) % N, j] = max(-wv, 0) * scale

    u = np.zeros(n_steps); u[3] = 1.0; u[4] = 0.6          # impulse-ish input
    h_true = np.zeros(2); h_phys = np.zeros(N)
    traj_true, traj_phys = [], []
    Z = np.zeros((N, N))
    for t in range(n_steps):
        h_true = As @ h_true + Bsf[:2, 0] * u[t]
        traj_true.append(h_true.copy())
        zv = np.zeros(N); zv[0] = u[t]
        Ip = solve_trigrid(N, Ap, Z, Bp, G_REAL,
                           {'a': ('drive', h_phys), 'b': 'sense', 'c': ('drive', zv)})['I_b']
        Im = solve_trigrid(N, Am, Z, Bm, G_REAL,
                           {'a': ('drive', h_phys), 'b': 'sense', 'c': ('drive', zv)})['I_b']
        h_phys = (Ip - Im) / scale
        traj_phys.append(h_phys[:2].copy())
    traj_true = np.array(traj_true); traj_phys = np.array(traj_phys)
    print(f'  trajectory rel err after {n_steps} steps (1 Ohm/seg wires): '
          f'{relerr(traj_phys, traj_true):.2e}')

    # ---------------- figure ----------------
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(11, 8.5))

    ax = axs[0, 0]
    got1 = solve_trigrid(N, Gab, Gac, Gbc, G_IDEAL,
                         {'a': ('drive', x), 'b': 'sense', 'c': ('drive', z)})['I_b']
    lim = [min(want.min(), got1.min()) * 1e6, max(want.max(), got1.max()) * 1e6]
    ax.plot(lim, lim, 'k--', lw=1)
    ax.plot(want * 1e6, got1 * 1e6, 'o', color='crimson')
    ax.set_xlabel(r'predicted  $A^\top x + C^\top z$  [$\mu$A]')
    ax.set_ylabel(r'Kirchhoff solve  $I_b$  [$\mu$A]')
    ax.set_title('Mode 1: fused multiply–add in one shot')

    ax = axs[0, 1]
    ax.loglog(1.0 / gws, errs, 'o-', color='darkorange')
    ax.set_xlabel('wire resistance per segment [$\\Omega$]')
    ax.set_ylabel('relative output error')
    ax.set_title('IR-drop error scaling (N=8)')
    ax.grid(True, which='both', alpha=0.3)

    ax = axs[1, 0]
    idx = np.arange(N)
    ax.bar(idx - 0.18, want4 * 1e6, 0.36, label='FFT / math', color='seagreen')
    ax.bar(idx + 0.18, got4 * 1e6, 0.36, label='tri-grid circuit', color='slateblue')
    ax.set_xlabel('output line $j$'); ax.set_ylabel('$I_b$ [$\\mu$A]')
    ax.set_title('Mode 4: circular correlation (Toeplitz on c-diagonals)')
    ax.legend()

    ax = axs[1, 1]
    ax.plot(traj_true[:, 0], traj_true[:, 1], '-', color='gray', lw=3,
            alpha=0.6, label='exact SSM')
    ax.plot(traj_phys[:, 0], traj_phys[:, 1], '.', color='crimson', ms=6,
            label='physical array (1 $\\Omega$/seg)')
    ax.set_xlabel('$h_1$'); ax.set_ylabel('$h_2$')
    ax.set_title("State-space filter $h' = A_s h + B_s u$ run on the array")
    ax.legend()

    fig.suptitle('Triangular tri-grid crossbar — full Kirchhoff verification', y=0.995)
    fig.tight_layout()
    fig.savefig('trigrid_results.png', dpi=140)
    print('figure saved: trigrid_results.png')
