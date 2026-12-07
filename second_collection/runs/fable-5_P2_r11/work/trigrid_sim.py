"""
Tri-grid (triangular memristor lattice) - nodal analysis verification.

Topology: a-lines i=0..N-1 (driven), b-lines j=0..N-1 (TIA readout),
c-lines k=0..2N-2 (TIA readout). Triple concurrence: a_i, b_j, c_{i+j}
meet at junction (i,j). Delta junction devices: g_ab, g_ca, g_bc.

Non-idealities included: finite TIA input resistance R_tia on all
readout rails, and the b<->c coupling devices g_bc fully populated.
Wires treated as ideal (one node per line); IR-drop discussed separately.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 16
K = 2 * N - 1                      # number of c-lines (anti-diagonals)

G0 = 50e-6                         # conductance scale, 50 uS (typ. memristor LRS range)
g_ab = G0 * rng.uniform(0.1, 1.0, (N, N))      # arbitrary matrix A
v_taps = rng.uniform(0.1, 1.0, N)              # convolution kernel v
g_ca = G0 * np.tile(v_taps, (N, 1))            # g_ca(i,j) = G0*v_j  (column-constant)
g_bc = G0 * rng.uniform(0.1, 1.0, (N, N))      # crosstalk devices, fully populated

x = rng.uniform(-0.2, 0.2, N)      # input voltages on a-lines (read regime, small V)

def solve(R_tia):
    """MNA for b,c rail potentials with a-rails ideally driven at x."""
    nb, nc = N, K
    n = nb + nc
    Gm = np.zeros((n, n))
    Iv = np.zeros(n)
    for i in range(N):
        for j in range(N):
            k = i + j
            B, C = j, nb + k
            # a_i -- b_j via g_ab : current source g_ab*x_i into b_j, self term
            Gm[B, B] += g_ab[i, j];  Iv[B] += g_ab[i, j] * x[i]
            # a_i -- c_k via g_ca
            Gm[C, C] += g_ca[i, j];  Iv[C] += g_ca[i, j] * x[i]
            # b_j -- c_k via g_bc (potential crosstalk path)
            Gm[B, B] += g_bc[i, j];  Gm[C, C] += g_bc[i, j]
            Gm[B, C] -= g_bc[i, j];  Gm[C, B] -= g_bc[i, j]
    # TIA virtual grounds
    for m in range(n):
        Gm[m, m] += 1.0 / R_tia
    v = np.linalg.solve(Gm, Iv)
    I_b = v[:nb] / R_tia           # currents into TIAs
    I_c = v[nb:] / R_tia
    return I_b, I_c

# Ideal targets
y_ideal = g_ab.T @ x                                   # MVM on b-rails
z_ideal = G0 * np.convolve(x, v_taps)                  # convolution on c-rails
assert np.allclose(z_ideal,
    np.array([sum(g_ca[i, k - i] * x[i] for i in range(N) if 0 <= k - i < N)
              for k in range(K)]))

print(f"{'R_tia':>10} | {'b-rail MVM rel.err':>20} | {'c-rail conv rel.err':>20}")
for R_tia in [1e-3, 1.0, 100.0, 1e4]:
    I_b, I_c = solve(R_tia)
    eb = np.linalg.norm(I_b - y_ideal) / np.linalg.norm(y_ideal)
    ec = np.linalg.norm(I_c - z_ideal) / np.linalg.norm(z_ideal)
    print(f"{R_tia:>8.0e} Ω | {eb:>20.3e} | {ec:>20.3e}")

# Save a comparison figure for the R_tia = 1 ohm case
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

I_b, I_c = solve(1.0)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].stem(1e6 * y_ideal, linefmt='C0-', markerfmt='C0o', basefmt='k-',
           label='ideal  $y=A^{T}x$')
ax[0].plot(1e6 * I_b, 'C3x', ms=9, label='tri-grid readout (b-rails)')
ax[0].set_xlabel('b-line index $j$'); ax[0].set_ylabel('current (µA)')
ax[0].set_title('Simultaneous output 1: matrix–vector product')
ax[0].legend()
ax[1].stem(1e6 * z_ideal, linefmt='C0-', markerfmt='C0o', basefmt='k-',
           label='ideal  $z = v * x$ (np.convolve)')
ax[1].plot(1e6 * I_c, 'C3x', ms=9, label='tri-grid readout (c-rails)')
ax[1].set_xlabel('c-line index $k=i+j$ (anti-diagonal)')
ax[1].set_title('Simultaneous output 2: linear convolution')
ax[1].legend()
fig.suptitle('Tri-grid nodal analysis, $R_{TIA}=1\\,\\Omega$, $g_{bc}$ fully populated')
fig.tight_layout()
fig.savefig('trigrid_verification.png', dpi=140)
print("\nFigure saved: trigrid_verification.png")
