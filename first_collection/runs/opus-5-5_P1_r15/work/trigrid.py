import numpy as np
rng = np.random.default_rng(0)
N = 5
# Node (i,j) = crossing of a-line i and b-line j; c-line k passes through it iff k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("nodes on all three lines:", len(nodes), "(the 6 corners R30,R40,R41,R03,R04,R14 touch no c-line)")

# --- 1. Passive Y-junction at each node (three memristors to a floating centre) ---
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}
def Ic_passive(x, y):                       # a driven by x, b by y, c held at virtual ground
    I = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        vn = (ga * x[i] + gb * y[j]) / (ga + gb + gc)   # floating centre node voltage
        I[k] += gc * vn
    return I
x, y = rng.normal(size=N), rng.normal(size=N)
cross = Ic_passive(x, y) - Ic_passive(x, 0*y) - Ic_passive(0*x, y)
print("passive: x*y interaction term =", np.abs(cross).max(), "-> purely linear, I_c = A x + B y")

# --- 2. Multiplicative 3-terminal device (gate on b, drain on a, source on c), weight w_ij ---
def Ic_bilinear(x, y, w):
    I = np.zeros(N)
    for (i, j, k) in nodes:
        I[k] += w[i, j] * x[i] * y[j]
    return I
w = np.ones((N, N))
full = np.correlate(x, y, mode="full")       # lags -(N-1)..(N-1)
print("bilinear, w=1:  ", np.round(Ic_bilinear(x, y, w), 4))
print("np.correlate lags -2..2:", np.round(full[N-1-2:N-1+3], 4))

# --- 3. Same thing from passive memristor + exponential (diode/selector) junction, log-encoded inputs ---
Vt = 0.026
def Ic_exp(u, v):
    I = np.zeros(N)
    for (i, j, k) in nodes:
        I[k] += np.exp((u[i] + v[j]) / Vt)   # centre node ~ sum of a and b potentials
    return I
xp, yp = rng.uniform(0.5, 2, N), rng.uniform(0.5, 2, N)
print("exp junction / correlate:", np.round(Ic_exp(Vt*np.log(xp), Vt*np.log(yp)) /
      np.correlate(xp, yp, "full")[N-3:N+2], 6))
