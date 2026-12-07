import numpy as np
np.set_printoptions(precision=3, suppress=True, linewidth=120)
rng = np.random.default_rng(42)
N = 5   # matches Rachel's 5x5 sketch

# ---------------------------------------------------------------
# Node (i,j) hosts devices; it sits on lines a_i, b_j, c_{(i+j) mod N}
# (mod N = the wrap-around reading of the sketch: 5 c-lines, not 9)
# Each node: delta of three conductances g_ab, g_ac, g_bc.
# Drive a-lines with Va; hold b and c lines at virtual ground (TIA readout).
# ---------------------------------------------------------------
def readout(Va, g_ab, g_ac, g_bc, wrap=True):
    Ib = np.zeros(N); Ic = np.zeros(2*N-1 if not wrap else N)
    for i in range(N):
        for j in range(N):
            k = (i+j) % N if wrap else i+j
            Ib[j] += g_ab[i,j]*Va[i]          # b at 0V: I = g*(Va-0)
            Ic[k] += g_ac[i,j]*Va[i]
            # g_bc carries no current here (both ends at 0V) -> silent third matrix
    return Ib, Ic

# --- Experiment 1: three independent matrices live in one array -------------
g_ab = rng.uniform(0.1, 1.0, (N,N))
g_ac = rng.uniform(0.1, 1.0, (N,N))
g_bc = rng.uniform(0.1, 1.0, (N,N))
Va = rng.uniform(-1, 1, N)
Ib, Ic = readout(Va, g_ab, g_ac, g_bc)
print("Exp 1: drive a, read b and c simultaneously")
print("  Ib == G_ab^T Va ?", np.allclose(Ib, g_ab.T @ Va))
M_ac = np.zeros((N,N))              # effective a->c matrix: sheared placement
for i in range(N):
    for j in range(N):
        M_ac[(i+j)%N, i] = g_ac[i,j]
print("  Ic == M_ac Va   ?", np.allclose(Ic, M_ac @ Va))
print("  (two different MVMs from one input, in one shot; g_bc idle = a 3rd stored matrix)")

# --- Experiment 2: program g_ac(i,j) = w_j  -> circular convolution ---------
w = rng.uniform(0.1, 1.0, N)
g_ac_conv = np.tile(w, (N,1))       # conductance depends only on j
_, Ic = readout(Va, g_ab*0, g_ac_conv, g_bc*0)
circ = np.array([sum(w[(k-i)%N]*Va[i] for i in range(N)) for k in range(N)])
fft_check = np.real(np.fft.ifft(np.fft.fft(w)*np.fft.fft(Va)))
print("\nExp 2: g_ac(i,j)=w_j  =>  Ic_k = sum_{i+j=k mod N} w_j Va_i")
print("  Ic              :", Ic)
print("  circular conv   :", circ)
print("  IFFT(FFT*FFT)   :", fft_check)
print("  match:", np.allclose(Ic, circ) and np.allclose(Ic, fft_check))

# --- Experiment 3: three-terminal (memtransistor) nodes ---------------------
# Channel a->c gated by the b-line: contribution to Ic_k = gm * Va_i * Vb_j
Vb = rng.uniform(-1, 1, N)
gm = 1.0
Ic3 = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        Ic3[i+j] += gm * Va[i] * Vb[j]     # non-wrapped: full linear convolution
print("\nExp 3: multiplicative nodes, drive a AND b, read c (no wrap, 9 c-lines)")
print("  Ic              :", Ic3)
print("  np.convolve     :", np.convolve(Va, Vb))
print("  match:", np.allclose(Ic3, np.convolve(Va, Vb)))
print("  => the array multiplies two POLYNOMIALS in one shot: both operands are live inputs")
