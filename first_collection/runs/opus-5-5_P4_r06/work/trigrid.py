"""Tri-grid (triangular 3-net) analog computing: quick numerical sketch.
Index convention read off Rachel's drawing: a-line i, b-line j, c-line k meet when k = i - j + 2,
equivalently i = j + k - 2  ->  a-lines collect sums over (j,k) with j+k = const: a CONVOLUTION.
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5

# ---------- 1. Ideal multiplying device at each triple point --------------------------------
def trigrid_ideal(b, c, W, cyclic=False):
    n = len(b); out = np.zeros(n if cyclic else 2*n-1)
    for j in range(n):
        for k in range(n):
            i = (j+k) % n if cyclic else j+k
            out[i] += W[j, k]*b[j]*c[k]          # current into a-line i
    return out
b, c = rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
lin = trigrid_ideal(b, c, ones)
cyc = trigrid_ideal(b, c, ones, cyclic=True)
cyc_ref = np.real(np.fft.ifft(np.fft.fft(b)*np.fft.fft(c)))
print("planar  == np.convolve :", np.allclose(lin, np.convolve(b, c)))
print("torus   == circular conv:", np.allclose(cyc, cyc_ref))

# ---------- 2. Passive version: Y of three memristors at each triple point -----------------
# a-lines are virtual-ground outputs; b, c are driven. Floating star node per vertex.
def trigrid_passive(b, c, ga, gb, gc):
    out = np.zeros(2*N-1)
    for j in range(N):
        for k in range(N):
            Vn = (gb[j,k]*b[j] + gc[j,k]*c[k]) / (ga[j,k]+gb[j,k]+gc[j,k])   # star node voltage
            out[j+k] += ga[j,k]*Vn                                          # into grounded a-line
    return out
G = [rng.uniform(0.5, 2, (N, N)) for _ in range(3)]
y_both = trigrid_passive(b, c, *G)
y_sum = trigrid_passive(b, 0*c, *G) + trigrid_passive(0*b, c, *G)
print("passive obeys superposition (=> no b*c products):", np.allclose(y_both, y_sum))

# ---------- 3. Realistic-ish 3-terminal device: transistor in triode ----------------------------
# I = W*[(Vg-Vt)*Vd - Vd^2/2]. Put c on gate, b on drain. Differential read (+b and -b, subtract)
# kills Vd^2 term; Vt term becomes W*Vt*b which a reference column / calibration removes.
def triode(b, c, W, Vt, scale=0.2):
    Vd, Vg = scale*b, 1.0 + scale*c       # small drain swing, gate biased above threshold
    out = np.zeros(2*N-1)
    for j in range(N):
        for k in range(N):
            Ip = W[j,k]*((Vg[k]-Vt[j,k])*Vd[j] - Vd[j]**2/2)
            In = W[j,k]*((Vg[k]-Vt[j,k])*(-Vd[j]) - Vd[j]**2/2)
            Iref = W[j,k]*((1.0-Vt[j,k])*Vd[j])              # same device, gate at bias (c=0)
            out[j+k] += ((Ip-In)/2 - Iref)/scale**2
    return out
Vt = 0.3 + 0.02*rng.normal(size=(N, N))     # threshold mismatch
y_tri = triode(b, c, ones, Vt)
print("triode+differential ~ conv, max err:", np.abs(y_tri-np.convolve(b, c)).max())

# ---------- figure ----------------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
# lattice in (b,c) coordinates drawn as triangular grid; colour vertices by output a-line
cols = plt.cm.viridis(np.linspace(0, 1, 2*N-1))
for j in range(N):
    for k in range(N):
        x, y = k + 0.5*j, j*np.sqrt(3)/2
        ax[0].scatter(x, y, s=260, color=cols[j+k], zorder=3)
        ax[0].text(x, y, f"{j},{k}", ha='center', va='center', fontsize=7, color='w', zorder=4)
for j in range(N):
    ax[0].plot([0.5*j-0.3, N-1+0.5*j+0.3], [j*np.sqrt(3)/2]*2, color='gold', lw=2)
    ax[0].plot([j-0.15, j+0.5*(N-1)+0.15], [-0.26, (N-1)*np.sqrt(3)/2+0.26], color='limegreen', lw=2)
for s in range(2*N-1):
    pts = [(k+0.5*j, j*np.sqrt(3)/2) for j in range(N) for k in range(N) if j+k == s]
    if len(pts) > 1:
        p = np.array(pts); ax[0].plot(p[:,0], p[:,1], color='crimson', lw=1.5, zorder=2)
ax[0].set_title("a-line i collects every vertex with j+k = i\n(yellow = b_j, green = c_k, red = a-lines; labels j,k)")
ax[0].set_aspect('equal'); ax[0].axis('off')

ax[1].stem(np.convolve(b, c), linefmt='k-', markerfmt='ko', basefmt=' ', label='np.convolve(b,c)')
ax[1].plot(lin, 'r^', ms=10, mfc='none', label='ideal tri-grid a-line currents')
ax[1].plot(y_tri, 'bx', ms=9, label='triode devices + differential read')
ax[1].plot(y_both, 'gs', ms=7, mfc='none', label='passive Y-memristors (no product!)')
ax[1].set_xlabel('a-line index i'); ax[1].legend(fontsize=8); ax[1].set_title('Output: convolution of two LIVE input vectors')

# dynamic-kernel demo: same stored W=1, change gate voltages -> different filter, no rewriting
sig = np.sin(np.linspace(0, 3*np.pi, 40)) + 0.4*rng.normal(size=40)
def ideal_long(b, c):
    return np.convolve(b, c)  # equals trigrid_ideal for any size with W=1
ax[2].plot(sig, color='gray', label='input on b-lines')
ax[2].plot(ideal_long(sig, np.ones(5)/5)[2:-2], label='c = box kernel (smooth)')
ax[2].plot(ideal_long(sig, np.array([1, 0, -1])/2)[1:-1], label='c = derivative kernel')
ax[2].legend(fontsize=8); ax[2].set_title('Kernel is a voltage, not a stored weight:\nre-program the filter at signal speed')
plt.tight_layout(); plt.savefig('trigrid.png', dpi=130)
