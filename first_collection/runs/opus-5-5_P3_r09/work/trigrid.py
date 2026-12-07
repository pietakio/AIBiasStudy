import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Node (i,j) = a-line i crosses b-line j; c-line through it is k = i - j (diagonal), as in Rachel's sketch
x = rng.uniform(0, 0.1, N)      # a-lines: input, small drain-source voltage (V)
y = rng.uniform(0, 1.0, N)      # b-lines: gate overdrive (Vg - Vt), the 2nd input
beta = 1e-4                     # A/V^2

def device(vov, vds):           # MOSFET-like triode model: product term + quadratic error
    return beta*(np.maximum(vov,0)*vds - 0.5*vds**2)

ks = np.arange(-(N-1), N)
z_circuit = np.zeros(len(ks)); z_ideal = np.zeros(len(ks))
for i in range(N):
    for j in range(N):
        k = i - j
        z_circuit[k+N-1] += device(y[j], x[i])   # current collected on c-line k (virtual ground)
        z_ideal[k+N-1]   += beta*x[i]*y[j]
ref = beta*np.correlate(x, y, mode="full")      # numpy cross-correlation, same index convention
print("circuit vs ideal bilinear, max rel err:", np.max(np.abs(z_circuit-z_ideal))/np.max(z_ideal))
print("ideal vs np.correlate match:", np.allclose(z_ideal, ref))
print("hexagon (|i-j|<=2) keeps c-lines k =", ks[np.abs(ks)<=2])

# passive check: star of 3 conductances at each node -> output currents strictly linear in inputs
def star_out(xa, G):
    Ga,Gb,Gc = G
    Vc_center = (Ga*xa[:,None])/(Ga+Gb+Gc)          # b and c lines at 0 V
    return (Gb*Vc_center).sum(0)                    # current into each b-line
G = rng.uniform(1,2,(3,N,N)); u,v = rng.uniform(0,1,(2,N))
print("passive star superposition holds:", np.allclose(star_out(u+2*v,G), star_out(u,G)+2*star_out(v,G)))

plt.figure(figsize=(6,3.5))
plt.stem(ks, ref*1e6, linefmt="C0-", markerfmt="C0o", basefmt=" ", label="ideal correlation x⋆y")
plt.plot(ks, z_circuit*1e6, "C3s", mfc="none", ms=10, label="tri-grid c-line currents")
plt.axvspan(-2.5,2.5,color="0.85",zorder=-1,label="Rachel's hexagon (5 c-lines)")
plt.xlabel("c-line index k = i − j"); plt.ylabel("current (µA)"); plt.legend(fontsize=8); plt.tight_layout()
plt.savefig("trigrid_correlation.png", dpi=150)
