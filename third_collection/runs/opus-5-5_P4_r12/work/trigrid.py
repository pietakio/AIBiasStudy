import numpy as np
N=5
# Rachel's labeling: vertex R_ab ; c-line index read off the sketch: k = a - b + 2
hexv  = [(a,b,a-b+2) for a in range(N) for b in range(N) if 0<=a-b+2<N]
corner= [(a,b) for a in range(N) for b in range(N) if not 0<=a-b+2<N]
print("triple junctions in hexagon:",len(hexv)); print("a-b-only corners:",corner)

rng=np.random.default_rng(0)
x=rng.normal(size=N); z=rng.normal(size=N)   # two LIVE input vectors

# gated 3-terminal device: c-line = gate, drive b-line, sense on a-line
# I_a[i] = sum over vertices on line a_i of  Vb[j] * Vc[k]
Ia=np.zeros(N)
for a,b,k in hexv: Ia[a]+=x[b]*z[k]
full=np.convolve(x,z)            # length 9
print("sense on a  :",Ia.round(4)); print("conv[2:7]   :",full[2:7].round(4))

# torus: c-lines wrap (k mod N) -> every one of the 25 sites is a triple junction
Ia_t=np.zeros(N)
for a in range(N):
    for b in range(N): Ia_t[a]+=x[b]*z[(a-b+2)%N]
circ=np.real(np.fft.ifft(np.fft.fft(x)*np.fft.fft(z)))
print("torus sense a:",Ia_t.round(4)); print("circ conv(+2):",np.roll(circ,-2).round(4))

# swap roles: drive a, gate c, sense on b  -> correlation
Ib=np.zeros(N)
for a,b,k in hexv: Ib[b]+=x[a]*z[k]
print("sense on b  :",Ib.round(4)); print("xcorr       :",np.correlate(x,z,'full')[2:7].round(4) if False else [sum(x[a]*z[a-j+2] for a in range(N) if 0<=a-j+2<N) for j in range(N)])
