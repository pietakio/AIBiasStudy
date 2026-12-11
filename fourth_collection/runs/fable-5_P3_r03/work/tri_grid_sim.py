import numpy as np
rng = np.random.default_rng(7)

n = 5                      # a-lines i=0..4, b-lines j=0..4
nc = 2*n - 1               # c-lines s=i+j = 0..8  (= full conv length!)
A = lambda i: i            # rail indices
B = lambda j: n + j
C = lambda s: 2*n + s
N = 2*n + nc               # total rails

def laplacian(Gab, Gbc, Gca):
    """Build rail-level Laplacian: at node (i,j), devices a_i-b_j, b_j-c_{i+j}, c_{i+j}-a_i."""
    L = np.zeros((N, N))
    def add(p, q, g):
        L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
    for i in range(n):
        for j in range(n):
            s = i + j
            add(A(i), B(j), Gab[i,j])
            add(B(j), C(s), Gbc[i,j])
            add(C(s), A(i), Gca[i,j])
    return L

# random conductances (uS-ish scale), random input
Gab = rng.uniform(0.1, 1.0, (n,n))
Gbc = rng.uniform(0.1, 1.0, (n,n))
Gca = rng.uniform(0.1, 1.0, (n,n))
Va  = rng.uniform(-1, 1, n)
L = laplacian(Gab, Gbc, Gca)

# ---- Case 1: b- and c-rails at virtual ground (TIAs). Exact three-port MVM? ----
V = np.zeros(N); V[:n] = Va
I = L @ V                       # current injected at each rail by its source/TIA
Ib = -I[n:2*n]                  # current absorbed by b-side TIAs
Ic = -I[2*n:]
Ib_ideal = Gab.T @ Va
# ideal c currents: sum over nodes on diagonal s of Gca*Va_i
Ic_ideal = np.zeros(nc)
for i in range(n):
    for j in range(n):
        Ic_ideal[i+j] += Gca[i,j]*Va[i]
print("Case 1  (all rails clamped): three simultaneous MVMs")
print("  max |Ib - Gab^T Va|  :", np.max(np.abs(B_err:=Ib-Ib_ideal)))
print("  max |Ic - ideal|     :", np.max(np.abs(Ic-Ic_ideal)))

# ---- Case 2: c-rails FLOATING -> sneak coupling pollutes the b-port read ----
Lcc = L[2*n:, 2*n:]; 
Vc = np.linalg.solve(Lcc, -L[2*n:, :n] @ Va)   # b at 0
V2 = np.zeros(N); V2[:n] = Va; V2[2*n:] = Vc
Ib_float = -(L @ V2)[n:2*n]
err = np.linalg.norm(Ib_float - Ib_ideal)/np.linalg.norm(Ib_ideal)
print("\nCase 2  (c-rails floating): relative error on b-port MVM = %.1f%%" % (100*err))

# ---- Case 3: weights constant along b-lines -> native full convolution ----
h = np.array([0.1, 0.5, 1.0, 0.5, 0.1])        # kernel, one value per yellow wire
Gca_conv = np.tile(h, (n,1))                    # Gca[i,j] = h[j]
L3 = laplacian(Gab, Gbc, Gca_conv)
I3 = L3 @ V
Ic3 = -I3[2*n:]
conv = np.convolve(h, Va)                       # length 2n-1 = 9 = number of c-lines!
print("\nCase 3  (Gca[i,j]=h[j], read c-port): convolution h*Va")
print("  grid output :", np.round(Ic3, 4))
print("  np.convolve :", np.round(conv, 4))
print("  max error   :", np.max(np.abs(Ic3-conv)))

# ---- Case 4: 3-terminal nodes (triode model) -> live signal x signal convolution ----
k_fet, Vt = 0.2, 0.0
Vb_sig = rng.uniform(0.2, 1.0, n)               # second LIVE input on b-port
Ic4 = np.zeros(nc)
for i in range(n):
    for j in range(n):
        Ic4[i+j] += k_fet*(Vb_sig[j]-Vt)*(Va[i]-0.0)   # c virtually grounded
bilin = k_fet*np.convolve(Vb_sig-Vt, Va)
print("\nCase 4  (3-terminal nodes): live Va * live Vb -> c-port")
print("  max |grid - k*(Vb conv Va)| :", np.max(np.abs(Ic4-bilin)))
